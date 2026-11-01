import test from 'node:test';
import assert from 'node:assert/strict';
import {freshRecovery,feedRecovery,recoveryRows,hoursFor} from '../lib/downwind-recovery.mjs';
const apply=(text,d='B')=>{const s=freshRecovery(d);for(const ch of text)feedRecovery(s,ch);return s;};
test('leading favorable prefix ignored, single unfavorable rounds',()=>{
 const s=apply('BBBBPB');assert.equal(s.rounds.length,1);
 assert.deepEqual([s.rounds[0].peak,s.rounds[0].toPeak,s.rounds[0].peakToHalf,s.rounds[0].totalHalf,s.rounds[0].totalZero],[1,1,1,2,2]);
 assert.equal(s.count,6);
});
test('50% and 100% same round and real oscillation hands',()=>{
 const s=apply('PPPPPBBBPPBBBB');
 assert.equal(s.rounds.length,1);
 const r=s.rounds[0];
 assert.deepEqual([r.peak,r.toPeak,r.peakToHalf,r.totalHalf,r.peakToZero,r.totalZero],[5,5,3,8,9,14]);
});
test('strictly new peak cancels older 50% milestone; equality does not',()=>{
 const s=apply('PPPBBPPPBBBB');const r=s.rounds[0];
 assert.deepEqual([r.peak,r.toPeak,r.peakToHalf,r.totalHalf,r.totalZero],[4,8,2,10,12]);
});
test('incomplete rounds never fabricate 100% completion',()=>{
 const s=apply('PPPB');const r=recoveryRows(s)[0];
 assert.equal(r.status,'进行中');assert.equal(r.peakToZero,null);assert.equal(r.totalZero,null);
});
test('B/P mirror produces exactly equivalent downwind data',()=>{
 const x=apply('PPPBBPPPBBBB','B'),y=apply('BBBPPBBBPPPP','P');
 assert.deepEqual(x.rounds,y.rounds);
});
test('latest, ascending and descending sorting',()=>{
 const s=apply('PBP PBB'.replaceAll(' ',''));
 assert.equal(s.rounds.length,2);
 assert.deepEqual(recoveryRows(s,'latest').map(r=>r.peak),[2,1]);
 assert.deepEqual(recoveryRows(s,'small').map(r=>r.peak),[1,2]);
 assert.deepEqual(recoveryRows(s,'large').map(r=>r.peak),[2,1]);
});
test('time conversion never changes actual hands',()=>{
 assert.equal(hoursFor(500,'100'),5);assert.equal(hoursFor(500,'110'),500/110);
 assert.equal(hoursFor(500,0),null);assert.equal(hoursFor(null,100),null);
});
test('ties do not increment valid hands',()=>{
 const s=freshRecovery('B');for(const c of 'PTB')feedRecovery(s,c);
 assert.equal(s.count,2);assert.equal(s.rounds[0].totalZero,2);
});
