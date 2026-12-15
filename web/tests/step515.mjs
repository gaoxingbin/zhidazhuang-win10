import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import {Session,newBook,mirrorText} from '../src/engine.mjs';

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
  const src = part('const VD =','function dirCaption(') + part('let stepSession =','function boHint(') + part('function nsBoxes(', '// 482：') +
    ['verdictOf','roadSide','verdictRoad'].map(f=>html.match(new RegExp('function '+f+'[(][^]*?\\n}'))[0]).join('\n');
  const ses = new Session(newBook(mode)), DIRECTION = mode==='P'?'P':'B';
  ses.setCombo({nsA:'11',nsB:'23',nsC:'37'});
  const jobs=[],said=[],document={getElementById:()=>null};
  const sy={getVoices:()=>[{lang:'zh-CN'},{lang:'zh-CN',id:2}],speak:u=>said.push(u)};
  const c={ses,DIRECTION,document,$:()=>null,M:t=>mirrorText(t,DIRECTION),ST:{mode:'85'},AL:{on:{dir:true}},auxOn:()=>true,auxSound:()=>{},dirCaption:()=>{},
    window:{speechSynthesis:sy},SpeechSynthesisUtterance:class{constructor(text){this.text=text}},setTimeout:f=>jobs.push(f)};
  vm.runInNewContext(src,c);
  const admin={admin:true,status:'ok'};
  assert(!c.stepState().private515);
  c.private515Device(admin,false);
  assert(document.title.endsWith('81858－516 庄强小碎步及管理员专享指标'));
  const sign=DIRECTION==='P'?-1:1;
  const verdict=(count,d,text)=>c.verdictTurn({count},d*sign,text);
  verdict(20,-1,'闲强闲长路');
  verdict(21,0,'方向不明');
  verdict(22,1,'庄强庄短路');
  verdict(23,1,'庄强庄短路');
  verdict(24,-1,'闲强闲长路');
  jobs.splice(0).forEach(f=>f());
  assert.deepEqual(said.map(u=>u.text),['注意，闲强转庄强庄短路','注意，庄强转闲强闲长路']);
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
  const road=('P'.repeat(20)+'BBBBP'.repeat(6)).repeat(6);
  let t='',k=0,hits=0;
  const tiers=[0,0,0];
  for(const side of road) {
    const before=c.stepState();
    // 只在测试中模拟买庄，赢进一档，输或退出重置，第四档起留空。
    const tier=before.private515 && before.target ? c.nsTier(c.nsBoxes(ses.engine.entryView()),k) : null;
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
    jobs.splice(0).forEach(f=>f());
    assert.equal(said.length,hits);
  }
  assert.equal(ses.engine.strengthView().count,300);
  assert(tiers.every(Boolean));
  assert(said.every(u=>u.text==='庄强小碎步，买庄' && u.voice.id===2 && u.pitch===0.65));
  assert(c.stepState().target);
  c.stepRecord('T',c.stepState());
  assert.equal(jobs.length,0);
  for(const [d,cache] of [[admin,true],[null,true],[{admin:false},false],[{admin:'false'},false],
    [{admin:true,status:'mine'},false],[{admin:true,status:'locked'},false],[{admin:true,status:'pending'},false],[null,false]]) {
    c.private515Device(admin,false);
    c.stepRecord('B',c.stepState());
    c.private515Device(d,cache);
    jobs.splice(0).forEach(f=>f());
    assert(!c.stepState().private515 && !document.title.includes('小碎步') && !c.stepCaption515().includes('小碎步'));
    assert.equal(said.length,hits);
  }
  console.log(page,300,hits,tiers);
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
