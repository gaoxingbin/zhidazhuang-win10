import * as e from '../engine.mjs'; import fs from 'fs';
const d = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')); const dir = process.argv[3] || 'B';
const book = e.newBook(dir); const ses = new e.Session(book); const c = d.cfg || {};
if (Object.keys(c).length) { ses.setEntry(c); ses.rebuild(); }
let bad = 0;
for (let i = 0; i < d.ops.length; i++) {
  const v = ses.view().entry, p = d.out[i];
  const mine = { caption: v.caption, suggested: v.suggested, source: v.source }, want = { ...p, caption: e.mirrorText(p.caption, dir) };
  if (JSON.stringify(mine) !== JSON.stringify(want)) { bad++; if (bad < 4) console.log(i, JSON.stringify(mine), JSON.stringify(want)); }
  const [sym, stake] = d.ops[i]; const real = dir === 'P' ? (sym === 'B' ? 'P' : 'B') : sym;
  ses.record(real, stake);
  if (i === 1500) { const b2 = e.deserialize(e.serialize(book)); const s2 = new e.Session(b2); s2.rebuild(); if (JSON.stringify(s2.view().entry) !== JSON.stringify(ses.view().entry)) { bad++; console.log('roundtrip differs'); } }
}
console.log(process.argv[2], dir, 'hands', d.ops.length, 'mismatches', bad);
