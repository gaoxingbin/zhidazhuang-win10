// 手机版账本里的买点（Session.view().entry）= 用同样的牌重新从头算的 221 买点；备份导出导入后不变。庄、闲两版。
import * as e from '../src/engine.mjs'; import fs from 'fs';
const d = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')), dir = process.argv[3] || 'B', c = d.cfg;
const S = { stakes: c.stakes, enabled: c.enabled, manual: c.manual, player: c.player, graph: c.graph, unified: c.unified, playerEnabled: c.player_enabled,
  ratioPercent: c.ratio_percent, ratioSource: c.ratio_source, casinoAmount: c.casino_amount, casinoEnabled: c.casino_enabled, progression: c.third };
const book = e.newBook(dir), ses = new e.Session(book); ses.setEntry(S); ses.rebuild();
const t = new e.EntryTracker(c.stakes), st = new e.StrengthTracker(); let bad = 0;
for (let i = 0; i < d.ops.length; i++) {
  const v = ses.view(), mine = v.entry, want = e.entryAdvice221(t.state(), t.roadSymbols(), S, e.linkBasis(v.current, e.settings221(S)), st.view(), '86版');
  if (JSON.stringify(mine) !== JSON.stringify(want)) { bad++; if (bad < 4) console.log(i, JSON.stringify(mine).slice(0, 300), '\n', JSON.stringify(want).slice(0, 300)); }
  const op = d.ops[i], real = dir === 'P' ? (op.sym === 'B' ? 'P' : 'B') : op.sym;
  ses.record(real, op.stake);
  if (op.stake !== '0.2') { t.consume(op.sym, op.stake, mine.source); st.consume(op.sym); }
  if (i === 1500) { const b2 = e.deserialize(e.serialize(book)), s2 = new e.Session(b2); s2.rebuild(); if (JSON.stringify(s2.view().entry) !== JSON.stringify(ses.view().entry)) { bad++; console.log('roundtrip differs'); } }
}
console.log('entry_engine', dir, 'hands', d.ops.length, 'mismatches', bad); process.exitCode = bad ? 1 : 0;
