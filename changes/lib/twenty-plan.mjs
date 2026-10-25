// Confirmed 2026-10-24 template. All money arithmetic uses integer cents.
export const BASE_ADDITIONS=Object.freeze([0,0,0,1,2,3,6,6,10,10,15,15,25,25,20,20,30,30,332,450]);
const parse=value=>{
 const s=String(value??'').trim();if(!/^\d+(\.\d{1,2})?$/.test(s))throw Error('目标利润须为正数，最多两位小数');
 const [a,b='']=s.split('.');const n=BigInt(a)*100n+BigInt(b.padEnd(2,'0'));
 if(n<=0n||n>100000000000000n)throw Error('目标利润超出支持范围');return n;
};
const div=(n,d)=>{const sign=n<0n?-1n:1n;n=n<0n?-n:n;return sign*((n+d/2n)/d);};
const amount=n=>{const sign=n<0n?'-':'';n=n<0n?-n:n;return sign+String(n/100n)+'.'+String(n%100n).padStart(2,'0');};
const signed=value=>{const s=String(value??0);return s.startsWith('-')?-parse(s.slice(1)):/^0+(\.0{1,2})?$/.test(s)?0n:parse(s);};
export function scalePlan(goal){
 const target=parse(goal),minimum=div(target*15n,1000n),cap=div(target*85n,1000n);
 if(minimum<1n)throw Error('目标金额太小，起始下注须至少0.01元');
 let base=0n,prior=0n;
 const rows=BASE_ADDITIONS.map((add,i)=>{base+=BigInt(add);const cumulative=div(target*base,1000n),addition=cumulative-prior;prior=cumulative;return {level:i+1,addition:amount(addition),cumulative:amount(cumulative)};});
 return {goal:amount(target),minimum:amount(minimum),cap:amount(cap),rows};
}
// A level is the current Player lead plus one: before the fourth consecutive loss,
// deficit=3 and the fourth template addition is available. A level applies once.
export function pendingPlan(h){
 const config=h.twenty;if(!config?.enabled)return {level:0,addition:'0.00'};
 const level=Math.max(1,1-Math.min(0,h.state.F));
 if(level>20||level<=(config.reached||0))return {level,addition:'0.00'};
 return {level,addition:scalePlan(config.goal).rows[level-1].addition};
}
export function planAdvice(h){
 if(!h.twenty?.enabled)return null;
 const plan=scalePlan(h.twenty.goal),pending=pendingPlan(h),deficit=Math.max(0,-h.state.F);
 const real=signed(h.state.L)-signed(h.anchorProfit),target=signed(h.target)+signed(pending.addition);
 const need=target-real,average=deficit?div(need>0n?need:0n,BigInt(deficit)):0n;
 const minimum=parse(plan.minimum),cap=parse(plan.cap),recovery=div(average*100n,95n);
 const required=pending.level<=3?minimum:recovery>minimum?recovery:minimum;
 return {...pending,goal:plan.goal,minimum:plan.minimum,cap:plan.cap,required:amount(required),stake:amount(required>cap?cap:required),limited:required>cap,netAverage:amount(average)};
}
export function simulatePlan(goal){
 const plan=scalePlan(goal),min=parse(plan.minimum),cap=parse(plan.cap);let loss=0n;
 const rows=plan.rows.map(row=>{const cumulative=signed(row.cumulative),average=row.level<=3?0n:div(loss+cumulative,BigInt(row.level-1));const required=row.level<=3?min:div(average*100n,95n);const stake=required<min?min:required>cap?cap:required;loss+=stake;return {...row,stake:amount(stake),loss:amount(loss),limited:required>cap};});
 const average=div(loss+parse(plan.goal),20n),required=div(average*100n,95n),stake=required<min?min:required>cap?cap:required;
 return {...plan,rows,loss:amount(loss),average:amount(average),nextStake:amount(stake),nextRequired:amount(required),limited:required>cap};
}
