import {DIRECTION} from './edition.mjs';
import {actualResult} from './result-symbols.mjs';
import {freshModification,recordModification,virtualModification,updateModification,modificationView,manuallyCloseMoney} from './modification-one.mjs';
import {pendingPlan,planAdvice,scalePlan} from './twenty-plan.mjs';
// Money is stored as decimal strings and calculated in integer cents.
export const fields='D E F G H I J K L M N R S T V W X Y Z AA AB AC AD AE'.split(' ');
const empty=new Set('D E W X Y Z AB AC AD'.split(' '));
export function zero(){return Object.fromEntries(fields.map(k=>[k,empty.has(k)?'':0]));}
export function cents(value){
 const s=String(value??0).trim();if(!/^-?\d+(\.\d{1,2})?$/.test(s))throw Error('金额须为有效数字，最多两位小数');
 const negative=s.startsWith('-');const [a,b='']=s.replace('-','').split('.');return (BigInt(a)*100n+BigInt(b.padEnd(2,'0')))*(negative?-1n:1n);
}
export function money(n){n=BigInt(n);const sign=n<0n?'-':'';n=n<0n?-n:n;return sign+String(n/100n)+'.'+String(n%100n).padStart(2,'0');}
export function roundedDivide(n,d){n=BigInt(n);d=BigInt(d);if(d<=0n)throw Error('除数须为正数');const sign=n<0n?-1n:1n;n=n<0n?-n:n;return sign*((n+d/2n)/d);}
export function add(a,b){return money(cents(a)+cents(b));}
export function step(previous,event,row,initial='2000.00'){
 const p=previous,q={...p};const norm=String(event.a||'').trim().toUpperCase();const newRules=event._rules==='20261020';
 const numeric=v=>(typeof v==='number'&&Number.isFinite(v));
 const bet=numeric(event.b)?cents(event.b):0n;const valid=['B','P'].includes(norm)&&(newRules||(numeric(event.b)&&bet>0n));
 if(newRules)q._initial=String(initial);
 const side=event._direction||'B';q.E=valid?norm:'';q.D=valid?money(norm===side?(side==='B'?roundedDivide((bet<0n?0n:bet)*95n,100n):(bet<0n?0n:bet)):-(bet<0n?0n:bet)):'';
 q.V=money(cents(p.V)+(numeric(event.u)?cents(event.u):0n));
 for(const k of 'W X Y Z AB AC AD'.split(' '))q[k]='';
 if(valid){
  const delta=norm==='B'?1:-1;const manual=numeric(event.c)&&event.c===1;const restart=manual||p.F===0;
  q.F=(restart?0:p.F)+delta;q.G=q.F===0?0:restart?1:p.G+1;q.H=q.F===0?0:restart?Number(delta===1):p.H+Number(delta===1);
  q.I=q.F===0?'0.00':restart?q.D:add(p.I,q.D);q.J=p.J+Number(delta===1);q.K=p.K+delta;q.L=add(p.L,q.D);
  q.M=p.M+Number(q.K===0&&p.K!==0);q.N=(manual?0:p.N)+delta;q.R=p.S===0?1:p.R+Number(restart);q.S=p.S+1;
  q.T=p.S===0||restart?q.D:add(p.T,q.D);q.AA=p.S===0||restart?1:p.AA+1;
  if((manual&&p.S>0&&p.F!==0)||q.F===0){const end=manual?p:q;q.W=manual&&p.S>0&&p.F!==0?p.R:q.R;q.X=end.T;q.Y=manual?'手动提前结算':'庄闲相等归零';q.Z=end.S;q.AB=end.AA;q.AD=end.L;q.AC=money(cents(initial)+cents(end.L)+cents(end.V));q.AE=row;}
 }
 return [q,valid];
}
export function freshHead(initial='2000.00'){
 return {modification:freshModification(DIRECTION),state:zero(),initial:money(cents(initial)),originInitial:money(cents(initial)),eventCount:0,virtualRound:1,anchorEvent:0,anchorProfit:'0.00',target:'0.00',session:1,nextSession:2,period:'第一期',periodId:'period-1',periods:[{id:'period-1',name:'第一期',start:null,end:null}],turnover:'0.00',tiers:{current:['30','100','200','300'],history:['30','100','200','300']}};
}
export function virtualView(h){if(h.modification){const v=modificationView(h.modification);return {real:v.real,profit:v.profit,assets:money(cents(h.initial)+cents(v.profit)),funds:money(cents(h.initial)+cents(h.state.L)+cents(h.state.V))};}const real=cents(h.state.L)-cents(h.anchorProfit);return {real:money(real),profit:money(real-cents(h.target)-cents(pendingPlan(h).addition)),assets:money(cents(h.initial)+real-cents(h.target)-cents(pendingPlan(h).addition)),funds:money(cents(h.initial)+cents(h.state.L)+cents(h.state.V))};}
export function apply(h,action){
 h=structuredClone(h);let row=null;const v=action.value,s=h.state;h.modification??=freshModification(DIRECTION);const m=h.modification;
 if(action.type==='record'||action.type==='cash'||action.type==='raw'){
  if(action.type==='record'&&!h.modification&&h.twenty?.enabled&&!v.manual&&['B','P'].includes(v.result)){const pending=pendingPlan(h);h.target=add(h.target,pending.addition);h.twenty.reached=Math.max(h.twenty.reached||0,Math.min(20,pending.level));}
  const event=action.type==='raw'?v:action.type==='cash'?{a:null,b:null,c:0,u:Number(money(cents(v))),_rules:'20261020'}:{a:actualResult(v.result,DIRECTION),b:Number(money(cents(v.bet))),c:v.manual?1:0,_rules:'20261020',_direction:m.direction};
  if(action.type==='record'&&cents(v.bet)<0n)throw Error('下注金额不能小于0');
  if(['B','P'].includes(String(event.a).toUpperCase())&&s.S>=3000000)throw Error('已达到300万口目标容量，请先完整备份');
  const boundary=s.S>0&&s.S%2500===0&&['B','P'].includes(s.E);const inputRow=boundary?11:(s._input_row??10)+1;
  const previous={...s};if(inputRow===11)previous.AE=0;
  const [next,valid]=step(previous,event,inputRow,h.initial);next._input_row=inputRow;h.state=next;h.eventCount++;
  const desired=next.S===0?1:next.R+Number(next.F===0);
  if(desired!==h.virtualRound){h.virtualRound=desired;h.anchorEvent=next.F===0?h.eventCount:h.eventCount-1;h.anchorProfit=next.F===0?String(next.L):String(s.L);h.target='0.00';if(h.twenty)h.twenty.reached=0;h.session=h.nextSession++;}
  if(valid){recordModification(m,next.E,next.D,{restart:previous.F===0||!!event.c});h.turnover=add(h.turnover,Math.max(0,event.b||0));row={number:next.S,result:next.E,bet:money(cents(event.b||0)),profit:next.D,round:next.R,funds:virtualView(h).funds,history:next.L,roundProfit:next.T,diff:next.F,end:next.Y,periodId:h.periodId,day:action.day||'',at:action.at,turnover:h.turnover};}
 }else if(action.type==='money-close'){
   manuallyCloseMoney(m);
 }else if(action.type==='modification'){updateModification(m,v,s.S);
 }else if(action.type==='twenty-plan'){
  if(typeof v?.enabled!=='boolean')throw Error('方案开关无效');const plan=scalePlan(v.goal);
  h.twenty={enabled:v.enabled,goal:plan.goal,reached:h.twenty?.reached??Math.min(20,Math.max(0,-Math.min(0,s.F)))};
 }else if(action.type==='virtual'){if(cents(v)<0n)throw Error('虚拟追加不能为负数');h.target=add(h.target,v);virtualModification(m,v);}
 else if(action.type==='target'){if(cents(v)<0n)throw Error('虚拟追加总额不能为负数');virtualModification(m,money(cents(v)-cents(h.target)));h.target=money(cents(v));}
 else if(action.type==='virtual-reset'){m.current.target='0.00';m.current.real='0.00';m.current.reached=[];h.anchorProfit=String(s.L);h.anchorEvent=h.eventCount;h.target='0.00';if(h.twenty)h.twenty.reached=0;h.session=h.nextSession++;}
 else if(action.type==='initial'){h.initial=money(cents(v));}
 else if(action.type==='tiers'){for(const side of ['current','history']){if(v[side]?.length!==4)throw Error('左右各需要四档注码');for(const t of v[side])cents(t);}h.tiers=v;}
 else if(action.type==='period'){h.periods=h.periods.map(p=>p.id===h.periodId?{...p,end:action.day}:p);h.periodId=v.id;h.period=v.name;h.periods.push({id:v.id,name:v.name,start:action.day,end:null});}
 else if(action.type==='import-head'){h=structuredClone(v);}
 else if(action.type==='source-piece'){}
 else throw Error('无法识别的记录类型');
 const activePeriod=h.periods.find(p=>p.id===h.periodId);if(!['import-head','source-piece'].includes(action.type)&&activePeriod&&!activePeriod.start&&action.day)activePeriod.start=action.day;
 return {head:h,row};
}
export function interval(h,current=true){if(h.modification){const v=modificationView(h.modification,current?'current':'history');return {average:v.average,text:v.dynamic.slice(0,3).join(' / ')||'—',lower:v.dynamic[0]||'—',upper:v.dynamic.at(-1)||'—'};}const s=h.state,v=virtualView(h),diff=current?s.F:s.K,profit=current?v.profit:s.L;
 const avg=diff===0?(current?money(cents(profit)):(s.S===0?'—':'已归零')):money(roundedDivide(cents(profit),BigInt(Math.abs(diff))));
 const tier=h.tiers[current?'current':'history'];const upper=roundedDivide(cents(tier[2])*85n,100000n)*1000n;
 const lower=/^-?\d/.test(avg)?roundedDivide((cents(avg)<0n?-cents(avg):cents(avg))*15n,10n):null;
 const planned=current?planAdvice(h):null;if(planned)return {average:avg,lower:planned.stake,upper:planned.cap,text:planned.stake+(planned.limited?'（已达参考上限）':''),plan:planned};
 return {average:avg,lower:lower===null?'—':money(lower),upper:money(upper),text:lower===null?'—':lower>upper?'超出常规区间':money(lower)+' ～ '+money(upper)};
}
export function preview(h,amount,direction='庄'){
 const n=cents(amount);if(n<=0n)return null;
 if(h.modification){
  const m=h.modification,win=m.direction==='B'?roundedDivide(n*95n,100n):n;
  const hypothetical=(isWin)=>{const clone=structuredClone(m);recordModification(clone,isWin?m.direction:(m.direction==='B'?'P':'B'),money(isWin?win:-n));return {c:modificationView(clone,'current'),h:modificationView(clone,'history')};};
  const w=hypothetical(true),l=hypothetical(false);
  return {winProfit:w.c.profit,loseProfit:l.c.profit,winAverage:w.c.average,loseAverage:l.c.average,historyWinAverage:w.h.average,historyLoseAverage:l.h.average,historyWin:money(cents(h.state.L)+win),historyLose:money(cents(h.state.L)-n)};
 }
 const s=h.state,v=virtualView(h),d=direction==='庄'?1:-1,win=direction==='庄'?roundedDivide(n*95n,100n):n;
 const one=(p,k)=>k===0?'自动归零':money(roundedDivide(p,BigInt(Math.abs(k))));
 return {historyWinAverage:one(cents(s.L)+win,s.K+d),historyLoseAverage:one(cents(s.L)-n,s.K-d),winProfit:money(cents(v.profit)+win),loseProfit:money(cents(v.profit)-n),winAverage:one(cents(v.profit)+win,s.F+d),loseAverage:one(cents(v.profit)-n,s.F-d),historyWin:money(roundedDivide(cents(s.L)*100n+(direction==='庄'?n*95n:n*100n),100n)),historyLose:money(cents(s.L)-n)};
}
