// 导入电脑版81858的备份（.zip：database.sqlite + manifest.json，或直接 .sqlite）或历史表格（.csv）。
// 打包成 dist/importer.js，只有点“导入”时才加载。只读取文件，不改电脑版任何东西。
// 返回网页版账本需要的原始数据，由页面里的核心程序生成账本并重算，再与电脑版的口数、资金核对。
import initSqlJs from 'sql.js/dist/sql-wasm.js';
import { unzipSync, strFromU8 } from 'fflate';

const isoSec = (s) => { if (!s) return 0; const t = Date.parse(s); return Number.isFinite(t) ? Math.floor(t / 1000) : 0; };
const cents = (v) => { const s = String(v ?? '0').trim(); const m = /^(-?)(\d+)(?:\.(\d+))?$/.exec(s); if (!m) throw Error('金额格式不对：' + s); const frac = (m[3] || '').padEnd(2, '0');
  if (frac.length > 2 && /[1-9]/.test(frac.slice(2))) throw Error('金额超过两位小数：' + s); return (m[1] ? -1 : 1) * (Number(m[2]) * 100 + Number(frac.slice(0, 2))); };

export async function readDesktopFile(bytes, name, wasmUrl) {
  const lower = String(name || '').toLowerCase();
  if (lower.endsWith('.csv')) return { kind: 'csv', ...parseCsv(new TextDecoder('utf-8').decode(bytes)) };
  let db = bytes;
  if (bytes[0] === 0x50 && bytes[1] === 0x4b) {   // zip
    const z = unzipSync(bytes); if (!z['database.sqlite']) throw Error('这不是电脑版的备份文件（里面没有 database.sqlite）');
    db = z['database.sqlite'];
    if (z['manifest.json']) { try { JSON.parse(strFromU8(z['manifest.json'])); } catch { throw Error('备份文件里的 manifest.json 损坏'); } }
  }
  if (strFromU8(db.subarray(0, 15)) !== 'SQLite format 3') throw Error('不认识的文件：请选电脑版的备份（.zip）、数据库（.sqlite）或历史表格（.csv）');
  const SQL = await initSqlJs(wasmUrl ? { locateFile: () => wasmUrl } : {});
  return { kind: 'desktop', ...parseDb(new SQL.Database(db)) };
}

