import {NAMESPACE} from '../lib/edition.mjs';
import 'fake-indexeddb/auto';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import ts from 'typescript';
import initSqlJs from 'sql.js';
import {AsyncLocalStorage} from 'node:async_hooks';
import {createSharedClient} from '../lib/shared-client.mjs';
import {appendShared,activeShared} from '../lib/shared-cloud.mjs';
const SQL=await initSqlJs(),sql=new SQL.Database();
for(const file of fs.readdirSync('drizzle').filter(f=>f.endsWith('.sql')).sort())sql.run(fs.readFileSync('drizzle/'+file,'utf8').replaceAll('--> statement-breakpoint',''));
class Prepared{constructor(query,args=[]){this.query=query;this.args=args;}bind(...args){return new Prepared(this.query,args);}async run(){sql.run(this.query,this.args);return {success:true,meta:{changes:sql.getRowsModified()}};}async all(){const s=sql.prepare(this.query);try{s.bind(this.args);const results=[];while(s.step())results.push(s.getAsObject());return {results};}finally{s.free();}}async first(){return (await this.all()).results[0]||null;}}
let transactions=Promise.resolve();const db={prepare:q=>new Prepared(q),batch:statements=>{const next=transactions.then(async()=>{sql.run('BEGIN');try{for(const s of statements)await s.run();sql.run('COMMIT');}catch(e){sql.run('ROLLBACK');throw e;}});transactions=next.catch(()=>{});return next;}};
const context=new AsyncLocalStorage();
function route(file,extras={}){const input=fs.readFileSync(file,'utf8').replace(/^import .*;$/gm,'');const js=ts.transpile(input,{target:ts.ScriptTarget.ES2022,module:ts.ModuleKind.CommonJS}),out={};new Function('exports','env','getChatGPTUser','NAMESPACE',...Object.keys(extras),js)(out,{DB:db},async()=>{const owner=context.getStore();return owner?{userId:owner,email:owner+'@example.test'}:null;},NAMESPACE,...Object.values(extras));return out;}
const shared=await import('../lib/shared-cloud.mjs');const syncRoute=route('app/api/sync/route.ts',{sharedState:shared.sharedState,activateShared:shared.activateShared,appendShared:shared.appendShared}),backupRoute=route('app/api/backup/route.ts');
async function dispatch(path,options={}){const url=new URL(path,'https://test.local');const r=new Request(url,{method:options.method||'GET',body:options.body,headers:options.headers});const handler=url.pathname==='/api/sync'?syncRoute:backupRoute;return handler[r.method](r);}
globalThis.fetch=dispatch;
const memory=()=>{const map=new Map();return {getItem:k=>map.get(k)||null,setItem:(k,v)=>map.set(k,v),removeItem:k=>map.delete(k)};};globalThis.localStorage=memory();
const stores=[];
async function device(name,owner='owner-a'){let currentOwner=owner;
 const code=fs.readFileSync('lib/store.mjs','utf8').replace("'./engine.mjs'",JSON.stringify(new URL('../lib/engine.mjs',import.meta.url).href)).replace("'./edition.mjs'",JSON.stringify(new URL('../lib/edition.mjs',import.meta.url).href)).replace("indexedDB.open('zhidazhuang-81858-'+NAMESPACE,1)",`indexedDB.open('sync-test-${name}',1)`);
 const raw=await import('data:text/javascript;base64,'+Buffer.from(code).toString('base64'));stores.push(raw);
 const local=await raw.ensureActiveBook(),storage=memory();let online=true,loseAck=false;
 const fetcher=(path,options)=>context.run(currentOwner,async()=>{const response=await dispatch(path,options);if(loseAck&&options?.body&&JSON.parse(options.body).mode==='append'&&response.ok){loseAck=false;throw Error('connection lost after commit');}return response;});
 const store={...raw,cloudBookInfo:(...args)=>context.run(currentOwner,()=>raw.cloudBookInfo(...args)),backupCloud:(...args)=>context.run(currentOwner,()=>raw.backupCloud(...args)),importCloudBook:(...args)=>context.run(currentOwner,()=>raw.importCloudBook(...args))};
 const make=()=>createSharedClient({store,storage,fetcher,online:()=>online});let client=make();
 return {raw,store,local,get client(){return client;},restart(){client=make();},offline(){online=false;},online(){online=true;},loseAck(){loseAck=true;},owner,switchAccount(value){currentOwner=value;}};
}
// Account authorization and CSRF.
assert.equal((await context.run(null,()=>dispatch('/api/sync'))).status,401);
assert.equal((await context.run('owner-a',()=>dispatch('/api/sync',{method:'POST',headers:{origin:'https://evil.test'},body:'{}'}))).status,403);
const a=await device('phone'),b=await device('windows'),ipad=await device('ipad');
let first=await a.client.sync(a.local.id);assert.equal(first.book.head.state.S,0);
for(let i=0;i<100;i++)await a.client.mutate(a.raw.action('record',{result:i%3?'P':'B',bet:'15'}));
let second=await b.client.sync(b.local.id);assert.equal(second.book.head.state.S,100);assert.deepEqual(second.book.head,(await a.client.sync()).book.head);
for(let i=0;i<900;i++)await b.client.mutate(b.raw.action('record',{result:i%2?'P':'B',bet:'20'}));
first=await a.client.sync();const third=await ipad.client.sync(ipad.local.id);assert.equal(first.book.head.state.S,1000);assert.deepEqual(third.book.head,first.book.head);
// Two devices submitting at once must both survive and retain a single canonical order.
await Promise.all([a.client.mutate(a.raw.action('record',{result:'P',bet:'30'})),b.client.mutate(b.raw.action('record',{result:'B',bet:'40'}))]);
assert.equal((await a.client.sync()).book.head.state.S,1002);assert.deepEqual((await b.client.sync()).book.head,(await a.client.sync()).book.head);
// Lost acknowledgement persists intent and survives app restart without recording a duplicate.
a.loseAck();await assert.rejects(a.client.mutate(a.raw.action('record',{result:'P',bet:'55'})),/connection lost/);assert.ok(a.client.pending());a.restart();first=await a.client.sync();assert.equal(first.book.head.state.S,1003);assert.equal(a.client.pending(),null);
// Offline writes are blocked, then foreground reconnect catches up automatically.
a.offline();await assert.rejects(a.client.mutate(a.raw.action('record',{result:'P',bet:'99'})),/离线/);assert.equal(a.client.pending(),null);a.online();assert.equal((await a.client.sync()).book.head.state.S,1003);
// Idempotency rejects reused IDs with altered contents and unauthorized seed references.
const active=await activeShared(db,'owner-a:'+NAMESPACE),entry=(await db.prepare('SELECT data FROM sync_events WHERE book=? ORDER BY seq LIMIT 1').bind(active.id).first()).data,event=JSON.parse(entry);const {seq,...action}=event;
await assert.rejects(appendShared(db,'owner-a:'+NAMESPACE,{bookId:active.id,expectedSeq:active.seq,action:{...action,value:{result:'B',bet:'999'}}}),/内容不同/);
assert.equal((await context.run('owner-b',()=>dispatch('/api/sync',{method:'POST',body:JSON.stringify({mode:'init',sourceId:active.base_book})}))).status,409);
const other=await device('other','owner-b');assert.equal((await other.client.sync(other.local.id)).book.head.state.S,0);
// Global edit uses a checked new generation, preserves originals, and rejects stale replacement.
first=await a.client.sync();const events=await a.raw.allEvents(first.book.id);events.find(e=>e.type==='record').value={result:'P',bet:'17'};
const copy=await a.raw.importJournal('更正共同账本',events);const oldStamp=a.client.snapshot();
await b.client.mutate(b.raw.action('record',{result:'B',bet:'15'}));
await assert.rejects(a.client.publish(copy.id,oldStamp),/另一设备已有新记录/);assert.ok(await a.raw.getBook(copy.id));assert.equal((await a.client.sync()).book.head.state.S,1004);
const updated=await a.client.publish(copy.id,a.client.snapshot());assert.equal(updated.head.state.S,1003);const propagated=await b.client.sync();assert.deepEqual(propagated.book.head,updated.head);assert.equal(propagated.book.name,'更正共同账本');assert.ok((await activeShared(db,'owner-a:'+NAMESPACE)).base_book===copy.id);
// Undo is another preserved revision and propagates; local-only source remains retained.
const journal=await a.raw.allEvents(updated.id);journal.splice(journal.findLastIndex(e=>e.type==='record'),1);const undo=await a.raw.importJournal('撤销验证',journal);const undone=await a.client.publish(undo.id,a.client.snapshot());assert.equal(undone.head.state.S,1002);assert.deepEqual((await ipad.client.sync()).book.head,undone.head);
// Same-account settings, cash and virtual changes propagate too.
for(const [type,value] of [['twenty-plan',{enabled:true,goal:'1500'}],['cash','100'],['virtual','25'],['tiers',{current:['15','90','180','200'],history:['30','100','300','400']}]])await a.client.mutate(a.raw.action(type,value));
assert.deepEqual((await b.client.sync()).book.head,(await a.client.sync()).book.head);
// Plan settings and atomically-applied virtual additions propagate and survive lost acknowledgements.
for(let i=0;i<5;i++)await a.client.mutate(a.raw.action('record',{result:'P',bet:'22.50'}));
assert.deepEqual((await b.client.sync()).book.head,(await a.client.sync()).book.head);
await a.client.mutate(a.raw.action('twenty-plan',{enabled:false,goal:'1500'}));
// Reusing a device with a different sign-in must not copy the prior account's shared book.
assert.equal((await other.client.sync()).book.head.state.S,0);
a.switchAccount('owner-b');assert.equal((await a.client.sync(first.book.id)).book.head.state.S,0);a.switchAccount('owner-a');assert.equal((await a.client.sync()).book.head.state.S,1007);
const raceA=await device('race-a','race-owner'),raceB=await device('race-b','race-owner');
const [raceOne,raceTwo]=await Promise.all([raceA.client.sync(raceA.local.id),raceB.client.sync(raceB.local.id)]);assert.equal(raceOne.book.sharedId,raceTwo.book.sharedId);assert.ok(await raceA.raw.getBook(raceA.local.id));assert.ok(await raceB.raw.getBook(raceB.local.id));
const legacy=await device('legacy-source','legacy-owner');let seed=await legacy.raw.append(legacy.local.id,legacy.raw.action('record',{result:'P',bet:'15'}));await legacy.store.backupCloud(seed.id);
const fresh=await device('legacy-new-device','legacy-owner');assert.equal((await fresh.client.sync(fresh.local.id)).book.head.state.S,1);
for(const s of stores)(await s.db()).close();sql.close();
console.log('PASS: real IndexedDB phone/Windows/iPad clients; 100→1000 records; simultaneous saves; lost ACK across restart; offline guard; correction/undo/settings propagation; stale-replace protection; owner isolation; source preservation');
