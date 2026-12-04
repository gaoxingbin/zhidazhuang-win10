// 235：网页版对照电脑版241（见 rec235_desktop.py）：庄闲回归、区间真实盈亏、资金回合明细表
import * as e from '../src/engine.mjs'; import fs from 'fs';
const [file, direction] = process.argv.slice(2), data = JSON.parse(fs.readFileSync(file, 'utf8'));
const book = e.newBook(direction), ses = new e.Session(book); let bad = 0;
const toQ = (x) => { const t = String(x); const neg = t.startsWith('-'); const [a, f = ''] = t.replace('-', '').split('.'); return new e.Q(BigInt((neg ? '-' : '') + (a || '0') + f), 10n ** BigInt(f.length)); };
const N = (x) => (x === null || x === undefined ? null : x instanceof e.Q ? String(x.roundTo(18)) : typeof x === 'bigint' ? String(e.Q.cents(x).roundTo(18)) : typeof x === 'number' ? String(x) : typeof x === 'boolean' ? x : /^-?\d+(\.\d+)?$/.test(String(x)) ? String(toQ(x).roundTo(18)) : x);
const norm = (o) => JSON.stringify(o, (k, x) => (x && typeof x === 'object' ? x : N(x)));
const MONEYK = ['max_assets', 'real_profit', 'virtual_goal', 'unrecovered_goal'];
const row = (r) => { const o = {}; for (const k of ['number', 'max_average', 'end', 'end_event', 'type', 'hands', 'direction', 'max_downwind', 'max_upwind', 'end_diff', 'max_capacity', 'capacity_partial', ...MONEYK]) o[k] = MONEYK.includes(k) ? N(typeof r[k] === 'bigint' ? r[k] : r[k]) : r[k]; const d = r.max_capacity_details; o.det = d ? Object.fromEntries(Object.entries(d).map(([k, v]) => [k, N(v)])) : null; return o; };
const prow = (r) => { const o = {}; for (const k of ['number', 'max_average', 'end', 'end_event', 'type', 'hands', 'direction', 'max_downwind', 'max_upwind', 'end_diff', 'max_capacity', 'capacity_partial', ...MONEYK]) o[k] = MONEYK.includes(k) ? N(r[k]) : r[k]; const d = r.max_capacity_details; o.det = d ? Object.fromEntries(Object.entries(d).map(([k, v]) => [k, N(v)])) : null; return o; };
let si = 0;
for (let i = 0; i < data.ops.length; i++) {
  const op = data.ops[i];
  try {
    let r = {};
    if (op[0] === 'cash') r = ses.cash(op[1]); else if (op[0] === 'virt') r = ses.addVirtual(op[1]); else if (op[0] === 'close') r = ses.finishMoneyRound();
    else if (op[0] === 'quick') r = ses.quick(op[1], op[2]); else if (op[0] === 'rec') r = ses.record(op[1], op[2], { restart: op[3] }); else if (op[0] === 'tie') r = ses.record('T', '0');
    else if (op[0] === 'rrate') r = ses.setRecoveryRate(op[1]);
    else if (op[0] === 'skip') { const o = op[1]; let threw = false; try { if (o[0] === 'rrate') ses.setRecoveryRate(o[1]); else if (o[0] === 'close') ses.finishMoneyRound(); else threw = true; } catch { threw = true; } if (!threw) { console.log(i, 'JS did not throw', JSON.stringify(op)); bad++; } }
    if (r && r.rebuild) ses.rebuild();
  } catch (err) { console.log(i, 'JS threw', err.message, op); bad++; }
  const p = data.snaps[si]; if (!p || p.i !== i) continue; si++;
  const v = ses.view(), iv = e.intervalByCount(book, p.iv.start, p.iv.end);
  const mine = { rec: ['latest'].flatMap((o) => ses.engine.recovery.view(o)), rate: book.recoveryRate || '100', iv: { start: iv.start, end: iv.end, count: iv.count, profit: N(iv.profit), average: N(iv.average) }, mr: v.current.money_rounds.map(row), hmr: v.history.money_rounds.map(row) };
  const py = { rec: p.rec, rate: p.rate, iv: { ...p.iv, profit: N(p.iv.profit), average: N(p.iv.average) }, mr: p.mr.map(prow), hmr: p.hmr.map(prow) };
  if (norm(mine) !== norm(py)) { bad++; if (bad <= 3) { const A = JSON.parse(norm(mine)), B = JSON.parse(norm(py)), d = []; const walk = (x, y, path) => { if (JSON.stringify(x) === JSON.stringify(y)) return; if (x && y && typeof x === 'object') { for (const k of new Set([...Object.keys(x), ...Object.keys(y)])) walk(x[k], y[k], path + '.' + k); } else d.push(path + ' js=' + JSON.stringify(x) + ' py=' + JSON.stringify(y)); }; walk(A, B, ''); console.log('op', i, d.slice(0, 6).join(' | ')); } }
}
console.log(file, direction, 'ops', data.ops.length, 'snaps', si, 'mismatches', bad);
