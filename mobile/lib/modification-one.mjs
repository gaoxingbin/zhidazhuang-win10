// Independent projections; all money arithmetic uses integer cents.
import {freshDownwind,recordDownwind,recoveryRate} from './downwind-recovery.mjs';
const c=x=>{const s=String(x??0),neg=s.startsWith('-'),[a,b='']=s.replace('-','').split('.');return (BigInt(a)*100n+BigInt(b.padEnd(2,'0')))*(neg?-1n:1n);};
const money=x=>{x=BigInt(x);const sign=x<0n?'-':'';x=x<0n?-x:x;return sign+`${x/100n}.${String(x%100n).padStart(2,'0')}`;};
const div=(n,d)=>{n=BigInt(n);d=BigInt(d);const sign=n<0n?-1n:1n;n=n<0n?-n:n;return sign*((n+d/2n)/d);};
export const nodes=[[5,10],[10,20],[15,70],[20,1000]];
export function positive(value){const n=Number(value);if(!Number.isFinite(n)||n<=0||n>1e9)throw Error('请输入有效正数');return String(value);}
const summary=()=>({count:0,diff:0,real:'0.00',target:'0.00',manualAdded:'0.00',autoAdded:'0.00',reached:[],moneyNumber:1,moneyReal:'0.00',moneyTarget:'0.00',moneyPeak:'0.00',moneyActive:false,moneyStart:0,moneyRounds:[],returnNumber:1,returnDiff:0,returnStart:0,returnPeak:0,returnPositions:[],returnSide:'',returns:[]});
export function freshModification(direction='B'){return {direction,goals:{current:'1000',history:'1000'},current:summary(),history:summary(),clock:{rate:'',after:0,number:1,ended:[]},wages:[],discipline:null,recovery:freshDownwind()};}
function closeMoney(s,type='automatic'){
 if(s.count<=(s.moneyStart??0))throw Error('当前资金回合没有新口，不能重复结束');
 const unearned=c(s.moneyTarget)-c(s.moneyReal);
 s.moneyRounds.push({number:s.moneyNumber,maxAssets:s.moneyPeak,end:s.count,
   hands:s.count-(s.moneyStart??0),realProfit:s.moneyReal,virtualGoal:s.moneyTarget,
   unrecoveredGoal:money(unearned>0n?unearned:0n),type});
 s.moneyNumber++;s.moneyStart=s.count;s.moneyReal='0.00';s.moneyTarget='0.00';
 s.moneyPeak='0.00';s.moneyActive=false;
}
export function manuallyCloseMoney(m){
 // Create a separate logged event; never erase authentic outcome/history totals.
 if(m.current.count<=(m.current.moneyStart??0))throw Error('当前资金回合没有新增口数，不能重复结束');
 for(const side of ['current','history'])closeMoney(m[side],'manual');
}
const addVirtual=(s,amount,kind='manual')=>{
  // Desktop 28/B3 contract: virtual profit and actual cash stay separate.
  s.target=money(c(s.target)+amount);
  s.moneyTarget=money(c(s.moneyTarget)+amount);
  if(kind==='manual')s.manualAdded=money(c(s.manualAdded??'0.00')+amount);
  else s.autoAdded=money(c(s.autoAdded??'0.00')+amount);
  if(c(s.moneyTarget)>c(s.moneyReal))s.moneyActive=true;
};
export function virtualBreakdown(m,side='current'){
  const s=m[side];
  // Legacy saved heads predate source tagging. Infer only for display.
  const estimatedAuto=s.reached.reduce((n,level)=>n+BigInt(nodes.find(x=>x[0]===level)[1]),0n);
  const auto=s.autoAdded!==undefined?c(s.autoAdded):div(c(m.goals[side])*estimatedAuto,1000n);
  const manual=s.manualAdded!==undefined?c(s.manualAdded):c(s.target)-auto;
  return {auto:money(auto),manual:money(manual),total:money(c(s.target)),legacy:s.autoAdded===undefined||s.manualAdded===undefined};
}

