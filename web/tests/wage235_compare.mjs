// 235：网页版对照电脑版241（见 wage235_desktop.py）：计时回合、时薪阶段、综合时薪
import * as e from '../src/engine.mjs'; import fs from 'fs';
const [file, direction] = process.argv.slice(2), data = JSON.parse(fs.readFileSync(file, 'utf8'));
const book = e.newBook(direction), ses = new e.Session(book); let bad = 0;
// 数字统一成 18 位小数比较（电脑版 Decimal 28 位有效数字，末位有舍入）
const n18 = (x) => { if (x === null || x === undefined) return null; const q = x instanceof e.Q ? x : typeof x === 'bigint' ? e.Q.cents(x) : (() => { let t = String(x); const m = /^(-?[\d.]+)E([+-]?\d+)$/i.exec(t); if (m) { const k = Number(m[2]); const base = m[1]; const [a0, f0 = ''] = base.replace('-', '').split('.'); let digits = a0 + f0, point = a0.length + k; if (point <= 0) { digits = '0'.repeat(1 - point) + digits; point = 1; } digits = digits.padEnd(point, '0'); t = (base.startsWith('-') ? '-' : '') + digits.slice(0, point) + '.' + digits.slice(point) + '0'; } const neg = t.startsWith('-'); const [a, f = ''] = t.replace('-', '').split('.'); return new e.Q(BigInt((neg ? '-' : '') + (a || '0') + f), 10n ** BigInt(f.length)); })(); return String(q.roundTo(18)); };
for (let i = 0; i < data.ops.length; i++) {
  const op = data.ops[i];
  try {
    let r = {};
    if (op[0] === 'rec') r = ses.record(op[1], op[2]); else if (op[0] === 'tie') r = ses.record('T', '0'); else if (op[0] === 'quick') r = ses.quick(op[1], op[2]);
    else if (op[0] === 'crate') r = ses.setClockRate(op[1]); else if (op[0] === 'cend') r = ses.finishClock(op[1] === null ? undefined : op[1]); else if (op[0] === 'wage') r = ses.setWageRate(op[1]);
    else if (op[0] === 'skip') { const o = op[1]; let threw = false; try { if (o[0] === 'crate') ses.setClockRate(o[1]); else if (o[0] === 'cend') ses.finishClock(o[1] === null ? undefined : o[1]); else if (o[0] === 'wage') ses.setWageRate(o[1]); else threw = true; } catch { threw = true; } if (!threw) { console.log(i, 'JS did not throw', JSON.stringify(op)); bad++; } }
    if (r && r.rebuild) ses.rebuild();
  } catch (err) { console.log(i, 'JS threw', err.message, op); bad++; }
  const cv = ses.engine.clockView(), p = data.snaps[i];
  const mine = { clock: cv.clock.map((r) => [r.number, r.count, r.rate, r.ended, r.time === null ? null : [r.time.hours, n18(r.time.minutes), n18(r.time.hours_decimal)]]),
    wages: cv.wages.map((w) => [w.after, w.rate, w.count, n18(w.profit), n18(w.hours), n18(w.hourly)]), total: [cv.total.count, n18(cv.total.profit), n18(cv.total.hours), n18(cv.total.hourly)] };
  const py = { clock: p.clock.map((r) => [r[0], r[1], r[2], r[3], r[4] === null ? null : [r[4][0], n18(r[4][1]), n18(r[4][2])]]), wages: p.wages.map((w) => [w[0], w[1], w[2], n18(w[3]), n18(w[4]), n18(w[5])]), total: [p.total[0], n18(p.total[1]), n18(p.total[2]), n18(p.total[3])] };
  if (JSON.stringify(mine) !== JSON.stringify(py)) { bad++; if (bad <= 3) console.log('op', i, JSON.stringify(op), '\n js', JSON.stringify(mine).slice(0, 400), '\n py', JSON.stringify(py).slice(0, 400)); }
}
console.log(file, direction, 'ops', data.ops.length, 'mismatches', bad);
