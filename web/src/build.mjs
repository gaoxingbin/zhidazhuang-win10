// 网页版（GitHub Pages）：生成 只打庄 / 只打闲 / 庄闲通用 三个模式页面 + 入口页 + 离线缓存 + 图标。
// 用法：node web/src/build.mjs   → 输出到 web/dist/
import fs from 'fs';
const here = (p) => new URL(p, import.meta.url);
export const VERSION = '715';
const engine = fs.readFileSync(here('./engine.mjs'), 'utf8').replace(/^export /gm, '');
const tpl = fs.readFileSync(here('./template.html'), 'utf8');
const b64 = (f) => fs.readFileSync(here(f)).toString('base64');
const art = { DRAGON: b64('./jinchan_png.png'), TIGER: b64('./pixiu_png.png'), PLAQUE: b64('./approved_plaque_image.png') };
const out = new URL('../dist/', import.meta.url);
fs.mkdirSync(out, { recursive: true });
const MODES = [
  ['B', '庄', '闲', 'zhuang.html', '只打庄81858'],
  ['P', '闲', '庄', 'xian.html', '只打闲81858'],
  ['U', '庄', '闲', 'tong.html', '庄闲通用81858'],
  ['S', '庄', '闲', 'score.html', '评分打庄81858'],   // 421：评分打庄——跟只打庄一样，下一注全由评分决定；单独一本账
];
const pages = [];
for (const [mode, side, other, file, name] of MODES) {
  const dir = mode === 'P' ? 'P' : 'B';
  let html = tpl.replaceAll('%%TITLE%%', `${name}网页版-${VERSION}`).replaceAll('%%NAME%%', name).replaceAll('%%VERSION%%', 'v' + VERSION)
    .replaceAll('%%MODE%%', mode).replaceAll('%%SIDE%%', side).replaceAll('%%OTHER%%', other)
    .replaceAll('%%OWNCOLOR%%', dir === 'P' ? '#1558bb' : '#bd1935').replaceAll('%%OTHERCOLOR%%', dir === 'P' ? '#bd1935' : '#1558bb');
  for (const [k, v] of Object.entries(art)) html = html.replaceAll(`%%${k}%%`, v);
  html = html.replace('%%ENGINE%%', () => engine);
  if (/%%[A-Z]+%%/.test(html)) throw Error('未替换的占位符：' + html.match(/%%[A-Z]+%%/)[0]);
  fs.writeFileSync(new URL(file, out), html); pages.push(file);
  console.log(file, html.length);
}
// 入口：打开上次用的模式（第一次打开是只打庄）
fs.writeFileSync(new URL('index.html', out), `<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>只打庄81858网页版-${VERSION}</title><link rel="manifest" href="manifest.webmanifest"><meta name="theme-color" content="#24507b"><link rel="apple-touch-icon" href="logo700-192.png"><link rel="icon" href="logo703-192.png">
<script>var m={B:'zhuang.html',P:'xian.html',U:'tong.html',S:'score.html'},k='zhuang.html';try{k=m[localStorage.getItem('zdz81858-web-mode')]||k}catch(e){}location.replace(k+location.hash);</script></head>
<body><p><a href="zhuang.html">只打庄</a> · <a href="xian.html">只打闲</a> · <a href="tong.html">庄闲通用</a> · <a href="score.html">评分打庄</a></p></body></html>`);
// 594：电脑版“两本并排”——同一个窗口左右两个框：左我的账本、右共享账本，各自是完整的页面，各算各的；哪个框在用（键盘记在那边）外面一圈黄框
fs.writeFileSync(new URL('pair.html', out), `<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>两本并排-81858网页版-${VERSION}</title><link rel="icon" href="logo703.ico"><style>html,body{margin:0;height:100%;background:#8f96a0;overflow:hidden}
#w{display:flex;height:100vh;padding:0 3px;box-sizing:border-box}
iframe{min-width:0;height:100%;border:0;background:#fff;box-sizing:border-box;border-top:4px solid transparent}iframe.on{border-top-color:#f5b301}
#bar{flex:0 0 10px;position:relative;cursor:col-resize;background:#8f96a0}#bar:hover,#bar.drag{background:#6b7280}
#bar::after{content:'';position:absolute;left:4px;top:50%;width:2px;height:40px;margin-top:-20px;background:#e5e7eb;border-radius:1px}
#sw{position:absolute;left:-9px;top:6px;width:28px;height:24px;padding:0;border:1px solid #6b7280;border-radius:4px;background:#f3f4f6;color:#374151;font-size:14px;line-height:22px;cursor:pointer;z-index:2}
#cv{position:fixed;inset:0;cursor:col-resize;display:none;z-index:5}</style></head>
<body><div id="w"><iframe id="a" title="我的账本"></iframe><div id="bar" title="拖动调两边宽窄；双击两边一样宽"><button id="sw" type="button" title="左右换位置">⇄</button></div><iframe id="b" title="共享账本"></iframe></div><div id="cv"></div>
<script>var ok=['zhuang.html','xian.html','tong.html','score.html'],p=new URLSearchParams(location.search).get('m');if(ok.indexOf(p)<0){try{p={B:'zhuang.html',P:'xian.html',U:'tong.html',S:'score.html'}[localStorage.getItem('zdz81858-web-mode')]}catch(e){}if(ok.indexOf(p)<0)p='zhuang.html'}
var A=document.getElementById('a'),B=document.getElementById('b'),W=document.getElementById('w'),BAR=document.getElementById('bar'),CV=document.getElementById('cv'),K='zdz81858-pair594',S={swap:false,r:0.5};
try{var o=JSON.parse(localStorage.getItem(K)||'{}');if(typeof o.swap==='boolean')S.swap=o.swap;if(o.r>=0.15&&o.r<=0.85)S.r=o.r}catch(e){}
function keep(){try{localStorage.setItem(K,JSON.stringify(S))}catch(e){}}
function lay(){A.style.order=S.swap?3:1;B.style.order=S.swap?1:3;BAR.style.order=2;var L=S.swap?B:A,R=S.swap?A:B;L.style.flex='0 0 calc('+(S.r*100)+'% - 8px)';R.style.flex='1 1 0'}
A.src=p+'?book=mine';B.src=p+'?book=shared';lay();
document.getElementById('sw').onclick=function(e){e.stopPropagation();S.swap=!S.swap;S.r=1-S.r;lay();keep()};
BAR.ondblclick=function(){S.r=0.5;lay();keep()};
BAR.addEventListener('pointerdown',function(e){if(e.target.id==='sw')return;e.preventDefault();BAR.classList.add('drag');CV.style.display='block'});
CV.addEventListener('pointermove',function(e){var r=W.getBoundingClientRect(),x=(e.clientX-r.left)/r.width;S.r=Math.min(0.85,Math.max(0.15,x));lay()});
function up(){if(CV.style.display!=='block')return;CV.style.display='none';BAR.classList.remove('drag');keep()}CV.addEventListener('pointerup',up);CV.addEventListener('pointerleave',up);
function big(){try{if(outerWidth<screen.availWidth*0.8){resizeTo(screen.availWidth,screen.availHeight);moveTo(screen.availLeft||0,screen.availTop||0)}}catch(e){}}big();setTimeout(big,400);addEventListener('load',function(){setTimeout(big,50)});addEventListener('pointerdown',big,{once:true,capture:true});
setInterval(function(){var e=document.activeElement;[A,B].forEach(function(f){f.classList.toggle('on',!!e&&e===f)})},250);</script></body></html>`);
fs.writeFileSync(new URL('manifest.webmanifest', out), JSON.stringify({
  name: '只打庄81858网页版', short_name: '81858', start_url: './index.html', scope: './', display: 'standalone', background_color: '#f4f5f7', theme_color: '#24507b', lang: 'zh-CN',
  icons: [{ src: 'logo703-192.png', sizes: '192x192', type: 'image/png' }, { src: 'logo703-512.png', sizes: '512x512', type: 'image/png' }],
}, null, 2));
// 离线缓存：版本号变了就换新缓存；先用缓存、后台更新（打开过一次后断网也能用）
// 共享账本：Firebase 程序打包成同站文件（离线也能用）
const { build } = await import(new URL('../node_modules/esbuild/lib/main.js', import.meta.url));
await build({ entryPoints: [new URL('./sync.mjs', import.meta.url).pathname], bundle: true, format: 'esm', minify: true, outfile: new URL('sync.js', out).pathname, logLevel: 'error' });
fs.copyFileSync(new URL('./firebase-config.json', import.meta.url), new URL('firebase-config.json', out));
// 导入电脑版：读取 zip 和 SQLite 的程序（只有点导入时才加载）
await build({ entryPoints: [new URL('./importer.mjs', import.meta.url).pathname], bundle: true, format: 'esm', minify: true, outfile: new URL('importer.js', out).pathname, logLevel: 'error', external: ['fs', 'path', 'crypto'] });
fs.copyFileSync(new URL('../node_modules/sql.js/dist/sql-wasm.wasm', import.meta.url), new URL('sql-wasm.wasm', out));
const files = ['./', 'index.html', ...pages, 'pair.html', 'manifest.webmanifest', 'logo703-192.png', 'logo703-512.png', 'logo700-192.png', 'logo700-512.png', 'icon-192.png', 'icon-512.png', 'sync.js', 'firebase-config.json', 'importer.js', 'sql-wasm.wasm'];
fs.writeFileSync(new URL('version.json', out), JSON.stringify({ v: VERSION }));   // 384：页面用它判断有没有新版本（不缓存）
// 384：离线缓存改成——页面（html）先上网拿最新的，断网才用缓存；安装新版时绕过浏览器缓存下载（以前可能把旧页面又存成新版本，导致刷新还是旧版）
fs.writeFileSync(new URL('sw.js', out), `const CACHE='zdz81858-web-${VERSION}';const FILES=${JSON.stringify(files)};
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>Promise.all(FILES.map(f=>fetch(f,{cache:'reload'}).then(r=>{if(r.ok)return c.put(f,r)}).catch(()=>{})))))});
self.addEventListener('message',e=>{if(e.data==='skipWaiting')self.skipWaiting()});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const u=new URL(e.request.url);if(e.request.method!=='GET'||u.origin!==location.origin)return;if(u.pathname.endsWith('version.json'))return;
const page=e.request.mode==='navigate'||u.pathname.endsWith('.html')||u.pathname.endsWith('/');
if(page){e.respondWith(fetch(e.request,{cache:'no-store'}).then(r=>{if(r.ok){const k=r.clone();caches.open(CACHE).then(c=>c.put(e.request,k))}return r}).catch(()=>caches.open(CACHE).then(c=>c.match(e.request,{ignoreSearch:true})).then(h=>h||caches.match('index.html'))));return}
e.respondWith(caches.open(CACHE).then(c=>c.match(e.request,{ignoreSearch:true}).then(hit=>{const net=fetch(e.request).then(r=>{if(r.ok)c.put(e.request,r.clone());return r}).catch(()=>hit);return hit||net})))});
`);
for (const f of ['icon-192.png', 'icon-512.png', 'zhidazhuang.ico']) fs.copyFileSync(new URL('./' + f, import.meta.url), new URL(f, out));
for (const f of ['logo703-192.png', 'logo703-512.png', 'logo703.ico']) fs.copyFileSync(new URL('./' + f, import.meta.url), new URL(f, out));   // 704（他要的）：电脑上的图标做成手机那样的圆角（四个角透明），手机桌面照旧用方的（苹果自己会切圆角）
for (const [f, t] of [['icon-192.png', 'logo700-192.png'], ['icon-512.png', 'logo700-512.png'], ['zhidazhuang.ico', 'logo700.ico']]) fs.copyFileSync(new URL('./' + f, import.meta.url), new URL(t, out));   // 702：新图标换个文件名，浏览器和桌面不会一直拿着旧图标的缓存
console.log('dist ready:', files.join(' '));
