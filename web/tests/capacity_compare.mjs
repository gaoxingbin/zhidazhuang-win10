// 228：可动用注码对照（tests/capacity_desktop.py 生成）
import * as e from '../src/engine.mjs'; import fs from 'fs';
const [file, direction] = process.argv.slice(2); const d = JSON.parse(fs.readFileSync(file, 'utf8'));
const book = e.newBook(direction), ses = new e.Session(book); let bad = 0;
const m2 = (c) => (c === null ? null : e.money(c)), num = (x) => (x === null ? null : String(Number(x)));
const side = (v) => { const r = v.reserve; return { total: num(m2(r.total)), remaining: num(m2(r.remaining)), avg: r.real_average === null ? null : num(e.money(r.real_average)), cap: r.capacity,
  avgw: r.real_average === null ? '—' : e.whole(r.real_average), maxcap: v.money_max_capacity, partial: v.money_capacity_partial,
  text: e.capacityText(v.money_max_capacity, v.money_max_capacity_details, v.money_capacity_partial), rounds: v.money_rounds.map((x) => [x.number, x.max_capacity ?? null, x.capacity_partial ?? false]) }; };
d.ops.forEach((op, i) => {
  try { let r = {};
    if (op[0] === 'reserve') r = ses.setReserve(op[1]); else if (op[0] === 'cash') r = ses.cash(op[1]); else if (op[0] === 'virt') r = ses.addVirtual(op[1]);
    else if (op[0] === 'close') r = ses.finishMoneyRound(); else if (op[0] === 'quick') r = ses.quick(op[1], op[2]); else if (op[0] === 'rec') r = ses.record(op[1], op[2], { restart: op[3] });
    if (r && r.rebuild) ses.rebuild();
  } catch (err) { if (op[0] !== 'skip') { bad++; console.log(i, 'JS threw', err.message, op); } }
  const v = ses.view(), p = d.snaps[i], A = JSON.stringify({ cur: side(v.current), his: side(v.history) }), B = JSON.stringify({ cur: { ...p.cur, total: num(p.cur.total), remaining: num(p.cur.remaining), avg: num(p.cur.avg) }, his: { ...p.his, total: num(p.his.total), remaining: num(p.his.remaining), avg: num(p.his.avg) } });
  if (A !== B) { bad++; if (bad < 4) console.log(i, JSON.stringify(op), '\n web', A, '\n desk', B); }
});
// 全部从头重算一次也要一样（导入/修改后的重算路径）
const full = new e.Engine(book).catchUp().view(), inc = ses.view(); if (JSON.stringify(side(full.current)) !== JSON.stringify(side(inc.current))) { bad++; console.log('重算不一致'); }
console.log(file.split('/').pop(), direction, 'ops', d.ops.length, 'mismatches', bad); process.exitCode = bad ? 1 : 0;
