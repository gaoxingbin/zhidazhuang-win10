/** Pure, read-only statistic. Does not change betting, cash, backups or cloud state. */
export const freshRecovery=(direction='B')=>{
  if(!['B','P'].includes(direction))throw Error('统计方向只能是B或P');
  return {direction,count:0,number:1,active:false,start:0,peak:0,peakAt:0,halfAt:null,diff:0,rounds:[]};
};
const snapshot=(d,closed=false)=>{
  const end=closed?d.count:null, half=d.halfAt;
  return {
    number:d.number,peak:d.peak,diff:closed?0:d.diff,
    status:closed?'100%已完成':half===null?'进行中':'50%已完成',
    toPeak:d.peakAt-d.start+1,
    peakToHalf:half===null?null:half-d.peakAt,
    totalHalf:half===null?null:half-d.start+1,
    peakToZero:end===null?null:end-d.peakAt,
    totalZero:end===null?null:end-d.start+1
  };
};
export function feedRecovery(d,result){
  if(result!=='B'&&result!=='P')return d;
  d.count++;
  const unfavorable=d.direction==='B'?'P':'B';
  if(!d.active){
    if(result!==unfavorable)return d; // Favorable prefix is ignored, not banked.
    d.active=true;d.start=d.peakAt=d.count;d.peak=d.diff=1;d.halfAt=null;return d;
  }
  d.diff+=result===unfavorable?1:-1;
  if(d.diff>d.peak){d.peak=d.diff;d.peakAt=d.count;d.halfAt=null;} // Strictly greater peak only.
  // Reclaim ceil(M/2) hands => residual <= floor(M/2); 50% is not a reset.
  if(d.halfAt===null&&d.diff<=Math.floor(d.peak/2))d.halfAt=d.count;
  if(d.diff===0){
    d.rounds.push(snapshot(d,true));
    d.number++;d.active=false;d.peak=d.diff=0;d.halfAt=null;
  }
  return d;
}
export function recoveryRows(d,order='latest'){
  if(!['latest','small','large'].includes(order))throw Error('无效的排序');
  const rows=[...d.rounds];
  if(d.active)rows.push(snapshot(d));
  if(order==='latest')return rows.reverse();
  rows.sort((a,b)=>order==='small'?a.peak-b.peak||b.number-a.number:b.peak-a.peak||b.number-a.number);
  return rows;
}
export const hoursFor=(hands,rate)=>{
  if(hands===null||hands===undefined)return null;
  const r=Number(rate);
  if(!Number.isFinite(r)||r<=0||r>1e9)return null;
  return hands/r;
};
