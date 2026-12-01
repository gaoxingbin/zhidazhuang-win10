// 生成两个网页：只打庄手机版、只打闲手机版（同一套程序，只差方向）。
import fs from 'fs';
const engine = fs.readFileSync(new URL('./engine.mjs', import.meta.url), 'utf8').replace(/^export /gm, '');
const tpl = fs.readFileSync(new URL('./template.html', import.meta.url), 'utf8');
const VERSION = '215';
fs.mkdirSync(new URL('./dist/', import.meta.url), { recursive: true });
for (const [dir, side, file] of [['B', '庄', 'zhuang.html'], ['P', '闲', 'xian.html']]) {
  const html = tpl.replaceAll('%%TITLE%%', `只打${side}81858手机版-${VERSION}`).replaceAll('%%SIDE%%', side)
    .replaceAll('%%DIRECTION%%', dir).replace('%%BUTTONS%%', dir === 'P'
      ? '<button class="side P" id="btnP">闲<small>记一口闲</small></button>\n      <button class="side B" id="btnB">庄<small>记一口庄</small></button>'
      : '<button class="side B" id="btnB">庄<small>记一口庄</small></button>\n      <button class="side P" id="btnP">闲<small>记一口闲</small></button>').replace('%%ENGINE%%', () => engine);
  fs.writeFileSync(new URL('./dist/' + file, import.meta.url), html);
  console.log(file, html.length);
}
