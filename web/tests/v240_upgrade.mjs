// 230：旧账本升级对照（见 v240_upgrade.py）：第一段按221记（没有开关），升级后第二段对照电脑版240
import * as e from '../src/engine.mjs'; import fs from 'fs';
const [f1, f2, direction] = process.argv.slice(2), d1 = JSON.parse(fs.readFileSync(f1)), d2 = JSON.parse(fs.readFileSync(f2));
let book = e.newBook(direction); delete book.autoSwitch; delete book.avgRealSince; let ses = new e.Session(book), bad = 0;
const run = (op) => { let r = {}; try { if (op[0] === 'virt') r = ses.addVirtual(op[1]); else if (op[0] === 'close') r = ses.finishMoneyRound(); else if (op[0] === 'sw') r = ses.setAutoEnabled(op[1]); else if (op[0] === 'rec') r = ses.record(op[1], op[2]); } catch (err) { if (op[0] !== 'skip') { console.log('threw', err.message, op); bad++; } } if (r && r.rebuild) ses.rebuild(); };
// 第一段用旧公式：临时把开关当作一直开、平均负按升级前（全部记作升级前）
for (const op of d1.ops) run(op);
delete book.avgObserved;   // 229～232 的网页版账本没有“看到过的最大平均负”表（233 才有）
e.upgrade240(book); ses = new e.Session(book); ses.rebuild();
const snap = () => { const v = ses.view(), c = v.current, h = v.history, n = (x) => String(Number(e.money(x)));
  return { S: v.state.S, avg: c.average === null ? '—' : String(c.average), his: h.average === null ? '—' : String(h.average), auto: n(c.auto_target), hauto: n(h.auto_target), on: c.auto_enabled,
    maxavg: c.max_average, rounds: c.money_rounds.map((r) => [r.number, r.max_average]), hrounds: h.money_rounds.map((r) => [r.number, r.max_average]) }; };
const cmp = (i, p) => { const a = JSON.stringify(snap()), b = JSON.stringify({ ...p, auto: String(Number(p.auto)), hauto: String(Number(p.hauto)) }); if (a !== b) { bad++; if (bad <= 3) console.log(i, '\n js', a.slice(0, 400), '\n py', b.slice(0, 400)); } };
cmp(-1, d2.snaps[0]); d2.ops.forEach((op, i) => { run(op); cmp(i, d2.snaps[i + 1]); });
console.log('upgrade', direction, 'phase1', d1.ops.length, 'phase2', d2.ops.length, 'mismatches', bad);
