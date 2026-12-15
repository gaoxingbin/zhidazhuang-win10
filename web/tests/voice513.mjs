import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import {mirrorText} from '../src/engine.mjs';
const read = name => fs.readFileSync(new URL('../dist/'+name,import.meta.url),'utf8');
assert.equal(JSON.parse(read('version.json')).v,'520');
assert.match(read('sw.js'),/web-520/);
for (const page of ['zhuang','xian','tong','score']) {
  const html = read(page+'.html');
  assert.match(html,/网页版-520/);
  assert.equal(html.split('stepRecord(side, beforeStep)').length,2);
  const src = ['stepState','stepStop','stepCheck','stepRecord','verdictOf','roadSide','verdictRoad'].map(f=>html.match(new RegExp('function '+f+'[(][^]*?\\n}'))[0]).join('\n');
  const DIRECTION = page==='xian'?'P':'B', sign=DIRECTION==='P'?-1:1;
  const sv={count:30,chop:55,tail:sign===1?'BBPBBP':'PPBPPB',double_signal:-sign};
  const jobs=[],said=[];
  const sy={getVoices:()=>[{lang:'zh-CN',id:1},{lang:'zh-CN',id:2}],speak:u=>said.push(u)};
  const ctx={DIRECTION,M:t=>mirrorText(t,DIRECTION),window:{speechSynthesis:sy},SpeechSynthesisUtterance:class{constructor(text){this.text=text}},setTimeout:f=>jobs.push(f),ses:{engine:{strengthView:()=>sv}},ST:{mode:'86'},AL:{on:{}}};
  vm.runInNewContext(html.slice(html.indexOf('let stepSession ='),html.indexOf('function stepState('))+src,ctx);
  function record(side,d,chop=55){const before=ctx.stepState();sv.double_signal=d*sign;sv.chop=chop;ctx.stepRecord(side,before);}
  const flush=()=>jobs.splice(0).forEach(f=>f());
  record('B',1);flush();record('P',1);flush();record('T',1);ctx.stepCheck();flush();
  assert.equal(said.length,2);
  assert.ok(said.every(u=>u.text==='庄强闲短路' && u.voice.id===2));
  record('B',1);record('P',1,20);flush();record('B',1);flush();
  assert.equal(said.length,2);
  record('P',-1);record('B',1,20);record('P',1);flush();assert.equal(said.length,2);
  record('P',-1);record('B',1);flush();assert.equal(said.length,3);
  console.log(page,'OK');
}
