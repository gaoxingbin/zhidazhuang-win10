import 'fake-indexeddb/auto';
import assert from 'node:assert/strict';
import fs from 'node:fs';
const memory=new Map();globalThis.localStorage={getItem:k=>memory.get(k)||null,setItem:(k,v)=>memory.set(k,v)};
const s=await import('../lib/store.mjs'),v2=await import('../lib/stream-backup.mjs');
let b=await s.createBook('中文账本，完整恢复','3500');const count=30000,started=performance.now();
for(let start=0;start<count;start+=250){const list=Array.from({length:Math.min(250,count-start)},(_,j)=>({...s.action('record',{result:(start+j)%7<3?'B':'P',bet:(start+j)%113?'15.01':'0.1',manual:(start+j)%419===0}),day:start<15000?'2026-10-22':'2026-10-23'}));b=await s.appendMany(b.id,list);}
b=await s.appendMany(b.id,[s.action('virtual','123.45'),s.action('cash','200'),s.action('period',{id:'period-2',name:'第二期'})]);
const original=structuredClone(b.head),snapshotSeq=b.seq;let continued=false,pending;
const file=await v2.exportStreamBackup(b.id,()=>{if(!continued){continued=true;pending=s.append(b.id,s.action('record',{result:'P',bet:'30'}));}});await pending;
// Reading from the original Blob stream is required; reject accidental whole-file conversion.
const streamed={stream:()=>file.stream(),text:()=>{throw Error('whole-file read forbidden');},arrayBuffer:()=>{throw Error('whole-file read forbidden');}};
const info=await v2.readStreamBackup(streamed);assert.equal(info.seq,snapshotSeq);
const copy=await v2.importStreamBackup(streamed,'分段副本');assert.deepEqual(copy.head,original);assert.equal((await s.rowPage(copy.id))[0].number,count);assert.equal((await s.getBook(b.id)).head.state.S,count+1);
const text=await file.text(),lines=text.trimEnd().split('\n');
const active=(await s.getBook(b.id));
for(const broken of [new Blob([lines.slice(0,-1).join('\n')+'\n']),new Blob([lines.filter((_,i)=>i!==2).join('\n')+'\n'])]){await assert.rejects(v2.importStreamBackup(broken,'不完整覆盖',b.id));assert.equal((await s.getBook(b.id)).status,'active');assert.deepEqual((await s.getBook(b.id)).head,active.head);}
const modified=lines.slice(),block=JSON.parse(modified[1]);block.entries[1].value.bet='500';modified[1]=JSON.stringify(block);await assert.rejects(v2.readStreamBackup(new Blob([modified.join('\n')])),/校验失败/);
const forged=lines.slice(),tail=JSON.parse(forged.at(-1));tail.headDigest='0'.repeat(64);tail.seal=await s.hash(`${tail.chain}:${tail.headDigest}:${tail.seq}`);forged[forged.length-1]=JSON.stringify(tail);await assert.rejects(v2.importStreamBackup(new Blob([forged.join('\n')]),'状态不一致',b.id),/状态不一致/);
// Source database chunks must also fit the line bound, rather than grouping 500 binary pieces into one huge line.
let big=await s.createBook('来源数据库分块');const pieces=Array.from({length:40},()=>s.action('source-piece','A'.repeat(44000)));big=await s.appendMany(big.id,pieces);const bigFile=await v2.exportStreamBackup(big.id);assert.equal((await v2.readStreamBackup(bigFile)).seq,41);for(const line of(await bigFile.text()).split('\n').filter(Boolean))assert.ok(line.length<2*1024*1024);
const legacy=await s.parseBackup(await s.exportBackup(copy.id));assert.equal(legacy.entries.length,snapshotSeq);
const awaitDB=await s.db();const rawBooks=await new Promise((resolve,reject)=>{const request=(awaitDB).transaction('books').objectStore('books').getAll();request.onsuccess=()=>resolve(request.result);request.onerror=()=>reject(request.error);});assert.ok(rawBooks.every(b=>b.status!=='importing'));await assert.rejects(s.discardImport(b.id),/只能清理/);
console.log(`PASS: ${count.toLocaleString()}-hand streamed Blob backup/restore, fixed snapshot during live writes, no whole-file read, missing-tail/middle/corruption/final-state rejection, original preservation, bounded binary chunks, legacy JSON compatibility; ${((performance.now()-started)/1000).toFixed(1)}s desktop simulator, ${(file.size/1048576).toFixed(1)}MiB backup`);
const {planAdvice}=await import('../lib/twenty-plan.mjs');
let planned=await s.createBook('二十口方案备份');planned=await s.append(planned.id,s.action('twenty-plan',{enabled:true,goal:'1500'}));
for(let i=0;i<20;i++)planned=await s.append(planned.id,s.action('record',{result:'P',bet:planAdvice(planned.head).stake}));
planned=await s.append(planned.id,s.action('virtual','12.34'));
const plannedFile=await v2.exportStreamBackup(planned.id),plannedCopy=await v2.importStreamBackup(plannedFile,'二十口恢复副本');
assert.deepEqual(plannedCopy.head,planned.head);assert.equal((await s.rowPage(plannedCopy.id)).length,20);
console.log('PASS: complete twenty-plan journal and manual additions preserved by streamed backup/restore');
(await s.db()).close();
