import assert from 'node:assert/strict';
import {test} from 'node:test';
import {readFile} from 'node:fs/promises';
import {validateRecordAmount,ensureRecordAccess} from '../lib/record-recovery.mjs';

test('invalid amounts never enter the save path; corrected amounts and zero are accepted',()=>{
  const parse=(v)=>{if(!/^-?\d+(\.\d{1,2})?$/.test(String(v).trim()))throw Error('金额须为有效数字');return BigInt(Math.round(Number(v)*100));};
  for(const v of ['', ' ', 'abc', '1.2.3', '-1', '10.123', null])assert.match(validateRecordAmount(v,parse),/^注额错误：/);
  for(const v of ['0','0.1','80','160',' 150.25 '])assert.equal(validateRecordAmount(v,parse),'');
  for(let i=0;i<1000;i++){assert.match(validateRecordAmount('1..2',parse),/^注额错误：/);assert.equal(validateRecordAmount('150',parse),'');}
});

test('already confirmed shared state does not need another reconnect',async()=>{
  let calls=0;
  const result=await ensureRecordAccess({
    ready:true,expectedBookId:'current-book',
    sync:async()=>{calls++;throw Error('not expected');}
  });
  assert.equal(result.allowed,true);
  assert.equal(calls,0);
});

test('failed cloud state self-recovers before a write',async()=>{
  let calls=0;
  const result=await ensureRecordAccess({
    ready:false,expectedBookId:'current-book',
    sync:async(id)=>{calls++;assert.equal(id,'current-book');return {changed:false,book:{id}};}
  });
  assert.equal(result.allowed,true);
  assert.equal(result.recovered,true);
  assert.equal(calls,1);
});

test('a changed remote book blocks accidental stale-hand writes',async()=>{
  const changed=await ensureRecordAccess({
    ready:false,expectedBookId:'current-book',
    sync:async()=>({changed:true,book:{id:'current-book'}})
  });
  assert.equal(changed.allowed,false);
  const switched=await ensureRecordAccess({
    ready:false,expectedBookId:'current-book',
    sync:async()=>({changed:false,book:{id:'remote-other'}})
  });
  assert.equal(switched.allowed,false);
});

test('no cloud confirmation never authorizes a mutation',async()=>{
  await assert.rejects(()=>ensureRecordAccess({
    ready:false,expectedBookId:'book',
    sync:async()=>{throw Error('offline');}
  }),/offline/);
  await assert.rejects(()=>ensureRecordAccess({
    ready:false,expectedBookId:'book',sync:async()=>({changed:false})
  }),/云端同步尚未确认/);
  await assert.rejects(()=>ensureRecordAccess({
    ready:false,expectedBookId:'',sync:async()=>({changed:false,book:{id:''}})
  }),/账本未准备好/);
});

test('mobile B/P UI preserves the safe mutation path and rapid-tap lock',async()=>{
  const page=await readFile(new URL('../app/page.tsx',import.meta.url),'utf8');
  assert.match(page,/className="record-b" aria-busy=\{busy\}/);
  assert.match(page,/className="record-p" aria-busy=\{busy\}/);
  assert.doesNotMatch(page,/className="record-[bp]"[^>]*\bdisabled=/);
  assert.ok(page.indexOf('const amountError=validateRecordAmount') < page.indexOf('busyRef.current=true;setBusy(true)'));
  assert.match(page,/if\(amountError\)\{setError\(amountError\);return;\}/);
  assert.match(page,/if\(busyRef.current\)\{announce/);
  assert.match(page,/finally\{busyRef.current=false;setBusy\(false\);\}/);
  assert.match(page,/const access=await ensureRecordAccess/);
  assert.match(page,/if\(busyRef\.current\|\|!book\)return/);
  assert.match(page,/mutationStarted=true;\s*const b=await client\(\)\.mutate\(store\.action\(type,v\)\)/);
  assert.match(page,/setInterval\(check,15000\)/);
  assert.match(page,/const sharedSyncFlight=useRef/);
  assert.match(page,/if\(sharedSyncFlight\.current\)return sharedSyncFlight\.current/);
  assert.match(page,/sharedSyncFlight\.current\?await boundedRead\(sharedSyncFlight\.current\):null/);
  assert.match(page,/if\(pending\?\.changed/);
  assert.match(page,/sync:async\(id:string\)=>\{setSync/);
  assert.match(page,/保存状态未确认，请先检查最新口数，不要重复点庄\/闲/);
});

test('refresh stays available during a stalled save, without clearing storage or replaying a write',async()=>{
  const page=await readFile(new URL('../app/page.tsx',import.meta.url),'utf8');
  const css=await readFile(new URL('../app/globals.css',import.meta.url),'utf8');
  const reload=page.slice(page.indexOf('async function reloadApp()'),page.indexOf('function announce('));
  assert.match(reload,/window\.confirm/);
  assert.doesNotMatch(reload,/if\(busy\)return|setBusy\(true\)|localStorage\.clear|indexedDB\.deleteDatabase/);
  assert.match(reload,/Promise\.race/);
  assert.match(reload,/_81858_refresh/);
  assert.match(reload,/window\.location\.reload\(\)/);
  assert.match(page,/<button type="button" onClick=\{\(\)=>void reloadApp\(\)\}>刷新页面<\/button>/);
  assert.match(page,/await boundedRead\(syncBook\(id\)\)/);
  assert.match(css,/\.record-b\[aria-busy\],\.record-p\[aria-busy\]\{opacity:1\}/);
  assert.equal((page.match(/client\(\)\.mutate\(store\.action\(type,v\)\)/g)||[]).length,1);
});