export function recordModification(m,result,profit,{restart=false}={}){
 for(const side of ['current','history']){
  const s=m[side];if(side==='current'&&restart){s.diff=0;s.real='0.00';s.target='0.00';s.manualAdded='0.00';s.autoAdded='0.00';s.reached=[];}
  s.count++;s.diff+=result===m.direction?1:-1;s.real=money(c(s.real)+c(profit));s.moneyReal=money(c(s.moneyReal)+c(profit));
  for(const [level,amount]of nodes)if(-s.diff>=level&&!s.reached.includes(level)){s.reached.push(level);addVirtual(s,div(c(m.goals[side])*BigInt(amount),1000n),'auto');}
  s.moneyPeak=money(c(s.moneyPeak)>-c(s.moneyReal)?c(s.moneyPeak):-c(s.moneyReal));
  if(c(s.moneyTarget)>c(s.moneyReal))s.moneyActive=true;
  if(s.moneyActive&&c(s.moneyTarget)<=c(s.moneyReal))closeMoney(s,'automatic');
  s.returnDiff+=result==='B'?1:-1;const peak=Math.abs(s.returnDiff);
  if(peak>s.returnPeak){s.returnPeak=peak;s.returnPositions=[s.count];s.returnSide=result;}else if(peak&&peak===s.returnPeak)s.returnPositions.push(s.count);
  if(!s.returnDiff&&s.returnPeak){for(const pos of s.returnPositions)s.returns.push({number:s.returnNumber,side:s.returnSide,peak:s.returnPeak,toPeak:pos-s.returnStart,toZero:s.count-pos,total:s.count-s.returnStart});s.returnNumber++;s.returnStart=s.count;s.returnPeak=0;s.returnPositions=[];}
 }
 m.recovery??=freshDownwind();recordDownwind(m.recovery,result,m.direction);
 if(m.wages.length){const w=m.wages.at(-1);w.count++;w.profit=money(c(w.profit)+c(profit));}
}
export function virtualModification(m,amount){for(const side of ['current','history'])addVirtual(m[side],c(amount),'manual');}
export function updateModification(m,value,total){
 const {key,data,side='current'}=value;
 if(!['current','history'].includes(side))throw Error('系统无效');
 if(key==='goal'){
  positive(data);const s=m[side],sum=s.reached.reduce((n,k)=>n+nodes.find(x=>x[0]===k)[1],0);
  const delta=div(c(data)*BigInt(sum),1000n)-div(c(m.goals[side])*BigInt(sum),1000n);addVirtual(s,delta,'auto');m.goals[side]=String(data);
 }else if(key==='recovery-rate'){m.recovery??=freshDownwind();m.recovery.rate=recoveryRate(data);}
 else if(key==='clock-rate'){m.clock.rate=data===''?'':positive(data);}
 else if(key==='clock-end'){
  positive(m.clock.rate);const count=total-m.clock.after;if(count<=0)throw Error('当前回合没有有效口数');m.clock.ended.push({number:m.clock.number,count,rate:m.clock.rate,ended:true,end:total});m.clock.after=total;m.clock.number++;
 }else if(key==='wage-rate'){
  const rate=positive(data);if(!m.wages.length)m.wages.push({rate,count:total,profit:m.history.real,after:0});else if(m.wages.at(-1).rate!==rate)m.wages.push({rate,count:0,profit:'0.00',after:total});
 }else if(key==='discipline'){if(typeof data!=='string'||data.length>10000)throw Error('条文内容过长');m.discipline=data;}
 else throw Error('无法识别的设置');
}
export function modificationView(m,side='current'){
 const s=m[side],need=c(s.target)-c(s.real),deficit=Math.max(0,-s.diff),available=need>0n&&deficit>0;
 const average=available?String(div(need,BigInt(deficit)*100n)):'—';
 const dynamic=available?Array.from({length:13},(_,i)=>String(div(need*BigInt(13+i),BigInt(deficit)*1000n))):[];
 return {...s,moneyHands:s.count-(s.moneyStart??0),average,dynamic,profit:money(c(s.real)-c(s.target)),returns:[...s.returns].sort((a,b)=>b.peak-a.peak),distribution:nodes.map(([level,amount],i)=>({level,addition:money(div(c(m.goals[side])*BigInt(amount),1000n)),cumulative:money(div(c(m.goals[side])*BigInt(nodes.slice(0,i+1).reduce((n,x)=>n+x[1],0)),1000n))}))};
}
export function foldedTime(count,rate){if(!rate)return null;positive(rate);const minutes=count*60/Number(rate);return {hours:Math.floor(minutes/60),minutes:minutes%60};}
export function clockRows(m,total){return [{number:m.clock.number,count:total-m.clock.after,rate:m.clock.rate,ended:false},...m.clock.ended.slice().reverse()];}
export function wageView(m){let count=0,hours=0,profit=0n;const rows=m.wages.map(w=>{const h=w.count/Number(w.rate);count+=w.count;hours+=h;profit+=c(w.profit);return {...w,hours:h,hourly:c(w.profit)>0n&&h?Number(w.profit)/h:null};});return {rows,count,hours,profit:money(profit),hourly:profit>0n&&hours?Number(money(profit))/hours:null};}
