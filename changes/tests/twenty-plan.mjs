import assert from 'node:assert/strict';
import {apply,freshHead,cents,money,virtualView,interval,preview} from '../lib/engine.mjs';
import {scalePlan,simulatePlan,planAdvice} from '../lib/twenty-plan.mjs';
const action=(type,value)=>({type,value});
const configured=goal=>apply(freshHead(),action('twenty-plan',{enabled:true,goal})).head;
const oracle=['15.00','15.00','15.00','16.14','16.88','17.68','18.89','19.94','21.39','22.68','24.38','25.93','28.24','30.38','32.00','33.52','35.60','37.57','57.08','82.18'];
for(const goal of ['1000','1500','2000','3000','1379.27','0.34','999999.99']){
 const plan=scalePlan(goal),trial=simulatePlan(goal);assert.equal(plan.rows.reduce((a,r)=>a+cents(r.addition),0n),cents(goal));
 let h=configured(goal),previousTarget=0n;
 for(let n=0;n<20;n++){
  const before=structuredClone(h),advice=planAdvice(h),view=virtualView(h);
  assert.equal(advice.stake,trial.rows[n].stake);assert.equal(view.funds,money(cents(h.initial)+cents(h.state.L)));
  assert.equal(interval(h).lower,advice.stake);assert.deepEqual(h,before,'reading a plan must not write a pending addition');
  const win=preview(h,advice.stake);assert.equal(cents(win.loseProfit),cents(view.profit)-cents(advice.stake));
  h=apply(h,action('record',{result:'P',bet:advice.stake})).head;
  assert.equal(cents(h.target)-previousTarget,cents(trial.rows[n].addition));previousTarget=cents(h.target);
  if(goal==='1000')assert.equal(advice.stake,oracle[n]);
 }
 assert.equal(h.target,plan.goal);assert.equal(money(-cents(h.state.L)),trial.loss);assert.equal(planAdvice(h).stake,trial.nextStake);
 if(goal==='1000'){assert.equal(trial.loss,'565.48');assert.equal(trial.average,'78.27');assert.equal(trial.nextStake,'82.39');}
}
for(const goal of ['0','-1','abc','1.001','1e3','0.01','1000000000001'])assert.throws(()=>scalePlan(goal));
// Mixed paths: returning to an already executed level cannot add it again.
let h=configured('1000');for(let i=0;i<4;i++)h=apply(h,action('record',{result:'P',bet:planAdvice(h).stake})).head;
assert.equal(h.target,'1.00');h=apply(h,action('record',{result:'B',bet:'20'})).head;
assert.equal(h.target,'3.00');assert.equal(planAdvice(h).addition,'0.00');
h=apply(h,action('record',{result:'P',bet:'20'})).head;assert.equal(h.target,'3.00');assert.equal(planAdvice(h).addition,'0.00');
// Manual adjustments and target changes never rewrite real losses or committed additions.
h=apply(h,action('virtual','7')).head;const real=h.state.L,committed=h.target;
h=apply(h,action('twenty-plan',{enabled:true,goal:'2000'})).head;assert.equal(h.target,committed);assert.equal(h.state.L,real);
h=apply(h,action('target','4')).head;assert.equal(h.target,'4.00');assert.equal(h.state.L,real);
h=apply(h,action('twenty-plan',{enabled:false,goal:'2000'})).head;assert.equal(planAdvice(h),null);
h=apply(h,action('record',{result:'P',bet:'15'})).head;assert.equal(h.target,'4.00');
// Upper bound limits advice, never changes the recorded amount the user actually entered.
h=configured('1000');h=apply(h,action('virtual','10000')).head;
for(let i=0;i<3;i++)h=apply(h,action('record',{result:'P',bet:'15'})).head;
assert.equal(planAdvice(h).limited,true);assert.equal(planAdvice(h).stake,'85.00');
h=apply(h,action('record',{result:'P',bet:'90'})).head;assert.equal(h.state.D,'-90.00');
// Disable, virtual reset and round restart keep manual control and reset the high-water mark.
h=apply(h,action('virtual-reset')).head;assert.equal(h.target,'0.00');assert.equal(h.twenty.reached,0);
h=apply(h,action('record',{result:'P',bet:'15',manual:true})).head;assert.equal(h.target,'0.00');assert.equal(h.twenty.reached,0);
// Replay/save restore and random path real-account isolation.
for(let seed=1;seed<=50;seed++){
 let plain=freshHead(),planned=configured('1500'),journal=[],rng=seed;
 for(let i=0;i<200;i++){
  rng=(Math.imul(rng,1664525)+1013904223)>>>0;const a=action('record',{result:rng%7<3?'B':'P',bet:String(15+rng%30),manual:i%47===0});
  journal.push(a);plain=apply(plain,a).head;planned=apply(planned,a).head;
  assert.equal(planned.state.L,plain.state.L);assert.equal(planned.state.S,plain.state.S);assert.equal(virtualView(planned).funds,virtualView(plain).funds);
  if(i%29===0)planned=JSON.parse(JSON.stringify(planned));
 }
 let replay=configured('1500');for(const a of journal)replay=apply(replay,a).head;assert.deepEqual(replay,planned);
}
console.log('PASS: baseline oracle; arbitrary-goal cent reconciliation; live/preview/simulation parity; mixed-path once-only additions; manual edits; cap; 10,000 real-account isolation and replay records');
