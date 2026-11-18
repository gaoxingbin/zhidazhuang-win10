import assert from 'node:assert/strict';
import {test} from 'node:test';
import {readFile} from 'node:fs/promises';
import {recordButtonsDisabled,ensureRecordAccess} from '../lib/record-recovery.mjs';

test('B/P buttons are not stuck grey solely because the cloud poll failed',()=>{
  assert.equal(recordButtonsDisabled(false),false);
  assert.equal(recordButtonsDisabled(true),true);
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
  assert.match(page,/className="record-b" disabled=\{recordButtonsDisabled\(busy\)\}/);
  assert.match(page,/className="record-p" disabled=\{recordButtonsDisabled\(busy\)\}/);
  assert.match(page,/const access=await ensureRecordAccess/);
  assert.match(page,/if\(busyRef\.current\|\|!book\)return/);
  assert.match(page,/mutationStarted=true;\s*const b=await client\(\)\.mutate\(store\.action\(type,v\)\)/);
  assert.match(page,/setInterval\(check,15000\)/);
  assert.match(page,/const sharedSyncFlight=useRef/);
  assert.match(page,/if\(sharedSyncFlight\.current\)return sharedSyncFlight\.current/);
  assert.match(page,/sharedSyncFlight\.current\?await sharedSyncFlight\.current:null/);
  assert.match(page,/if\(pending\?\.changed/);
  assert.match(page,/sync:async\(id:string\)=>\{setSync/);
  assert.match(page,/保存状态未确认，请先检查最新口数，不要重复点庄\/闲/);
});
