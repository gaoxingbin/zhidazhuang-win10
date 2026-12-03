import * as e from '../src/engine.mjs'; import fs from 'fs';
const d = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')); const book = e.newBook('B'); const ses = new e.Session(book); let bad = 0, k = 0;
const same = (a, b) => Math.abs(Number(a) - Number(b)) < 1e-9;
for (let i = 0; i < d.ops.length; i++) {
  const o = d.ops[i]; if (o[0] === 'U') ses.cash(o[1]); else ses.record(o[0], o[1], { restart: o[2] });
  if (k < d.out.length && d.out[k][0] === i) { const [, round, ended, base, pts] = d.out[k++]; const m = e.currentRoundCurve(book);
    const ok = m.round === round && m.ended === ended && same(m.base, base) && m.points.length === pts.length && m.points.every((p, j) => p[0] === pts[j][0] && same(p[1], pts[j][1]));
    if (!ok) { bad++; if (bad < 4) console.log('at', i, JSON.stringify({ round: m.round, ended: m.ended, base: m.base, n: m.points.length, tail: m.points.slice(-2) }), JSON.stringify({ round, ended, base, n: pts.length, tail: pts.slice(-2) })); } }
}
console.log('round_curve checkpoints', d.out.length, 'mismatches', bad); process.exitCode = bad ? 1 : 0;
