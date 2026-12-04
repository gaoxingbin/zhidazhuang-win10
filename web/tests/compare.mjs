import * as e from '../src/engine.mjs';
import fs from 'fs';
const [file, direction] = process.argv.slice(2);
const data = JSON.parse(fs.readFileSync(file, 'utf8'));
const book = e.newBook(direction); const ses = new e.Session(book);
const num = (x) => (x === null || x === undefined || x === '—' || x === '') ? String(x ?? '') : (/^-?\d+(\.\d+)?$/.test(String(x)) ? String(Number(x)) : String(x));
const qn = (x) => (x instanceof e.Q ? num(e.decimalText(x)) : typeof x === 'bigint' ? num(e.money(x)) : num(x));
let bad = 0; const big = (k, x) => (typeof x === 'bigint' ? x.toString() : x);
for (let i = 0; i < data.ops.length; i++) {
  const op = data.ops[i];
  try {
    let r = {};
    if (op[0] === 'cash') r = ses.cash(op[1]);
    else if (op[0] === 'virt') r = ses.addVirtual(op[1]);
    else if (op[0] === 'reset') r = ses.resetVirtual();
    else if (op[0] === 'close') r = ses.finishMoneyRound();
    else if (op[0] === 'auto') r = ses.setAutoTarget(op[1]);
    else if (op[0] === 'quick') r = ses.quick(op[1], op[2]);
    else if (op[0] === 'rec') r = ses.record(op[1], op[2], { restart: op[3] });
    else if (op[0] === 'sr') r = ses.restartSmallRound();
    else if (op[0] === 'srclear') r = ses.clearSmallRoundProfit();
    if (r && r.rebuild) ses.rebuild();
    if (process.env.FULL) { const fe = new e.Engine(book).catchUp(), full = { v: fe.view(), sr: fe.smallRound(), a: fe.assetStats(), st: fe.strengthView().double_cycles }, inc = { v: ses.view(), sr: ses.engine.smallRound(), a: ses.engine.assetStats(), st: ses.engine.strengthView().double_cycles }; if (e.serialize(book) && JSON.stringify(full, big) !== JSON.stringify(inc, big)) { console.log(i, 'incremental != full', JSON.stringify(op)); bad++; } }
  } catch (err) { if (op[0] !== 'skip') { console.log(i, 'JS threw', err.message, op); bad++; } }
  const v = ses.view(); const p = data.snaps[i];
  const pv = e.preview(v.strategy, 10000n, '庄'), pv2 = e.preview(v.strategy, 10000n, '闲');
  const mine = { funds: qn(v.funds), S: v.state.S, F: v.state.F, K: v.state.K, L: qn(v.state.L), I: qn(v.state.I), R: v.state.R, V: qn(v.state.V),
    cur: { average: v.current.average === null ? '—' : String(v.current.average), dynamic: v.current.dynamic, target: qn(v.current.target), auto: qn(v.current.auto_target), manual: qn(v.current.manual_target),
      profit: qn(v.current.profit), mnum: v.current.money_number, mhands: v.current.money_hands, mprofit: qn(v.current.money_profit), mgoal: qn(v.current.money_goal), rfa: qn(v.current.real_for_average),
      cd: v.current.count_dynamic.map((r) => r.stake === null ? null : num(r.stake)) },
    his: { average: v.history.average === null ? '—' : String(v.history.average), target: qn(v.history.target), profit: qn(v.history.profit), dynamic: v.history.dynamic },
    cprofit: qn(v.virtual.combined_profit), cassets: qn(v.virtual.combined_assets), max_assets: qn(v.max_assets),
    icur: v.interval.current.text, ihis: v.interval.history.text,
    pv: Object.fromEntries(['B5', 'B6', 'I7', 'K7', 'I9', 'K9'].map((k) => [k, qn(pv[k])])),
    pv2: Object.fromEntries(['B5', 'B6', 'I7', 'K7', 'I9', 'K9'].map((k) => [k, qn(pv2[k])])) };
  if (p.ast) { const A = ses.engine.assetStats(); mine.ast = Object.fromEntries(Object.entries(A).map(([k, w]) => [k, Object.fromEntries(Object.entries(w).map(([f, x]) => [f, qn(x)]))]));
    const S = ses.engine.smallRound(); mine.sr = Object.fromEntries(Object.entries(S).map(([f, x]) => [f, typeof x === 'boolean' ? (x ? 'True' : 'False') : qn(x)])); }
  const norm = (o) => JSON.parse(JSON.stringify(o, (k, x) => (typeof x === 'string' || typeof x === 'number') && k !== 'icur' && k !== 'ihis' ? num(x) : x));
  // 255 起平均负按“回合开始账户资产 − 现在账户资产”÷ 下风口数（照用户要求，与电脑版241有意不同）：IGN255=1 时不比平均负及由它算出的动态注码、注码区间
  if (process.env.IGN255) for (const o of [mine, p]) { for (const w of [o.cur, o.his]) { delete w.average; delete w.dynamic; } delete o.icur; delete o.ihis; }
  const a = JSON.stringify(norm(mine)), b = JSON.stringify(norm({ ...p, cur: { ...p.cur, cd: p.cur.cd.map((x) => x === null ? null : num(x)) } }));
  if (a !== b) {
    bad++;
    if (bad <= 3) { const A = norm(mine), B = norm(p); const diffs = []; const walk = (x, y, path) => { if (JSON.stringify(x) === JSON.stringify(y)) return; if (x && y && typeof x === 'object' && !Array.isArray(x)) { for (const k of new Set([...Object.keys(x), ...Object.keys(y)])) walk(x[k], y[k], path + '.' + k); } else diffs.push(path + ' js=' + JSON.stringify(x) + ' py=' + JSON.stringify(y)); }; walk(A, B, ''); console.log('op', i, JSON.stringify(op), diffs.slice(0, 8).join(' | ')); }
  }
}
if (data.charts) for (const [k, pts] of Object.entries(data.charts)) {
  const series = k.replace('_b40', ''), mine = e.chartSeries(book, series, k.endsWith('_b40') ? 40 : 500);
  const a = JSON.stringify(mine.map(([x, y]) => [x, Math.round(y * 1e6) / 1e6])), b = JSON.stringify(pts.map(([x, y]) => [x, Math.round(Number(y) * 1e6) / 1e6]));
  if (a !== b) { bad++; console.log('chart', k, a.slice(0, 200), '|', b.slice(0, 200)); }
}
console.log(file, 'ops', data.ops.length, 'mismatches', bad);
