// Protect real iPhone IndexedDB data: test read-only recovery on malformed legacy rows.
import assert from 'node:assert/strict';
import 'fake-indexeddb/auto';
import {DIRECTION,NAMESPACE} from '../lib/edition.mjs';
import * as store from '../lib/store.mjs';

assert.ok(['B','P'].includes(DIRECTION));
assert.equal(NAMESPACE,'modification18-'+DIRECTION,'Storage namespace must remain unchanged across updates');

const values=new Map();
globalThis.localStorage={
 getItem:key=>values.has(key)?values.get(key):null,
 setItem:(key,value)=>values.set(key,String(value)),
 removeItem:key=>values.delete(key),
};

const sample={id:'kept',status:'active',updated:'2026-11-05T00:00:00.000Z'};
assert.deepEqual(store.usableBooks([undefined,null,0,false,{},sample]).map(x=>x.id),['kept']);
assert.throws(()=>store.usableBooks(undefined),/原数据未修改/);

// A clean first install creates one book once.
const created=await store.ensureActiveBook();
assert.equal(created.status,'active');
assert.equal(created.head.state.S,0);
const d=await store.db();

async function writeBooks(fn){
 const tx=d.transaction('books','readwrite');
 const done=new Promise((resolve,reject)=>{tx.oncomplete=resolve;tx.onerror=()=>reject(tx.error);tx.onabort=()=>reject(tx.error||new Error('aborted'));});
 fn(tx.objectStore('books'));
 await done;
}
async function rawBooks(){
 const request=d.transaction('books','readonly').objectStore('books').getAll();
 return new Promise((resolve,reject)=>{request.onsuccess=()=>resolve(request.result);request.onerror=()=>reject(request.error);});
}

// Simulate a damaged legacy row: keep it in IndexedDB, load the intact active book.
await writeBooks(os=>os.put({id:'legacy-without-status',updated:'2026-11-05T01:00:00.000Z'}));
assert.equal((await store.ensureActiveBook()).id,created.id);
const visible=await store.books();
assert.deepEqual(visible.map(x=>x.id),[created.id]);
assert.equal((await rawBooks()).length,2,'Malformed original must not be deleted');

// When only damaged/archived records exist, never auto-create an empty replacement.
await writeBooks(os=>os.delete(created.id));
await assert.rejects(store.ensureActiveBook(),/已停止自动新建/);
assert.deepEqual((await rawBooks()).map(x=>x.id),['legacy-without-status']);

// A broken active head must also stop safely without mutating storage.
await writeBooks(os=>os.put({id:'broken-active',status:'active',updated:'2026-11-05T02:00:00.000Z'}));
await assert.rejects(store.ensureActiveBook(),/活动账本内容不完整/);
assert.equal((await rawBooks()).length,2);

console.log('PASS storage-startup-safety',DIRECTION,'existing books retained, no silent reset');
