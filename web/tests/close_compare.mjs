import * as e from '../src/engine.mjs'; import fs from 'fs';
const d = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')); let bad = 0;
const conv = (r) => ({ ...r, balance: e.cents(r.balance).toString() });
for (const c of d) { const r = e.describeClose(conv(c.b), c.first ? null : conv(c.a)); const m = { balance_change: r.balance_change, hand_change: r.hand_change, per_hand: r.per_hand, relation: r.relation, explanation: r.explanation, previous_wind: r.previous_wind };
  if (JSON.stringify(m) !== JSON.stringify(c.r)) { bad++; if (bad < 4) console.log(JSON.stringify(m), '\n', JSON.stringify(c.r)); } }
console.log('close log cases', d.length, 'mismatches', bad);
