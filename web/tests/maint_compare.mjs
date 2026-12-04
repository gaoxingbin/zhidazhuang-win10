// 227：数据维护对照（tests/maint_desktop.py 生成）。网页版做同样的按口号更正、撤销最近N口、删除所选多口、和局，
// 每步之后全部数字与电脑版221逐项对照；区间统计文字逐字对照。
import * as e from '../src/engine.mjs'; import fs from 'fs';
const [file, direction] = process.argv.slice(2);
const data = JSON.parse(fs.readFileSync(file, 'utf8'));
const book = e.newBook(direction); const ses = new e.Session(book);
const num = (x) => (x === null || x === undefined || x === '—' || x === '') ? String(x ?? '') : (/^-?\d+(\.\d+)?$/.test(String(x)) ? String(Number(x)) : String(x));
const qn = (x) => (x instanceof e.Q ? num(e.decimalText(x)) : typeof x === 'bigint' ? num(e.money(x)) : num(x));
for (const op of data.ops) {
  try {
    let r = {};
    if (op[0] === 'cash') r = ses.cash(op[1]); else if (op[0] === 'virt') r = ses.addVirtual(op[1]); else if (op[0] === 'close') r = ses.finishMoneyRound();
    else if (op[0] === 'auto') r = ses.setAutoTarget(op[1]); else if (op[0] === 'rec') r = ses.record(op[1], op[2], { restart: op[3] });
    if (r && r.rebuild) ses.rebuild();
  } catch (err) { if (op[0] !== 'skip') console.log('JS threw', err.message, op); }
}
function mine() {
  const v = ses.view(), pv = e.preview(v.strategy, 10000n, '庄'), pv2 = e.preview(v.strategy, 10000n, '闲');
  return { funds: qn(v.funds), S: v.state.S, F: v.state.F, K: v.state.K, L: qn(v.state.L), I: qn(v.state.I), R: v.state.R, V: qn(v.state.V),
    cur: { average: v.current.average === null ? '—' : String(v.current.average), dynamic: v.current.dynamic, target: qn(v.current.target), auto: qn(v.current.auto_target), manual: qn(v.current.manual_target),
      profit: qn(v.current.profit), mnum: v.current.money_number, mhands: v.current.money_hands, mprofit: qn(v.current.money_profit), mgoal: qn(v.current.money_goal), rfa: qn(v.current.real_for_average),
      cd: v.current.count_dynamic.map((r) => r.stake === null ? null : num(r.stake)) },
    his: { average: v.history.average === null ? '—' : String(v.history.average), target: qn(v.history.target), profit: qn(v.history.profit), dynamic: v.history.dynamic },
    cprofit: qn(v.virtual.combined_profit), cassets: qn(v.virtual.combined_assets), icur: v.interval.current.text, ihis: v.interval.history.text,
    pv: Object.fromEntries(['B5', 'B6', 'I7', 'K7', 'I9', 'K9'].map((k) => [k, qn(pv[k])])), pv2: Object.fromEntries(['B5', 'B6', 'I7', 'K7', 'I9', 'K9'].map((k) => [k, qn(pv2[k])])) };
}
const norm = (o) => JSON.parse(JSON.stringify(o, (k, x) => (typeof x === 'string' || typeof x === 'number') && k !== 'icur' && k !== 'ihis' ? num(x) : x));
let bad = 0;
function check(label, p) {
  const A = norm(mine()), B = norm({ ...p, cur: { ...p.cur, cd: p.cur.cd.map((x) => x === null ? null : num(x)) } });
  if (process.env.IGN255) for (const o of [A, B]) { for (const w of [o.cur, o.his]) if (w) { delete w.average; delete w.dynamic; } delete o.icur; delete o.ihis; }   // 255：平均负与电脑版241有意不同
  if (JSON.stringify(A) === JSON.stringify(B)) return;
  bad++; const diffs = []; const walk = (x, y, path) => { if (JSON.stringify(x) === JSON.stringify(y)) return; if (x && y && typeof x === 'object' && !Array.isArray(x)) { for (const k of new Set([...Object.keys(x), ...Object.keys(y)])) walk(x[k], y[k], path + '.' + k); } else diffs.push(path + ' web=' + JSON.stringify(x) + ' desktop=' + JSON.stringify(y)); };
  walk(A, B, ''); console.log(label, diffs.slice(0, 6).join(' | '));
}
check('记录后', data.snaps[0]);
const rows = () => ses.view().rows;
for (const it of data.intervals) {   // 电脑版 report 里“含非连续选择”前面是字面的 \n，这里显示成换行
  const pick = rows().filter((r) => it.counts.includes(r.count)), text = e.intervalReport(e.intervalSummary(pick)), want = it.text.replace('\\n', '\n');
  if (text !== want) { bad++; console.log('区间统计不一致\n' + text + '\n---\n' + want); }
}
data.maint.forEach((m, i) => {
  const byCount = (k) => rows().find((r) => r.count === k).id;
  let r = {};
  if (m[0] === 'correct') { const actual = direction === 'P' ? (m[2] === 'B' ? 'P' : 'B') : m[2]; r = ses.editEvent(byCount(m[1]), { a: actual, ...(m[3] === null ? {} : { b: m[3] }) }); }
  else if (m[0] === 'undo') r = ses.deleteIds(rows().slice(-m[1]).map((x) => x.id), '撤销');
  else if (m[0] === 'delete') r = ses.deleteIds(m[1].map(byCount), '删除');
  else r = ses.record('T', '15');
  if (r && r.rebuild) ses.rebuild();
  check(JSON.stringify(m), data.snaps[i + 1]);
});
console.log(file.split('/').pop(), direction, 'maint', data.maint.length, 'intervals', data.intervals.length, 'mismatches', bad);
process.exitCode = bad ? 1 : 0;
