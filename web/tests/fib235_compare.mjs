import * as e from '../src/engine.mjs'; import fs from 'fs';
const d = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')); let bad = 0; const say = (...a) => { if (bad++ < 6) console.log(...a); };
const eq = (a, b) => JSON.stringify(a, (_, v) => (typeof v === 'number' ? Math.round(v * 1e9) / 1e9 : v)) === JSON.stringify(b, (_, v) => (typeof v === 'number' ? Math.round(v * 1e9) / 1e9 : v));
for (const [i, r] of d.cases.entries()) {
  try { const m = e.retracementMeasure(r.pts); if (r.err) say(i, 'should err'); else { if (!eq(m, r.m)) say(i, 'm', m, r.m); if (!eq(e.levelsForWave(r.pts), r.two)) say(i, 'two', e.levelsForWave(r.pts), r.two); if (!eq(e.levelsForWave(r.pts, true), r.all)) say(i, 'all'); } }
  catch (x) { if (x.message !== r.err) say(i, 'err', x.message, r.err); }
  const cur = e.visibleWaveReference(r.pts.slice(0, 2), d.highs, d.lows, r.vis, r.sel); if (!eq(cur, r.cur)) say(i, 'cur', cur, r.cur);
  if (!eq(e.nearestFibLevels(r.pts[0][1], r.pts[1][1], cur), r.near)) say(i, 'near', e.nearestFibLevels(r.pts[0][1], r.pts[1][1], cur), r.near);
  const span = r.pts[0][1] - r.pts[1][1]; if (!eq(e.fibNearestThree(span ? (cur - r.pts[1][1]) / span : 0), r.three)) say(i, 'three');
}
console.log(process.argv[2], 'cases', d.cases.length, 'mismatches', bad);
