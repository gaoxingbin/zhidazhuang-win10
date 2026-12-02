// 导入电脑版备份（tests/import_run.py 生成的电脑版数据库）后，网页版重算的结果与电脑版最后的数字逐项对照
import * as e from '../src/engine.mjs'; import { readDesktopFile } from '../src/importer.mjs'; import fs from 'fs';
const [jsonFile, dbFile, direction] = process.argv.slice(2);
const p = JSON.parse(fs.readFileSync(jsonFile, 'utf8')).snaps[0];
const data = await readDesktopFile(new Uint8Array(fs.readFileSync(dbFile)), dbFile);
const book = e.bookFromImport(data, direction), ses = new e.Session(book); ses.rebuild(); const v = ses.view();
const num = (x) => (x === null || x === undefined || x === '—' || x === '') ? String(x ?? '') : (/^-?\d+(\.\d+)?$/.test(String(x)) ? String(Number(x)) : String(x));
const qn = (x) => (x instanceof e.Q ? num(e.decimalText(x)) : typeof x === 'bigint' ? num(e.money(x)) : num(x));
const pv = e.preview(v.strategy, 10000n, '庄'), pv2 = e.preview(v.strategy, 10000n, '闲');
const mine = { funds: qn(v.funds), S: v.state.S, F: v.state.F, K: v.state.K, L: qn(v.state.L), I: qn(v.state.I), R: v.state.R, V: qn(v.state.V),
  cur: { average: v.current.average === null ? '—' : String(v.current.average), dynamic: v.current.dynamic, target: qn(v.current.target), auto: qn(v.current.auto_target), manual: qn(v.current.manual_target),
    profit: qn(v.current.profit), mnum: v.current.money_number, mhands: v.current.money_hands, mprofit: qn(v.current.money_profit), mgoal: qn(v.current.money_goal), rfa: qn(v.current.real_for_average),
    cd: v.current.count_dynamic.map((r) => r.stake === null ? null : num(r.stake)) },
  his: { average: v.history.average === null ? '—' : String(v.history.average), target: qn(v.history.target), profit: qn(v.history.profit), dynamic: v.history.dynamic },
  cprofit: qn(v.virtual.combined_profit), cassets: qn(v.virtual.combined_assets),
  icur: v.interval.current.text, ihis: v.interval.history.text,
  pv: Object.fromEntries(['B5', 'B6', 'I7', 'K7', 'I9', 'K9'].map((k) => [k, qn(pv[k])])), pv2: Object.fromEntries(['B5', 'B6', 'I7', 'K7', 'I9', 'K9'].map((k) => [k, qn(pv2[k])])) };
const want = { ...p }; delete want.max_assets; delete want.ast; delete want.sr;   // 最大动用资产、小回合由电脑版另存文件（不在备份里）
const norm = (o) => JSON.parse(JSON.stringify(o, (k, x) => (typeof x === 'string' || typeof x === 'number') && k !== 'icur' && k !== 'ihis' ? num(x) : x));
const A = norm(mine), B = norm({ ...want, cur: { ...want.cur, cd: want.cur.cd.map((x) => x === null ? null : num(x)) } });
const diffs = []; const walk = (x, y, path) => { if (JSON.stringify(x) === JSON.stringify(y)) return; if (x && y && typeof x === 'object' && !Array.isArray(x)) { for (const k of new Set([...Object.keys(x), ...Object.keys(y)])) walk(x[k], y[k], path + '.' + k); } else diffs.push(path + ' web=' + JSON.stringify(x) + ' desktop=' + JSON.stringify(y)); };
walk(A, B, '');
console.log(dbFile.split('/').pop(), direction, 'hands', v.state.S, 'desktop', data.desktop.hands, 'funds', qn(v.funds), 'desktop', e.money(BigInt(data.desktop.funds)), 'items', data.timeline.length, 'warnings', data.warnings.length, 'diffs', diffs.length, diffs.slice(0, 6).join(' | '));
process.exitCode = diffs.length ? 1 : 0;
