import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import {Session,newBook,mirrorText,Q,cents,decimalText} from '../src/engine.mjs';

// 用正向状态机独立核对每口。中性允许过渡，持续强势不能重新启动。
function replay() {
  let last=0, previous=0, armed=false, active=false;
  return t=>{
    if(t.length<20) return false;
    const count=n=>t.slice(-n).split('B').length-1;
    const d=count(20)>=12 && count(10)>=6 ? 1 : count(20)<=8 && count(10)<=4 ? -1 : 0;
    if(d!==1) active=armed=false;
    if(d===1 && previous!==1 && last===-1) armed=true;
    if(d) last=d;
    previous=d;
    if(/BBBBB$|PPP$/.test(t)) active=armed=false;
    if(armed && t.endsWith('PB')) {
      active=/(?:^|P)B{1,4}P{1,2}B$/.test(t);
      armed=false;
    }
    return active;
  };
}
for (const [mode,page] of Object.entries({B:'zhuang',P:'xian',U:'tong',S:'score'})) {
  const html = fs.readFileSync(new URL('../dist/'+page+'.html',import.meta.url),'utf8');
  const part = (a,b) => html.slice(html.indexOf(a),html.indexOf(b,html.indexOf(a)));
  const src = part('function stars517(', 'function renderStars517(') + part('function wbCols(', 'function mmText(') +
    part('function bpStats(', 'function bpTable(') + part('const VD =','function dirCaption(') + part('let stepSession =','function boHint(') + part('function nsBoxes(', '// 482：') +
    ['verdictOf','roadSide','verdictRoad'].map(f=>html.match(new RegExp('function '+f+'[(][^]*?\\n}'))[0]).join('\n');
  const ses = new Session(newBook(mode)), DIRECTION = mode==='P'?'P':'B';
  ses.setCombo({nsA:'11',nsB:'23',nsC:'37'});
  const jobs=[],said=[],document={getElementById:()=>null};
  const sy={getVoices:()=>[{lang:'zh-CN'},{lang:'zh-CN',id:2}],speak:u=>said.push(u)};
  const c={ses,MODE:mode,Q,cents,decimalText,DIRECTION,SHARED:true,render:()=>{},document,$:()=>null,M:t=>mirrorText(t,DIRECTION),ST:{mode:'85'},AL:{on:{dir:true}},auxOn:()=>true,auxSound:()=>{},dirCaption:()=>{},
    window:{speechSynthesis:sy},SpeechSynthesisUtterance:class{constructor(text){this.text=text}},setTimeout:f=>jobs.push(f)};
  vm.runInNewContext(src,c);
  const bands={base:['130','140','150'],extra:'20'};
  assert.deepEqual([0,1,2,3,4,5].map(n=>c.linkedAmount518(n,'67',bands)),['67','150','160','170','170','170']);
  assert.equal(c.linkedAmount518(0,'',bands),'');
  assert.equal(c.linkedAmount518(2,'',{base:['80','100.15','120'],extra:'0.10'}),'100.25');
  assert(!c.valid518('-1') && !c.valid518('0',true) && !c.valid518('12.345'));
  const admin={admin:true,status:'ok'};
  assert(!c.stepState().enabled);
  c.indicatorDevice(admin,false);
  assert(c.stepState().enabled);
  c.indicatorDevice({admin:false,status:'ok'},false);
  assert(c.stepState().enabled);
  const top={formal:[{name:'拍拍庄',side:'B'}]};
  const hits55=[{name:'拍拍庄',hit:11,n:20}];
  for(let dom=0;dom<=2;dom++) for(let cur=0;cur<=3;cur++) {
    const mm={ready:true,dom,cur};
    assert.equal(c.stars517(mm,true,top,hits55).count,cur>dom?0:cur===1?5:4);
    assert.equal(c.stars517(mm,false,{formal:[],alt:{on:true}},[]).count,cur===1 && dom>=1?1:0);
  }
  const mm={ready:true,dom:2,cur:1};
  assert.equal(c.stars517(mm,true,top,[{name:'拍拍庄',hit:9,n:9}]).count,4);
  assert.equal(c.stars517(mm,true,top,[{name:'拍拍庄',hit:5,n:10}]).count,4);
  assert.equal(c.stars517(mm,true,{formal:[{name:'其他',side:'B'}]},hits55).count,3);
  const losses=[['x',50],['a',-30],['b',-10],['c',-50],['d',-20],['e',-40]];
  assert.deepEqual([0,1,2,3,4,5].map(n=>c.starTarget517(losses,n)),[null,'b','d','a','e','c']);
  assert.equal(c.starTarget517(losses.slice(0,3),3),null);
  assert.equal(c.starTarget517(losses.slice(0,3),4),'b');
  // 即使历史设置开着加码，胜进也只取组合合计。脱离页面运行时，误调用旧加码函数会直接报错。
  const stakeContext = {
    MODE:mode, WIN:DIRECTION, view:{state:{S:1},rows:[{count:1,result:DIRECTION,bet:2000n,profit:1900n}]},
    ZF:{}, zfSave:()=>{}, XS_HANDS:new Map(), XS_TGT:new Map(), roundTen:Number,
    lastRealRow:()=>stakeContext.view.rows[0], avgInfo:()=>({kind:'平均负',value:80}),
    sgSet:()=>null, sgPx:()=>null, ppPri:()=>null, SCADJ:{}
  };
  vm.runInNewContext(part('function winChain(', 'function stepAmt(') +
    part('function stepAmt(', 'function altOn(') + part('function scStopped(', 'const SCH') +
    part('function nsBoxes(', '// 482：') + part('function stakeCombo(', 'function legacyStake516(') +
    part('function comboTen(', 'const ALT ='),stakeContext);
  const args={cm:{formal:[],kinds:['formal'],names:[]},combo:{total:140,
    settings:{scOn:true,scStep:'100',wjAdd:'300',mcOn:true,zhOn:true}}};
  assert.equal(stakeContext.stakeCombo(args),'140');
  assert.equal(stakeContext.XS_TGT.size,0);
  const sign=DIRECTION==='P'?-1:1;
  const verdict=(count,d,text)=>c.verdictTurn({count},d*sign,text);
  verdict(20,-1,'闲强闲长路');
  verdict(21,0,'方向不明');
  verdict(22,1,'庄强庄短路');
  verdict(23,1,'庄强庄短路');
  verdict(24,-1,'闲强闲长路');
  jobs.splice(0).forEach(f=>f());
  assert.deepEqual(said.map(u=>u.text),['闲强结束','注意，闲强转庄强庄短路','庄强结束，转为闲强闲长路']);
  assert(said.every(u=>u.pitch===1.35));
  said.length=0;
  const expected=replay();
  const check=t=>c.smallStep515([...t].map(x=>x.charCodeAt(0)),66);
  const prefix='P'.repeat(20)+'BBBBP'.repeat(3);
  assert(!check(prefix));
  assert(check(prefix+'B'));
  assert(check(prefix+'BBPP'));
  assert(!check(prefix+'BBPPP'));
  assert(!check(prefix+'BBBBB'));
  assert(!check('BBBBP'.repeat(10)));
  let seed=517;
  const mixed=Array.from({length:500},()=>{seed=(1664525*seed+1013904223)>>>0;return seed<2233382994?'B':'P'}).join('');
  const road=mixed+('P'.repeat(20)+'BBBBP'.repeat(6)).repeat(10);
  let t='',k=0,hits=0,ends=0,stars=0;
  const tiers=[0,0,0];
  for(const side of road) {
    const before=c.stepState();
    // 只在测试中模拟买庄，赢进一档，输或退出重置，第四档起留空。
    const tier=before.enabled && before.target ? c.nsTier(c.nsBoxes(ses.engine.entryView()),k) : null;
    if(tier) {
      assert.equal(tier.v,['11','23','37'][k]??'');
      if(tier.v) tiers[k]++;
    }
    ses.record(side,tier?.v || '0');
    t+=side;
    c.stepRecord(side,before);
    const active=expected(t);
    assert.equal(c.stepState().target,active,t);
    k=active && tier && side==='B' ? k+1 : 0;
    if(active) hits++;
    else if(before.target) ends++;
    const sv=ses.engine.strengthView();
    c.view={rows:ses.engine.rows};
    c.mmLast=c.mmScore(t.slice(-300),'B',{sv,sig:sv.fusion_signal});
    const rating=c.currentStars517({entry:ses.engine.entryView()});
    if(rating.count) stars++;
    assert.equal(c.linkedAmount518(rating.count,'80',bands),['80','150','160','170','170','170'][rating.count]);
    assert(rating.count>=0 && rating.count<=5);
    if(t.length<20 || t.slice(-10).split('B').length<=6 || t.slice(-20).split('B').length<=12) assert.equal(rating.count,0);
    jobs.splice(0).forEach(f=>f());
    assert.equal(said.length,hits+ends);
  }
  assert.equal(ses.engine.strengthView().count,1000);
  assert(tiers.every(Boolean));
  assert(said.every(u=>['庄强小碎步，买庄','庄强小碎步结束'].includes(u.text) && u.voice.id===2 && u.pitch===0.65));
  assert.equal(said.filter(x=>x.text==='庄强小碎步结束').length,ends);
  assert.equal(said.filter(x=>x.text==='庄强小碎步，买庄').length,hits);
  assert(stars>0 && ends>0 && c.stepState().target);
  c.stepRecord('T',c.stepState());
  assert.equal(jobs.length,0);
  for(const [d,cache] of [[admin,true],[null,true],
    [{admin:true,status:'mine'},false],[{admin:true,status:'locked'},false],[{admin:true,status:'pending'},false],[null,false]]) {
    c.indicatorDevice(admin,false);
    c.stepRecord('B',c.stepState());
    c.indicatorDevice(d,cache);
    jobs.splice(0).forEach(f=>f());
    assert(!c.stepState().enabled && !c.stepCaption515().includes('小碎步'));
    assert.equal(said.length,hits+ends);
  }
  console.log(page,{hands:1000,hits,ends,stars,tiers});
}

// 模拟 Firestore 从缓存转到服务器、待写入和监听失败。
const sync=fs.readFileSync(new URL('../src/sync.mjs',import.meta.url),'utf8');
let emit,fail;
const listener={db:{},doc:()=>({}),onSnapshot:(_,options,next,error)=>{
  assert.equal(options.includeMetadataChanges,true);
  emit=next;
  fail=error;
}};
vm.runInNewContext(sync.match(/function watchDevice\(.*$/m)[0],listener);
const states=[];
listener.watchDevice('u','d',(d,unconfirmed)=>states.push([!!d?.admin,unconfirmed]));
for(const [fromCache,hasPendingWrites] of [[true,false],[false,false],[false,true]])
  emit({exists:()=>true,data:()=>({admin:true}),metadata:{fromCache,hasPendingWrites}});
fail();
assert.deepEqual(states,[[true,true],[true,false],[true,true],[false,true]]);
console.log('watchDevice OK');
