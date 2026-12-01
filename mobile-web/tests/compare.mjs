import * as e from '../engine.mjs';
import fs from 'fs';
const [file, direction] = process.argv.slice(2);
const data = JSON.parse(fs.readFileSync(file, 'utf8'));
let book = e.newBook(direction);
const num = (x) => (x === null || x === undefined || x === '—' || x === '') ? String(x ?? '') : (/^-?\d+(\.\d+)?$/.test(String(x)) ? String(Number(x)) : String(x));
const qn = (x) => (x instanceof e.Q ? num(e.decimalText(x)) : typeof x === 'bigint' ? num(e.money(x)) : num(x));
let bad = 0;
for (let i = 0; i < data.ops.length; i++) {
  const op = data.ops[i];
  try {
    if (op[0] === 'cash') book = e.cash(book, op[1]);
    else if (op[0] === 'virt') book = e.addVirtual(book, op[1]);
    else if (op[0] === 'reset') book = e.resetVirtual(book);
    else if (op[0] === 'close') book = e.finishMoneyRound(book);
    else if (op[0] === 'auto') book = e.setAutoTarget(book, op[1]);
    else if (op[0] === 'quick') book = e.quickResult(book, op[1], op[2]);
    else if (op[0] === 'rec') book = e.record(book, op[1], op[2], { restart: op[3] });
  } catch (err) { if (op[0] !== 'skip') { console.log(i, 'JS threw', err.message, op); bad++; } }
  const v = e.replay(book); const p = data.snaps[i];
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
  const norm = (o) => JSON.parse(JSON.stringify(o, (k, x) => (typeof x === 'string' || typeof x === 'number') && k !== 'icur' && k !== 'ihis' ? num(x) : x));
  const a = JSON.stringify(norm(mine)), b = JSON.stringify(norm({ ...p, cur: { ...p.cur, cd: p.cur.cd.map((x) => x === null ? null : num(x)) } }));
  if (a !== b) {
    bad++;
    if (bad <= 3) { const A = norm(mine), B = norm(p); const diffs = []; const walk = (x, y, path) => { if (JSON.stringify(x) === JSON.stringify(y)) return; if (x && y && typeof x === 'object' && !Array.isArray(x)) { for (const k of new Set([...Object.keys(x), ...Object.keys(y)])) walk(x[k], y[k], path + '.' + k); } else diffs.push(path + ' js=' + JSON.stringify(x) + ' py=' + JSON.stringify(y)); }; walk(A, B, ''); console.log('op', i, JSON.stringify(op), diffs.slice(0, 8).join(' | ')); }
  }
}
console.log(file, 'ops', data.ops.length, 'mismatches', bad);
