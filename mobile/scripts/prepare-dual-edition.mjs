/** Prepare independent banker-30 / player-B5 PWA identities without changing local storage.
 * Build staging directory only. Does not change existing mobile cloud records.
 */
import fs from 'node:fs';
import path from 'node:path';
const [dir,side] = process.argv.slice(2);
if(!dir||!['B','P'].includes(side))throw Error('Usage: node prepare-dual-edition.mjs <site-staging> <B|P>');
const brand=side==='B'?'只打庄81858':'只打闲81858';
const version=side==='B'?'30':'B5';
const manifestPath=path.join(dir,'public','manifest.webmanifest');
const manifest=JSON.parse(fs.readFileSync(manifestPath,'utf8'));
Object.assign(manifest,{name:brand+' 手机版-'+version,short_name:brand,
 // Stable PWA install identities preserve existing homescreen icons on upgrade.
 id:side==='B'?'/':'/81858-P25',start_url:'/',scope:'/',lang:'zh-CN',
 display:'standalone'});
fs.writeFileSync(manifestPath,JSON.stringify(manifest,null,2)+'\n');
const buildVersion='2026.11.05.30';
fs.writeFileSync(path.join(dir,'public','app-version.json'),JSON.stringify({version:buildVersion,side,edition:version},null,2)+'\n');
const update=path.join(dir,'lib','app-update.mjs');
if(fs.existsSync(update)){
 let s=fs.readFileSync(update,'utf8');
 s=s.replace(/export const APP_VERSION='[^']*';/, "export const APP_VERSION='"+buildVersion+"';");
 fs.writeFileSync(update,s);
}
// Service worker must NEVER cache private user data, sync or backup responses.
const workerPath=path.join(dir,'public','sw.js');
fs.writeFileSync(workerPath,`const CACHE='81858-${side}-${version}-public';self.addEventListener('install',e=>{self.skipWaiting();});self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));self.addEventListener('fetch',e=>{const u=new URL(e.request.url);if(e.request.method!=='GET'||u.origin!==self.location.origin||u.pathname.startsWith('/api/')||u.pathname.includes('signin'))return;if(u.pathname.startsWith('/_next/static/')||u.pathname.startsWith('/assets/'))e.respondWith(caches.open(CACHE).then(async cache=>{const hit=await cache.match(e.request);if(hit)return hit;const response=await fetch(e.request);if(response.ok)await cache.put(e.request,response.clone());return response;}));});`);
console.log('Prepared independent PWA',brand,version,side,manifest.id);
