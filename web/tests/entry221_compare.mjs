// 手机版 221 买点显示 对 电脑版 221（tests/entry221_desktop.py 的输出）逐口对照
import * as e from '../src/engine.mjs'; import fs from 'fs';
const d = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')), c = d.cfg;
const S = { stakes: c.stakes, enabled: c.enabled, manual: c.manual, player: c.player, graph: c.graph, unified: c.unified, playerEnabled: c.player_enabled,
  ratioPercent: c.ratio_percent, ratioSource: c.ratio_source, casinoAmount: c.casino_amount, casinoEnabled: c.casino_enabled, progression: c.third };
const t = new e.EntryTracker(c.stakes), st = new e.StrengthTracker(), follow = new e.BetFollower(); let bet = '', bad = 0;
for (let i = 0; i < d.ops.length; i++) {
  const op = d.ops[i], want = d.out[i];
  const a = e.entryAdvice221(t.state(), t.roadSymbols(), S, op.basis, st.view(), c.mode);
  const r = follow.apply(a, bet); bet = r.bet;
  const cap = e.entryCaptions(a, bet);
  const mine = { bank: cap.bank, player: cap.player, details: a.details, bet, dir: r.direction === 'P' ? '闲' : '庄', source: a.source };
  if (JSON.stringify(mine) !== JSON.stringify(want)) { bad++; if (bad <= 5) console.log('hand', i, '\n js', JSON.stringify(mine), '\n py', JSON.stringify(want)); }
  if (op.edit !== null) bet = op.edit;
  if (op.stake === '0.2') continue;
  t.consume(op.sym, op.stake, op.source); st.consume(op.sym);
}
console.log(process.argv[2].split('/').pop(), 'player', c.player_enabled, 'ratio', c.ratio_percent, c.ratio_source, 'hands', d.ops.length, 'mismatches', bad);
process.exitCode = bad ? 1 : 0;
