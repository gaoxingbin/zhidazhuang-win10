// 233：网页版对照电脑版241（见 v233_desktop.py）：预盈、B9、B9明细、虚拟追加管理
import * as e from '../src/engine.mjs'; import fs from 'fs';
const [file, direction] = process.argv.slice(2), data = JSON.parse(fs.readFileSync(file, 'utf8'));
const book = e.newBook(direction), ses = new e.Session(book); let bad = 0;
const num = (x) => (x === null || x === undefined ? null : /^-?\d+(\.\d+)?$/.test(String(x)) ? String(Number(x)) : String(x));
const q = (x) => (x === null || x === undefined ? null : x instanceof e.Q ? e.decimalText(x) : typeof x === 'bigint' ? num(e.money(x)) : x);
const dn = (x) => (x === null || x === undefined ? null : String(x).replace(/(\.\d*?)0+$/, '$1').replace(/\.$/, ''));
for (let i = 0; i < data.ops.length; i++) {
  const op = data.ops[i];
  try {
    let r = {};
    if (op[0] === 'cash') r = ses.cash(op[1]); else if (op[0] === 'virt') r = ses.addVirtual(op[1]); else if (op[0] === 'close') r = ses.finishMoneyRound();
    else if (op[0] === 'quick') r = ses.quick(op[1], op[2]); else if (op[0] === 'auto') r = ses.setAutoTarget(op[1]); else if (op[0] === 'sw') r = ses.setAutoEnabled(op[1]);
    else if (op[0] === 'rec') r = ses.record(op[1], op[2], { restart: op[3] });
    else if (op[0] === 'goal') r = ses.setGoal(op[1], op[2]); else if (op[0] === 'b9') r = ses.setB9(op[1], op[2]);
    else if (op[0] === 'rev') r = ses.reviseVirtual(book.virtual[op[1]].id, op[2]); else if (op[0] === 'del') r = ses.removeVirtual(op[1].map((k) => book.virtual[k].id));
    else if (op[0] === 'tot') r = ses.setVirtualTotal(op[1]);
    if (r && r.rebuild) ses.rebuild();
  } catch (err) { if (op[0] !== 'skip') { console.log(i, 'JS threw', err.message, op); bad++; } }
  const v = ses.view(), c = v.current, h = v.history, p = data.snaps[i];
  const mine = { S: v.state.S, funds: num(q(v.funds)),
    cur: { average: c.average === null ? '—' : String(c.average), avgx: dn(q(c.average_exact)), dynamic: c.dynamic, auto: num(q(c.auto_target)), manual: num(q(c.manual_target)), target: num(q(c.target)),
      ma: dn(q(c.manual_average)), aa: dn(q(c.auto_average)), on: c.auto_enabled, maxavg: c.max_average, mnum: c.money_number, mgoal: num(q(c.money_goal)),
      rounds: c.money_rounds.map((r) => [r.number, r.max_average, r.hands]), cd: c.count_dynamic.map((r) => (r.stake === null ? null : num(r.stake))) },
    his: { average: h.average === null ? '—' : String(h.average), avgx: dn(q(h.average_exact)), dynamic: h.dynamic, auto: num(q(h.auto_target)), target: num(q(h.target)), on: h.auto_enabled, maxavg: h.max_average,
      rounds: h.money_rounds.map((r) => [r.number, r.max_average, r.hands]) }, cprofit: num(q(v.virtual.combined_profit)), vman: num(q(v.virtual.manual_added)),
    b9: c.b9.rows.map((r) => [r.count, r.node, num(q(r.addition)), e.decimalText(new e.Q(r.before.roundTo(2), 100n)), r.target === null ? null : e.decimalText(new e.Q(r.target.roundTo(2), 100n))]), b9on: c.b9.enabled,
    dist: c.distribution.map((r) => [String(r.deficit), num(q(r.addition))]), hdist: h.distribution.map((r) => [String(r.deficit), num(q(r.addition))]) };
  const norm = (o) => JSON.stringify(o, (k, x) => (k === 'avgx' || k === 'ma' || k === 'aa' ? dn(x) : (typeof x === 'string' && k !== 'average') ? num(x) : x));
  const pp = JSON.parse(JSON.stringify(p)); pp.cur.cd = pp.cur.cd.map((x) => (x === null ? null : num(x)));
  if (process.env.IGN255) for (const o of [mine, pp]) for (const w of [o.cur, o.his]) if (w) { delete w.average; delete w.avgx; delete w.dynamic; }   // 255：平均负与电脑版241有意不同
  if (norm(mine) !== norm(pp)) { bad++; if (bad <= 3) { const A = JSON.parse(norm(mine)), B = JSON.parse(norm(pp)), d = []; const walk = (x, y, path) => { if (JSON.stringify(x) === JSON.stringify(y)) return; if (x && y && typeof x === 'object' && !Array.isArray(x)) { for (const k of new Set([...Object.keys(x), ...Object.keys(y)])) walk(x[k], y[k], path + '.' + k); } else d.push(path + ' js=' + JSON.stringify(x).slice(0, 120) + ' py=' + JSON.stringify(y).slice(0, 120)); }; walk(A, B, ''); console.log('op', i, JSON.stringify(op), d.slice(0, 6).join(' | ')); } }
}
console.log(file, direction, 'ops', data.ops.length, 'mismatches', bad);
