// node tests/kline235_compare.mjs file.json
import * as e from '../src/engine.mjs'; import fs from 'fs';
const d = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')); const k = e.kline([...d.symbols]); let bad = 0; const say = (...a) => { if (bad++ < 8) console.log(...a); };
const num = (name, py, js) => { for (let i = 0; i < py.length; i++) { const a = py[i], b = js[i]; if (a === null ? Number.isFinite(b) : !(Math.abs(a - b) <= 1e-6 * Math.max(1, Math.abs(a)))) say(name, i, a, b); } };
for (const f of ['chop', 'lsi', 'lsi60']) num(f, d[f], k[f]);
for (const f of ['lsiS', 'lsi60S', 'pat', 'conf', 'dmark']) for (let i = 0; i < d[f].length; i++) if (d[f][i] !== k[f][i]) say(f, i, d[f][i], k[f][i]);
const seg = (s) => (s ? s.map((p) => [p.index, p.price, p.confirmed_at, p.kind]) : null);
const close = (a, b) => JSON.stringify(a, (_, v) => (typeof v === 'number' ? Math.round(v * 1e6) / 1e6 : v)) === JSON.stringify(b, (_, v) => (typeof v === 'number' ? Math.round(v * 1e6) / 1e6 : v));
for (const p of d.pts) {
  const mi = k.minor.segmentAt(p.i), ma = k.major.segmentAt(p.i);
  if (!close(seg(mi), p.minor) || !close(seg(ma), p.major)) say('seg', p.i, JSON.stringify(seg(mi)), JSON.stringify(p.minor));
  const rb = k.rebound.levelsAt(p.i); if (!close(rb, p.reb)) say('reb', p.i, JSON.stringify(rb), JSON.stringify(p.reb));
  if (e.waveDetail(k, 3, p.i) !== p.d3) say('d3', p.i, e.waveDetail(k, 3, p.i), '\n', p.d3);
  if (e.waveDetail(k, 5, p.i) !== p.d5) say('d5', p.i, e.waveDetail(k, 5, p.i), '\n', p.d5);
  const nr = [mi, ma].map((s) => (s ? e.waveNearby(s, k.closes[p.i]) : null)); if (!close(nr, p.near)) say('near', p.i, JSON.stringify(nr), JSON.stringify(p.near));
  const h = e.bollPositionHint(k.pb[p.i], p.i ? k.pb[p.i - 1] : NaN); if (h !== p.hint) say('hint', p.i, h, p.hint);
}
console.log(process.argv[2], 'candles', k.count, 'conf', k.conf.filter(Boolean).length, 'mismatches', bad);
