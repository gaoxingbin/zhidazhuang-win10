// Independent 50% and 100% downwind recovery per betting direction.
// Works on actual B/P outcomes, never on virtual money or manual cash rounds.
export const recoveryRate=value=>{
 const n=Number(value);
 if(String(value).trim()===''||!Number.isFinite(n)||n<=0||n>1e9)throw Error('每小时口数须为有效正数');
 return String(value);
};
export const freshDownwind=()=>({count:0,number:1,active:false,start:0,peak:0,peakAt:0,diff:0,halfAt:null,rounds:[]});
const row=(d,complete=false)=>{
 const half=d.halfAt,end=complete?d.count:null;
 return {number:d.number,peak:d.peak,toPeak:d.peakAt-d.start+1,
  peakToHalf:half===null?null:half-d.peakAt,totalHalf:half===null?null:half-d.start+1,
  peakToZero:end===null?null:end-d.peakAt,totalZero:end===null?null:end-d.start+1,
  state:complete?'100%已完成':half===null?'进行中':'50%已完成',deficit:complete?0:d.diff};
};
export function recordDownwind(d,result,direction='B'){
 if(!['B','P'].includes(result))return;
 if(!['B','P'].includes(direction))throw Error('投注方向无效');
 d.count++;
 const bad=direction==='B'?'P':'B';
 if(!d.active){
  if(result!==bad)return;
  d.active=true;d.start=d.peakAt=d.count;d.peak=d.diff=1;d.halfAt=null;return;
 }
 d.diff+=result===bad?1:-1;
 if(d.diff>d.peak){d.peak=d.diff;d.peakAt=d.count;d.halfAt=null;}
 if(d.halfAt===null&&d.diff<=Math.floor(d.peak/2))d.halfAt=d.count;
 if(d.diff===0){
  d.rounds.push(row(d,true));d.number++;d.active=false;d.diff=d.peak=0;d.halfAt=null;
 }
}
export function recoveryRows(d,order='latest'){
 if(!['latest','small','large'].includes(order))throw Error('排序无效');
 const rows=[...d.rounds];if(d.active)rows.push(row(d));
 if(order==='latest')return rows.reverse();
 return rows.sort((a,b)=>order==='small'?a.peak-b.peak||b.number-a.number:b.peak-a.peak||b.number-a.number);
}
export function recoveryHours(count,rate){
 if(count===null||count===undefined)return null;
 const r=Number(recoveryRate(rate));return count/r;
}
