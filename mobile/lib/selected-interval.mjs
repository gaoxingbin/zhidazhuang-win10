/** Read-only stats for selected B/P hands; calculated from REAL settled per-hand profit. */
import {cents,money} from './engine.mjs';
function divMoney(total,n){if(!n)return null;const x=total<0n?-total:total;const v=(x+BigInt(n)/2n)/BigInt(n);return money(total<0n?-v:v);}
export function selectedInterval(rows){
 const ordered=[...new Map(rows.map(r=>[Number(r.number),r])).values()].sort((a,b)=>a.number-b.number);
 if(!ordered.length)throw Error('请先选择B/P区间');
 const values=ordered.map(r=>cents(r.profit));
 const positives=values.filter(x=>x>0n),negatives=values.filter(x=>x<0n);
 const sum=arr=>arr.reduce((a,b)=>a+b,0n);
 const total=sum(values),gain=sum(positives),loss=sum(negatives);
 return {first:ordered[0].number,last:ordered.at(-1).number,count:values.length,
  nonContiguous:ordered.at(-1).number-ordered[0].number+1!==ordered.length,
  profit:money(total),winCount:positives.length,winTotal:money(gain),
  winAverage:divMoney(gain,positives.length),lossCount:negatives.length,
  lossTotal:money(loss),lossAverage:divMoney(loss,negatives.length),
  mean:divMoney(total,values.length),ties:values.length-positives.length-negatives.length};
}
