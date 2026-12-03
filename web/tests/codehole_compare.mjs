import * as e from '../src/engine.mjs'; import fs from 'fs';
const d = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')); let bad = 0;
for (const [i, c] of d.entries()) {
  const v = { ...c.v, net: e.cents(c.v.net), initial: e.cents(c.v.initial), account_assets: e.cents(c.v.account_assets) };
  const m = { present: e.codeHolePresent(v, c.base, 'B'), avg: e.codeHoleAverage(v, c.base, 'B'), pv: e.codeHolePreviews(v, c.base, c.stake, 'B'), disp: e.assetDisplay(v, 'B'), disp2: e.assetDisplay(v, 'B', true) };
  const want = { present: c.present, avg: c.avg, pv: c.pv, disp: c.disp, disp2: c.disp2 };
  if (JSON.stringify(m) !== JSON.stringify(want)) { bad++; if (bad < 5) for (const k of Object.keys(m)) if (JSON.stringify(m[k]) !== JSON.stringify(want[k])) console.log(i, k, JSON.stringify(m[k]), JSON.stringify(want[k]), JSON.stringify(c.v), c.base, c.stake); }
}
console.log('code hole / asset display cases', d.length, 'mismatches', bad);
