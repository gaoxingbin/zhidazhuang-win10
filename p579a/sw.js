const CACHE='zdz81858-web-579';const FILES=["./","index.html","zhuang.html","xian.html","tong.html","score.html","manifest.webmanifest","icon-192.png","icon-512.png","sync.js","firebase-config.json","importer.js","sql-wasm.wasm"];
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>Promise.all(FILES.map(f=>fetch(f,{cache:'reload'}).then(r=>{if(r.ok)return c.put(f,r)}).catch(()=>{})))))});
self.addEventListener('message',e=>{if(e.data==='skipWaiting')self.skipWaiting()});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const u=new URL(e.request.url);if(e.request.method!=='GET'||u.origin!==location.origin)return;if(u.pathname.endsWith('version.json'))return;
const page=e.request.mode==='navigate'||u.pathname.endsWith('.html')||u.pathname.endsWith('/');
if(page){e.respondWith(fetch(e.request,{cache:'no-store'}).then(r=>{if(r.ok){const k=r.clone();caches.open(CACHE).then(c=>c.put(e.request,k))}return r}).catch(()=>caches.open(CACHE).then(c=>c.match(e.request,{ignoreSearch:true})).then(h=>h||caches.match('index.html'))));return}
e.respondWith(caches.open(CACHE).then(c=>c.match(e.request,{ignoreSearch:true}).then(hit=>{const net=fetch(e.request).then(r=>{if(r.ok)c.put(e.request,r.clone());return r}).catch(()=>hit);return hit||net})))});
