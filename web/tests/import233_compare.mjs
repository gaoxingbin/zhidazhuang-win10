// 233：导入电脑版241数据库（v233_desktop.py 加 OUTDIR 跑出来的，含改预盈、改单笔/删除虚拟追加、改手动总额、B9）后，
// 网页版重算的最后数字与电脑版最后一次快照逐项对照（预盈本回合／历史分开、资金回合最大平均负照电脑版另存的值）
import * as e from '../src/engine.mjs'; import { readDesktopFile } from '../src/importer.mjs'; import fs from 'fs';
const [jsonFile, dbFile, direction] = process.argv.slice(2), p = JSON.parse(fs.readFileSync(jsonFile, 'utf8')).snaps.at(-1);
const data = await readDesktopFile(new Uint8Array(fs.readFileSync(dbFile)), dbFile);
const book = e.bookFromImport(data, direction), ses = new e.Session(book); ses.rebuild(); const v = ses.view(), c = v.current, h = v.history;
const num = (x) => (x === null || x === undefined ? null : /^-?\d+(\.\d+)?$/.test(String(x)) ? String(Number(x)) : String(x));
const q = (x) => (x === null || x === undefined ? null : x instanceof e.Q ? e.decimalText(x) : typeof x === 'bigint' ? num(e.money(x)) : x);
const mine = { S: v.state.S, funds: num(q(v.funds)), average: c.average === null ? '—' : String(c.average), auto: num(q(c.auto_target)), manual: num(q(c.manual_target)), target: num(q(c.target)),
  rounds: c.money_rounds.map((r) => [r.number, r.max_average, r.hands]), hrounds: h.money_rounds.map((r) => [r.number, r.max_average, r.hands]), haverage: h.average === null ? '—' : String(h.average), htarget: num(q(h.target)),
  dist: c.distribution.map((r) => [String(r.deficit), num(q(r.addition))]), hdist: h.distribution.map((r) => [String(r.deficit), num(q(r.addition))]), b9on: c.b9.enabled, vman: num(q(v.virtual.manual_added)), cprofit: num(q(v.virtual.combined_profit)) };
const want = { S: p.S, funds: num(p.funds), average: p.cur.average, auto: num(p.cur.auto), manual: num(p.cur.manual), target: num(p.cur.target), rounds: p.cur.rounds, hrounds: p.his.rounds, haverage: p.his.average, htarget: num(p.his.target),
  dist: p.dist.map(([a, b]) => [a, num(b)]), hdist: p.hdist.map(([a, b]) => [a, num(b)]), b9on: p.b9on, vman: num(p.vman), cprofit: num(p.cprofit) };
const diffs = Object.keys(want).filter((k) => JSON.stringify(mine[k]) !== JSON.stringify(want[k]));
for (const k of diffs.slice(0, 5)) console.log(k, '\n js', JSON.stringify(mine[k]).slice(0, 300), '\n py', JSON.stringify(want[k]).slice(0, 300));
console.log(dbFile.split('/').slice(-2).join('/'), direction, 'hands', v.state.S, 'goal', e.money(book.goal), 'goalHis', e.money(book.goalHis ?? book.goal), 'observed', Object.keys(book.avgObserved || {}).length, 'warnings', data.warnings.length, 'diffs', diffs.length);
process.exitCode = diffs.length ? 1 : 0;
