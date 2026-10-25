import fs from 'node:fs';
import assert from 'node:assert/strict';
import {sql,exportWindows,unpackWindows,windowsEntries,inspectDatabase} from '../lib/sqlite-bridge.mjs';
import {freshHead,apply} from '../lib/engine.mjs';
await sql(fs.readFileSync('public/sql-wasm.wasm'));
const originalFetch=globalThis.fetch;globalThis.fetch=async url=>url==='/windows-empty.sqlite'?new Response(fs.readFileSync('public/windows-empty.sqlite')):originalFetch(url);
let head=freshHead('3500.00');const entries=[{id:crypto.randomUUID(),type:'import-head',value:head,at:'2026-10-23T12:00:00Z',day:'2026-10-23'}];
for(let i=0;i<2600;i++){
 const a={id:crypto.randomUUID(),type:'record',value:{result:i%7===0?'B':'P',bet:String(15+i%9),manual:i%101===0},at:'2026-10-23T12:00:00Z',day:'2026-10-23'};
 entries.push(a);head=apply(head,a).head;
 if(i===100||i===2000){const v={...a,id:crypto.randomUUID(),type:'virtual',value:'25'};entries.push(v);head=apply(head,v).head;}
}
for(const a of [{type:'cash',value:'100'},{type:'virtual-reset',value:null},{type:'virtual',value:'50'},{type:'initial',value:'4000'}]){Object.assign(a,{id:crypto.randomUUID(),at:'2026-10-23T13:00:00Z',day:'2026-10-23'});entries.push(a);head=apply(head,a).head;}
const zip=await exportWindows(entries),bytes=await unpackWindows(zip);fs.writeFileSync('/tmp/mobile-roundtrip.sqlite',bytes);
const imported=await windowsEntries(bytes);const observed=imported.at(-1).value;
for(const key of ['initial','target','anchorProfit','turnover','virtualRound','eventCount'])assert.equal(observed[key],head[key],key);
assert.deepEqual(observed.state,head.state);
const zip2=await exportWindows(imported);fs.writeFileSync('/tmp/mobile-roundtrip2.sqlite',await unpackWindows(zip2));
console.log('PASS: 2600 hands, batch boundary, cash, virtual targets/reset, initial, Windows ZIP roundtrip');
// Add to a migrated original database, then migrate back again: original rows/virtual history and periods survive.
let continued=observed;const next=[
 {type:'virtual',value:'12.34'},
 {type:'period',value:{id:'period-new',name:'第二期'}},
 {type:'record',value:{result:'P',bet:'0.10',manual:false}},
 {type:'record',value:{result:'B',bet:'16.01',manual:false}},
 {type:'target',value:'30.00'},
 {type:'tiers',value:{current:['10','20','300','400'],history:['15','25','500','600']}}
].map((a,i)=>({...a,id:crypto.randomUUID(),at:'2026-10-24T15:00:00Z',day:'2026-10-24'}));
for(const a of next)continued=apply(continued,a).head;
const zip3=await exportWindows([...imported,...next]);const bytes3=await unpackWindows(zip3);fs.writeFileSync('/tmp/mobile-roundtrip3.sqlite',bytes3);
const restored=(await windowsEntries(bytes3)).at(-1).value;
for(const key of ['initial','target','anchorProfit','turnover','virtualRound','eventCount','periodId'])assert.equal(restored[key],continued[key],key);
assert.deepEqual(restored.tiers,continued.tiers);assert.deepEqual(restored.state,continued.state);
console.log('PASS: imported Windows baseline + phone records, targets, editable tiers and independent period re-export');
const SQL=await sql(),check=new SQL.Database(bytes3);
try{assert.equal(check.exec("SELECT amount FROM virtual_entries WHERE request_id='"+entries.filter(e=>e.type==='virtual').at(-1).id+"'")[0].values[0][0],'30.00');}finally{check.close();}
// A database without date tables keeps old dates unknown, and starts the new current period separately.
const legacy=new SQL.Database(bytes);legacy.run('DROP TRIGGER IF EXISTS turnover_stamp_insert; DROP TABLE turnover_stamps; DROP TABLE turnover_periods');const legacyEntries=await windowsEntries(legacy.export());legacy.close();
const extra={id:crypto.randomUUID(),type:'record',value:{result:'P',bet:'15'},at:'2026-10-24T16:00:00Z',day:'2026-10-24'};
const legacyHead=apply(legacyEntries.at(-1).value,extra).head;assert.equal(legacyHead.periods[0].start,null);assert.equal(legacyHead.periods[1].start,'2026-10-24');
const legacyZip=await exportWindows([...legacyEntries,extra]);const legacyBytes=await unpackWindows(legacyZip);fs.writeFileSync('/tmp/mobile-legacy-continued.sqlite',legacyBytes);const legacyRestored=(await windowsEntries(legacyBytes)).at(-1).value;assert.equal(legacyRestored.turnover,legacyHead.turnover);assert.equal(legacyRestored.periodId,legacyHead.periodId);assert.equal(legacyRestored.periods[0].start,null);
console.log('PASS: original virtual entry reduction order, legacy unknown dates and first new dated hand');
const zeroStake=[{id:crypto.randomUUID(),type:'import-head',value:freshHead(),at:'2026-10-23T12:00:00Z',day:''},{id:crypto.randomUUID(),type:'raw',value:{a:'P',b:-15,c:0,_rules:'20261020'},at:'2026-10-23T12:00:00Z',day:'2026-10-23'}];
const zeroHead=(await windowsEntries(await unpackWindows(await exportWindows(zeroStake)))).at(-1).value;assert.equal(zeroHead.state.S,1);assert.equal(zeroHead.turnover,'0.00');assert.equal(zeroHead.state.L,'0.00');
console.log('PASS: legacy negative stake counts as zero effective turnover, preserving the original payload');

// Optional twenty-plan metadata and automatic virtual entries survive Windows interchange.
const {planAdvice}=await import('../lib/twenty-plan.mjs');
let twentyHead=freshHead();const twentyEntries=[];
function twentyAction(type,value){const a={id:crypto.randomUUID(),type,value,at:'2026-10-24T22:00:00Z',day:'2026-10-24'};twentyEntries.push(a);twentyHead=apply(twentyHead,a).head;}
twentyAction('import-head',freshHead());twentyAction('twenty-plan',{enabled:true,goal:'1000'});
for(let i=0;i<20;i++)twentyAction('record',{result:'P',bet:planAdvice(twentyHead).stake});
twentyAction('virtual','5');
const twentyRestored=(await windowsEntries(await unpackWindows(await exportWindows(twentyEntries)))).at(-1).value;
assert.deepEqual(twentyRestored.twenty,twentyHead.twenty);assert.equal(twentyRestored.target,'1005.00');assert.deepEqual(twentyRestored.state,twentyHead.state);
assert.equal(planAdvice(twentyRestored).stake,planAdvice(twentyHead).stake);
console.log('PASS: twenty-plan settings, committed automatic and manual virtual amounts survive Windows interchange');
