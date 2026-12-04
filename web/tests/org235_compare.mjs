// 235：盈亏整理对照（见 org235_desktop.py）：网页版 orgLayout 等函数逐步重放电脑版的操作
import * as e from '../src/engine.mjs'; import fs from 'fs';
const cases = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')); let bad = 0, steps = 0;
const dec = (q) => { const t = e.decimalText(q); return t; };
const pyNorm = (t) => e.decimalText(e.orgParse(t));
for (const [ci, c] of cases.entries()) {
  const rows = c.rows.map((r) => ({ id: r.id, count: r.count, profit: e.cents(r.profit) }));
  let st = { hidden: [], order: [], overrides: {}, roundModes: {} }, sort = 'normal', natural = false, lay = e.orgLayout(rows, st, sort, natural);
  // 电脑版刚建对象时 display_entries 还没有：第一步之前先算一次
  for (const [k, op] of c.ops.entries()) {
    const ids = lay.display.map(([rid]) => rid);
    if (op[0] === 'sort') { sort = op[1]; natural = op[1] === 'normal'; }
    else if (op[0] === 'mark') { if (st.roundModes[op[1]] === undefined) st.roundModes = { ...st.roundModes, [op[1]]: 'normal' }; }
    else if (op[0] === 'rsort') { if (sort === 'normal' && natural) st.roundModes = Object.fromEntries(Object.keys(st.roundModes).map((x) => [x, 'original'])); else st.roundModes = { ...st.roundModes }; st.roundModes[op[1]] = op[2] === 'normal' ? 'original' : op[2]; sort = 'normal'; natural = false; }
    else if (op[0] === 'hide') st.hidden = [...new Set([...st.hidden, op[1]])];
    else if (op[0] === 'edit') { const amt = e.orgParse(op[2]), orig = c.rows.find((r) => String(r.id) === op[1]); const ov = { ...st.overrides }; if (orig && amt.eq(e.orgParse(orig.profit))) delete ov[op[1]]; else ov[op[1]] = op[2]; st.overrides = ov; }
    else if (op[0] === 'local') { const ch = e.orgSortSelected(lay.display, op[1], op[2]); if (JSON.stringify(ch.map((x) => x[0])) !== JSON.stringify(ids) || ch.some((x, i) => !x[1].eq(lay.display[i][1]))) { sort = 'normal'; natural = false; st.order = ch.map((x) => x[0]); } }
    else if (op[0] === 'move') { if (op[1] !== op[2]) { const ch = e.orgMoved(lay.display, op[1], op[2]); if (JSON.stringify(ch.map((x) => x[0])) !== JSON.stringify(ids)) { sort = 'normal'; natural = false; st.order = ch.map((x) => x[0]); } } }
    lay = e.orgLayout(rows, st, sort, natural); steps++;
    const mine = { cells: [...lay.cells].map(([k2, v]) => [k2, v[0], dec(v[1])]), div: [...lay.dividers].map(([k2, v]) => [k2, v[0], v[1]]) };
    const py = { cells: c.outs[k].cells.map(([a, b, x]) => [a, b, pyNorm(x)]), div: c.outs[k].div };
    if (JSON.stringify(mine) !== JSON.stringify(py)) { bad++; if (bad <= 3) console.log('case', ci, 'step', k, JSON.stringify(op), '\n js', JSON.stringify(mine).slice(0, 300), '\n py', JSON.stringify(py).slice(0, 300)); }
  }
}
console.log('cases', cases.length, 'steps', steps, 'mismatches', bad);
