// 生成两个网页：只打庄手机版、只打闲手机版（同一套程序，只差方向）。
import fs from 'fs';
const here = (p) => new URL(p, import.meta.url);
const engine = fs.readFileSync(here('./engine.mjs'), 'utf8').replace(/^export /gm, '');
const tpl = fs.readFileSync(here('./template.html'), 'utf8');
const b64 = (f) => fs.readFileSync(here(f)).toString('base64');
const art = { DRAGON: b64('./dragon_png.png'), TIGER: b64('./tiger_png.png'), PLAQUE: b64('./approved_plaque_image.png') };
const VERSION = '221';
fs.mkdirSync(here('./dist/'), { recursive: true });
for (const [dir, side, other, file] of [['B', '庄', '闲', 'zhuang.html'], ['P', '闲', '庄', 'xian.html']]) {
  let html = tpl.replaceAll('%%TITLE%%', `只打${side}81858手机版-${VERSION}`).replaceAll('%%SIDE%%', side).replaceAll('%%OTHER%%', other)
    .replaceAll('%%DIRECTION%%', dir).replaceAll('%%OWNCOLOR%%', dir === 'P' ? '#1558bb' : '#bd1935').replaceAll('%%OTHERCOLOR%%', dir === 'P' ? '#bd1935' : '#1558bb');
  for (const [k, v] of Object.entries(art)) html = html.replaceAll(`%%${k}%%`, v);
  html = html.replace('%%ENGINE%%', () => engine);
  fs.writeFileSync(here('./dist/' + file), html);
  console.log(file, html.length);
}
