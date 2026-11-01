/* Legacy 20-hand indicative distribution. This does not predict or guarantee profit.
 * Kept for backward-compatible loading of older saved plan settings.
 * Main 27/B2 dynamic calculation uses modification-one.mjs instead.
 */
import {cents,money} from './engine.mjs';
const threshold=[5,10,15,20],weights=[10n,20n,70n,1000n];
const pct=(v,w)=>(v*w+500n)/1000n;
export function scalePlan(goal){
 const g=cents(goal);
 if(g<=0n)throw Error('预盈目标必须大于零');
 return {goal:money(g),minimum:'15.00',cap:'85.00',values:weights.map(w=>money(pct(g,w)))};
}
export function pendingPlan(h){
 const p=h.twenty;
 if(!p?.enabled)return {addition:'0.00',level:0};
 const g=cents(p.goal),deficit=Math.max(0,-Number(h.state.F));
 let addition=0n,level=0;
 for(let i=0;i<threshold.length;i++)if(deficit>=threshold[i]&&(p.reached??0)<threshold[i]){
   addition+=pct(g,weights[i]);level=threshold[i];
 }
 return {addition:money(addition),level};
}
export function planAdvice(h){
 const a=pendingPlan(h);
 const count=Math.max(1,Math.abs(Number(h.state.F)));
 const target=cents(a.addition)+BigInt(Math.max(0,-Number(h.state.F)))*1500n;
 const needed=(target+BigInt(count-1))/BigInt(count);
 const stake=needed>8500n?8500n:needed<1500n?1500n:needed;
 return {addition:a.addition,stake:money(stake),cap:'85.00',limited:needed>8500n};
}
export function simulatePlan(goal){
 const p=scalePlan(goal);
 let accumulated=0n,losing=0n;
 const rows=threshold.map((level,i)=>{
   const addition=cents(p.values[i]);accumulated+=addition;
   const stake=BigInt(Math.min(85,15+level*3.5)*100);
   losing+=stake*BigInt(i===0?5:5);
   return {level,addition:money(addition),cumulative:money(accumulated),stake:money(stake),limited:stake>=8500n};
 });
 const avg=(losing+accumulated)/20n;
 return {...p,rows,average:money(avg),nextStake:money(avg>8500n?8500n:avg),limited:avg>8500n};
}
