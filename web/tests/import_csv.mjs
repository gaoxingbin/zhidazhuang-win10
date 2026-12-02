import * as e from '../src/engine.mjs'; import { readDesktopFile } from '../src/importer.mjs'; import fs from 'fs';
const [csv, json, dir] = process.argv.slice(2); const p = JSON.parse(fs.readFileSync(json, 'utf8')).snaps[0];
const data = await readDesktopFile(new Uint8Array(fs.readFileSync(csv)), csv); const book = e.bookFromImport(data, dir); const s = new e.Session(book); s.rebuild(); const v = s.view();
console.log('csv', dir, 'hands', v.state.S, '/', p.S, 'L', e.money(v.state.L), '/', p.L, 'V', e.money(v.state.V), '/', p.V, 'F', v.state.F, '/', p.F, 'K', v.state.K, '/', p.K, 'R', v.state.R, '/', p.R);
