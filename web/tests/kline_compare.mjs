import * as e from '../src/engine.mjs'; import fs from 'fs';
const d = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')); const k = e.kline([...d.symbols]);
let bad = 0, worst = 0; const cmp = (name, py, js) => { for (let i = 0; i < py.length; i++) { const a = py[i], b = js[i];
  if (a === null) { if (Number.isFinite(b)) { bad++; if (bad < 4) console.log(name, i, 'py NaN js', b); } continue; }
  const diff = Math.abs(a - b); const tol = 1e-3 * Math.max(1, Math.abs(a)); if (diff > tol) { bad++; if (bad < 6) console.log(name, i, a, b); } worst = Math.max(worst, diff / Math.max(1, Math.abs(a))); } };
cmp('closes', d.closes, k.closes); cmp('highs', d.highs, k.highs); cmp('lows', d.lows, k.lows);
for (const p of Object.keys(d.ma)) cmp('ma' + p, d.ma[p], k.ma[p]);
for (const f of ['bbMid', 'bbUp', 'bbLow', 'dif', 'dea', 'hist', 'K', 'D', 'J', 'rsi', 'pb']) cmp(f, d[f], k[f]);
for (const s of ['3', '4', '5']) cmp('bdir' + s, d.bdir[s], k.bdir[s]);
const r = e.klineRange(k, 5, Math.min(k.count - 1, 40)); if (JSON.stringify(r) !== JSON.stringify(d.range)) { bad++; console.log('range', r, d.range); }
console.log(process.argv[2], 'candles', k.count, 'mismatches', bad, 'worst rel', worst.toExponential(2));
