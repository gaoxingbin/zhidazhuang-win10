import test from 'node:test';
import assert from 'node:assert/strict';
import {BET_DIRECTION,BRAND,STORAGE_DB,ACTIVE_KEY,DEVICE_KEY,ownerOf} from '../lib/edition.mjs';
import {freshHead,apply,virtualView} from '../lib/engine.mjs';
import {freshRecovery,feedRecovery} from '../lib/downwind-recovery.mjs';
const to=(head,result,bet='15')=>apply(head,{type:'record',value:{result,bet},at:'2026-11-01T00:00:00Z',day:'2026-11-01'}).head;
test('B and P editions never mix payout direction or cloud namespace',()=>{
 const isP=BET_DIRECTION==='P';
 assert.equal(BRAND,isP?'只打闲81858':'只打庄81858');
 assert.equal(STORAGE_DB,isP?'zhidazhuang-81858-mobile-P25':'zhidazhuang-81858-mobile');
 assert.equal(ACTIVE_KEY,isP?'81858-P25-active':'81858-active');
 assert.equal(DEVICE_KEY,isP?'81858-P25-device':'81858-device');
 assert.equal(ownerOf('user-test-123'),isP?'user-test-123:81858-P25':'user-test-123');
 const first=to(freshHead('2000.00'),'P'),second=to(first,'B');
 assert.equal(first.state.S,1);
 assert.equal(first.state.E,'P');
 assert.equal(second.state.E,'B');
 assert.equal(virtualView(first).funds,isP?'2015.00':'1985.00');
 assert.equal(virtualView(second).funds,isP?'2000.00':'1999.25');
 assert.equal(second.state.J,1); // Original raw B/P win count never swapped.
 const downwind=freshRecovery(BET_DIRECTION);
 feedRecovery(downwind,isP?'B':'P');
 feedRecovery(downwind,isP?'P':'B');
 assert.equal(downwind.rounds.length,1);
 assert.equal(downwind.rounds[0].peak,1);
});
