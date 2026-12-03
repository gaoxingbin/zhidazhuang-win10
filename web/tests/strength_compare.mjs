import * as e from '../src/engine.mjs'; import fs from 'fs';
const d = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')); const t = new e.StrengthTracker(); let bad = 0;
const r9 = (x) => (x === null || Number.isNaN(x) ? null : Math.round(x * 1e9) / 1e9), r6 = (x) => Math.round(x * 1e6) / 1e6;
const mapObj = (m) => Object.fromEntries([...m.entries()].map(([a, b]) => [String(a), b]));
const cyc = (c) => Object.fromEntries(Object.entries(c).map(([k, v]) => [k, { ...v, histogram: mapObj(v.histogram), gap_hist: mapObj(v.gap_hist), triple: { ...v.triple, histogram: mapObj(v.triple.histogram), net: r6(v.triple.net), max_drawdown: r6(v.triple.max_drawdown) }, records: null, rate: v.rate === null ? null : r9(v.rate) }]));
const norm = (o) => JSON.stringify(o, Object.keys(o).sort());
const deep = (x) => JSON.stringify(x, (k, v) => (v && typeof v === 'object' && !Array.isArray(v) ? Object.fromEntries(Object.keys(v).sort().map((kk) => [kk, v[kk]])) : v));
for (let i = 0; i < d.syms.length; i++) {
  t.consume(d.syms[i]); const v = t.view(), p = d.snaps[i];
  const m = { double_signal: v.double_signal, fusion_signal: v.fusion_signal, fusion_new_signal: v.fusion_new_signal, recent: v.recent, previous: v.previous, total: v.total, short: v.short, signal: v.signal, side: v.side, remaining: v.remaining,
    wave: v.wave, peak: v.peak, point: v.points[v.points.length - 1], opening: v.openings[v.openings.length - 1], marker: v.markers[v.markers.length - 1], dmarker: v.double_markers[v.double_markers.length - 1], sbr: v.short_banker_region,
    chop: r9(v.chop), flip: v.flip ? [v.flip.flips, v.flip.percent, v.flip.shape] : null, lsi60: r9(v.lsi60), lsi60_state: v.lsi60_state };
  if (p.double_cycles) { m.double_cycles = cyc(v.double_cycles); m.fusion_cycles = cyc(v.fusion_cycles); }
  if (deep(m) !== deep(p)) { bad++; if (bad < 4) { for (const k of Object.keys(p)) if (deep(m[k]) !== deep(p[k])) console.log(i, k, deep(m[k]).slice(0, 300), '|', deep(p[k]).slice(0, 300)); } }
}
console.log(process.argv[2], 'hands', d.syms.length, 'mismatches', bad);