function parseDb(db) {
  const rows = (sql, ...p) => { const st = db.prepare(sql); st.bind(p); const out = []; while (st.step()) out.push(st.get()); st.free(); return out; };
  const has = (t) => rows("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", t).length > 0;
  if (!has('events') || !has('configuration')) throw Error('数据库里没有电脑版账本（events）');
  const conf = Object.fromEntries(rows('SELECT key,value FROM configuration'));
  const mod = has('modification_settings') ? Object.fromEntries(rows('SELECT key,value FROM modification_settings')) : {};
  const warnings = [];
  const stamps = has('turnover_stamps') ? new Map(rows('SELECT request_id,recorded_utc FROM turnover_stamps')) : new Map();
  const events = []; let last = null, invalid = 0;
  for (const [id, rid, payload, state, valid] of rows('SELECT id,request_id,payload,state,valid FROM events ORDER BY id')) {
    const p = JSON.parse(payload);   // valid=0 是存取款/快速盈亏（不算口数），不是删除；电脑版删除会直接去掉这一行
    const t = isoSec(p._commission_played_at) || isoSec(stamps.get(rid));
    if ((p.a === 'B' || p.a === 'P') && !valid) { invalid++; continue; }
    if (p.a === 'B' || p.a === 'P') events.push({ id, k: p.a, amt: cents(p.b ?? 0), flag: Number(p.c) === 1, t, src: p._seven_source ?? null });
    else if (p.u != null && Number(p.u) !== 0) events.push({ id, k: p._quick_result ? 'Q' : 'U', amt: cents(p.u), t });
    else continue;
    last = JSON.parse(state);
  }
  const timeline = [];   // 电脑版 modification_one.projection 同样的时间线（按建立时间排序，同时刻“重新做盘”优先）
  const put = (kind, anchor, ns, value) => timeline.push({ kind, anchor, ns: BigInt(ns), value });
  if (has('virtual_entries') && has('virtual_entry_anchors')) for (const [anchor, amount, ns] of rows('SELECT a.event_id,v.amount,v.created_ns FROM virtual_entries v JOIN virtual_entry_anchors a USING(request_id)')) put('addition', anchor, ns, cents(amount));
  if (has('virtual_sessions') && has('virtual_provenance')) for (const [anchor, ns] of rows("SELECT s.anchor_event,s.created_ns FROM virtual_sessions s JOIN virtual_provenance p ON p.session_id=s.id WHERE p.kind='manual'")) put('reset', anchor, ns, null);
  if (has('money_manual_closures')) for (const [anchor, ns] of rows('SELECT anchor_event,created_ns FROM money_manual_closures')) put('money_close', anchor, ns, null);
  if (has('b9_changes')) for (const [anchor, ns, v] of rows('SELECT anchor_event,created_ns,value FROM b9_changes ORDER BY id')) { const x = JSON.parse(v); put('b9', anchor, ns, { enabled: !!x.enabled, stake: cents(x.stake) }); }
  if (has('auto_virtual_switch_changes')) for (const [anchor, ns, v] of rows('SELECT anchor_event,created_ns,enabled FROM auto_virtual_switch_changes ORDER BY id')) put('auto_switch', anchor, ns, !!Number(v));   // 238：虚拟利润自动追加开关
  if (has('reserve_budget_changes')) for (const [anchor, ns, v] of rows('SELECT anchor_event,created_ns,amount FROM reserve_budget_changes ORDER BY id')) put('reserve_budget', anchor, ns, cents(v));   // 228：可动用注码的总资产
  // 233：电脑版记下的资金回合最大平均负（money_average_observed），已结束的回合以后不回头改
  const avgObserved = {}; if (has('money_average_observed')) for (const [side, start, peak, closed] of rows('SELECT side,start_count,peak,closed FROM money_average_observed')) avgObserved[side + ':' + start] = [Number(peak), Number(closed) ? 1 : 0];
  if (has('virtual_auto_overrides')) for (const [anchor, ns, v] of rows('SELECT anchor_event,created_ns,amount FROM virtual_auto_overrides ORDER BY id')) put('auto_target', anchor, ns, cents(v));
  let tiers = null;
  if (has('money_tier_changes')) { const t = rows('SELECT tiers FROM money_tier_changes ORDER BY created_ns DESC, id DESC LIMIT 1'); if (t.length) tiers = JSON.parse(t[0][0]); if (rows('SELECT COUNT(*) FROM money_tier_changes')[0][0] > 1) warnings.push('电脑版改过多次四档注码，网页版只用最后一次的设置（只影响注码区间显示）'); }
  if (has('dynamic_choice_changes') && rows("SELECT COUNT(*) FROM dynamic_choice_changes WHERE value!='count:80:0'")[0][0]) warnings.push('电脑版“动态档位选择”网页版在买点设置里单独选择，未导入');
  timeline.sort((a, b) => (a.ns < b.ns ? -1 : a.ns > b.ns ? 1 : (a.kind === 'reset' ? 0 : 1) - (b.kind === 'reset' ? 0 : 1)));
  if (invalid) warnings.push(invalid + ' 条电脑版标为无效的庄闲记录不导入（与电脑版相同）');
  const initial = conf.initial ?? '2000';
  const S = last ? last.S : 0, L = last ? last.L : '0', V = last ? last.V : '0';
  return { direction: mod.direction || 'B', initial: cents(initial), goal: cents(mod['current.goal'] ?? '1000'), goalHis: cents(mod['history.goal'] ?? mod['current.goal'] ?? '1000'),   // 233：本回合与历史的预盈分开
    recoveryRate: mod['recovery.rate'] || '100', clockRate: mod['clock.rate'] || '', clockBounds: JSON.parse(mod['clock.boundaries'] || '[]'), wageSegs: JSON.parse(mod['wage.segments'] || '[]'),   // 235：时薪及口数
    avgObserved, avgRealSince: mod['average.real.since'] != null ? Number(mod['average.real.since']) : undefined, tiers, events, timeline, warnings,
    desktop: { hands: S, funds: (cents(initial) + cents(L) + cents(V)), L: cents(L), V: cents(V), F: last ? last.F : 0, K: last ? last.K : 0, R: last ? last.R : 0 },
    version: has('application_metadata') ? Object.fromEntries(rows('SELECT key,value FROM application_metadata')).app_version || '' : '' };
}

// 电脑版“导出历史表格”：事件序号,全局有效口数,结果,本口盈亏,所属回合,本回合差,历史差,历史盈亏,累计资金存取
export function parseCsv(text) {
  const lines = text.replace(/^﻿/, '').split(/\r?\n/).filter((l) => l.trim());
  const head = lines.shift().split(','), col = (n) => head.findIndex((h) => h.includes(n));
  const iId = col('事件序号'), iRes = 2, iPnl = col('本口盈亏'), iRound = col('所属回合'), iDiff = col('本回合差'), iHist = col('历史盈亏'), iCash = col('累计资金存取');
  if (iId < 0 || iPnl < 0 || iHist < 0) throw Error('这不是电脑版导出的历史表格');
  const resultHead = head[iRes] || '', mirrored = resultHead.includes('赢') || resultHead.includes('闲');
  const events = []; let cash = 0, prevRound = null, prevDiff = 0, lastRow = null;
  for (const line of lines) {
    const c = line.split(','), id = Number(c[iId]); const pnl = cents(c[iPnl] || '0'), cashNow = cents(c[iCash] || '0');
    if (cashNow !== cash) { events.push({ id: id * 2 - 1, k: 'U', amt: cashNow - cash, t: 0 }); cash = cashNow; }
    let res = String(c[iRes] || '').trim().toUpperCase(); if (!res) continue;
    res = res.startsWith('B') || res.includes('庄') || res.includes('赢') ? 'B' : 'P';
    const round = Number(c[iRound]), diff = Number(c[iDiff]);
    const restart = prevRound !== null && round !== prevRound && prevDiff !== 0;
    events.push({ id: id * 2, k: res, amt: null, pnl, flag: restart, t: 0 });
    prevRound = round; prevDiff = diff; lastRow = { S: Number(c[col('全局有效口数')]), L: cents(c[iHist]), V: cash, F: diff };
  }
  return { csvMirrored: mirrored, events, timeline: [], warnings: ['历史表格只有庄闲和盈亏，没有虚拟追加、起始注等设置；导入后请核对'], desktop: lastRow ? { hands: lastRow.S, L: lastRow.L, V: lastRow.V, F: lastRow.F } : { hands: 0 } };
}
