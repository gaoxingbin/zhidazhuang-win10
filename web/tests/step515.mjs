import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import {Session,newBook,mirrorText} from '../src/engine.mjs';

// 从当前段向前逐段校验，实际录入前取模拟注码，避免用本口结果预测本口。
function expected(t) {
  if (t.length < 20 || t.slice(-20).split('B').length <= 12 || t.slice(-10).split('B').length <= 6) return false;
  let i = t.length;
  for (let n = 0; n <= 6; n++) {
    if (!i) return false;
    const end = i, side = t[i-1];
    while (i && t[i-1] === side) i--;
    if (end-i > (side === 'B' ? 4 : 2)) return false;
  }
  return true;
}
for (const [mode,page] of Object.entries({B:'zhuang',P:'xian',U:'tong',S:'score'})) {
  const html = fs.readFileSync(new URL('../dist/'+page+'.html',import.meta.url),'utf8');
  const part = (a,b) => html.slice(html.indexOf(a),html.indexOf(b,html.indexOf(a)));
  const src = part('let stepSession =','function boHint(') + part('function nsBoxes(', '// 482：') +
    ['verdictOf','roadSide','verdictRoad'].map(f=>html.match(new RegExp('function '+f+'[(][^]*?\\n}'))[0]).join('\n');
  const ses = new Session(newBook(mode)), DIRECTION = mode==='P'?'P':'B';
  ses.setCombo({nsA:'11',nsB:'23',nsC:'37'});
  const jobs=[],said=[],document={getElementById:()=>null};
  const sy={getVoices:()=>[{lang:'zh-CN'},{lang:'zh-CN',id:2}],speak:u=>said.push(u)};
  const c={ses,DIRECTION,document,$:()=>null,M:t=>mirrorText(t,DIRECTION),ST:{mode:'85'},AL:{on:{}},
    window:{speechSynthesis:sy},SpeechSynthesisUtterance:class{constructor(text){this.text=text}},setTimeout:f=>jobs.push(f)};
  vm.runInNewContext(src,c);
  const admin={admin:true,status:'ok'};
  assert(!c.stepState().private515);
  c.private515Device(admin,false);
  assert(document.title.endsWith('81858－516 庄强小碎步及管理员专享指标'));
  const valid='BBBBPP'.repeat(3)+'BBBB'; // 恰好六段完成，当前庄
  assert(c.smallStep515(valid));
  assert(c.smallStep515('PP'+'BBBBPP'.repeat(3))); // 当前闲
  assert(c.smallStep515('BBBBB'+'PP'+'BBBBPP'.repeat(3))); // 五连庄已移出六段
  for(const t of ['BBBBBPPBBBBPPBBBBPPB',valid+'PPP',valid+'B','B'+valid,'BP'.repeat(12),'BBBP'.repeat(6)+'BPBPBPBPBP'])
    assert(!c.smallStep515(t),t);
  const road=('BBP'.repeat(13)+'BBBBBPPP'+'BBBBPP'.repeat(9)+'BP'.repeat(14)).repeat(3).slice(0,300);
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
  assert(said.every(u=>u.text==='庄强小碎步' && u.voice.id===2 && u.pitch===0.65));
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
