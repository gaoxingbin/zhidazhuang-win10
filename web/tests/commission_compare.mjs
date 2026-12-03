// 手机版抽水统计、强弱逐条记录 对 电脑版221（tests/commission_desktop.py）
import * as e from '../src/engine.mjs'; import fs from 'fs';
const d = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')), book = e.newBook('B'), ses = new e.Session(book); let bad = 0, k = 0;
for (let i = 0; i < d.ops.length; i++) {
  const [sym, stake, t] = d.ops[i]; ses.record(sym, stake); book.store.t[book.store.length - 1] = t;
  if (k < d.out.length && d.out[k][0] === i) { const [, now, total, undated, days, session] = d.out[k++]; ses.rebuild(); const m = e.commissionStats(book, now);
    const want = JSON.stringify({ total, undated, days, session }), mine = JSON.stringify({ total: m.total, undated: m.undated, days: m.days, session: m.session });
    if (want !== mine) { bad++; if (bad < 4) console.log('at', i, '\n js', mine.slice(0, 400), '\n py', want.slice(0, 400)); } }
}
ses.rebuild(); const sv = ses.engine.strengthView();
for (const [model, key] of [['double', 'double_cycles'], ['fusion', 'fusion_cycles']]) for (const side of ['1', '-1']) {
  const mine = JSON.stringify(sv[key][side].records), want = JSON.stringify(d.records[model][side]); if (mine !== want) { bad++; console.log('records differ', model, side, mine.slice(0, 120), want.slice(0, 120)); } }
console.log('commission checkpoints', d.out.length, 'strength records', Object.values(d.records.double).reduce((a, r) => a + r.length, 0), 'mismatches', bad); process.exitCode = bad ? 1 : 0;
