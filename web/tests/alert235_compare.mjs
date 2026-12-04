// node tests/alert235_compare.mjs file.json
import { readFileSync } from 'node:fs';
import { TransitionTracker, bollingerZone } from '../src/engine.mjs';
const steps = JSON.parse(readFileSync(process.argv[2], 'utf8')); const t = new TransitionTracker(); let bad = 0, evs = 0;
for (const [k, s] of steps.entries()) {
  let rh = 0; for (const c of s.road) rh = (Math.imul(rh, 31) + c.charCodeAt(0)) >>> 0;
  const road = { count: s.road.length, rh, tail: s.road.slice(-21) };
  const ev = t.update(road, s.mode, s.states, s.boll); evs += ev.length;
  if (JSON.stringify(ev) !== JSON.stringify(s.events) || bollingerZone(road.tail) !== s.zone) { if (bad++ < 5) console.log('step', k, JSON.stringify(ev), JSON.stringify(s.events), s.zone); }
}
console.log(process.argv[2], 'steps', steps.length, 'events', evs, 'mismatches', bad);
