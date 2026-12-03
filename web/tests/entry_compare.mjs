import * as e from '../src/engine.mjs'; import fs from 'fs';
const d = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')); const S = e.defaultEntrySettings(); const c = d.cfg || {}; for (const k of ['enabled', 'manual', 'graph']) Object.assign(S[k], c[k] || {}); for (const k of ['stakes', 'casinoAmount', 'casinoEnabled', 'progression']) if (k in c) S[k] = c[k];
const t = new e.EntryTracker(S.stakes); let bad = 0;
for (let i = 0; i < d.ops.length; i++) {
  const a = e.entryAdvice(t.state(), t.roadSymbols(), S), p = d.out[i];
  const mine = { caption: a.caption, suggested: a.suggested, source: a.source };
  if (JSON.stringify(mine) !== JSON.stringify(p)) { bad++; if (bad < 6) console.log(i, 'js', JSON.stringify(mine), 'py', JSON.stringify(p)); }
  const [sym, stake, src] = d.ops[i]; if (stake === '0.2') continue; t.consume(sym, stake, src);
}
console.log(process.argv[2], 'hands', d.ops.length, 'mismatches', bad);
