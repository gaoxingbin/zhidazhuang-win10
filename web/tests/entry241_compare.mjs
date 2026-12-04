// 232：网页版买点（无信号买庄 238/239、注码组合 241）对 电脑版241（tests/entry241_desktop.py 的输出）逐口对照
import * as e from '../src/engine.mjs'; import fs from 'fs';
const d = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')), c = d.cfg;
const S = { stakes: c.stakes, enabled: c.enabled, manual: c.manual, player: c.player, graph: c.graph, unified: c.unified, playerEnabled: c.player_enabled,
  ratioPercent: c.ratio_percent, ratioSource: c.ratio_source, casinoAmount: c.casino_amount, casinoEnabled: c.casino_enabled, progression: c.third };
const t = new e.EntryTracker(c.stakes), st = new e.StrengthTracker(), follow = new e.BetFollower(), combo = e.comboSettings(c.combo); let bet = '', bad = 0, ns = 0, nsAmt = 0, changed = 0;
const num = (x) => (x === '—' ? '—' : String(Number(x)));
for (let i = 0; i < d.ops.length; i++) {
  const op = d.ops[i], want = d.out[i], sm = op.small;
  const sr = { ...sm, net: e.cents(sm.net) }, items = e.comboValues(op.current, sr, c.hole_base, combo.increment, 'B'), total = e.comboTotal(items, combo.checks);
  const basis = { ...op.basis, average: total };
  const a = e.entryAdvice221(t.state(), t.roadSymbols(), S, basis, st.view(), c.mode, { dir: 'B', sr });
  const r = follow.apply(a, bet); bet = r.bet;
  const cap = e.entryCaptions(a, bet);
  const mine = { bank: cap.bank, player: cap.player, details: a.details, bet, dir: r.direction === 'P' ? '闲' : '庄', source: a.source, ns: a.noSignal, avg: num(total) };
  const py = { bank: want.bank, player: want.player, details: want.details, bet: want.bet, dir: want.dir, source: want.source, ns: want.text.startsWith('无信号买庄') ? want.text : '', avg: num(want.ratio_average) };
  if (a.noSignal) { ns++; if (a.noSignal.includes(' ')) nsAmt++; }
  // 236：同时几个买点时下一注不再清空（照用户要求：自动胜进金额，否则平均负四舍五入到整十），与电脑版241有意不同
  if (a.manualChoice && mine.bet !== py.bet) { const prog = a.quotes.find((q) => q && q.automatic_progression), want = prog ? String(prog.amount || '').trim() : a.avgFill || ''; if (want && mine.bet === want) { py.bet = mine.bet; changed++; } }
  if (JSON.stringify(mine) !== JSON.stringify(py)) { bad++; if (bad <= 5) console.log('hand', i, '\n js', JSON.stringify(mine), '\n py', JSON.stringify(py)); }
  if (op.edit !== null) bet = op.edit;
  if (op.stake === '0.2') continue;
  t.consume(op.sym, op.stake, op.source); st.consume(op.sym);
}
console.log(process.argv[2].split('/').pop(), 'player', c.player_enabled, 'hands', d.ops.length, '无信号买庄', ns, '带金额', nsAmt, '236改为自动填', changed, 'mismatches', bad);
process.exitCode = bad ? 1 : 0;
