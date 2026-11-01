'use client';
import {useEffect,useMemo,useState} from 'react';
import * as store from '../lib/store.mjs';
import {freshRecovery,feedRecovery,recoveryRows,hoursFor} from '../lib/downwind-recovery.mjs';

type RecoveryRow={number:number;peak:number;diff:number;status:string;toPeak:number;peakToHalf:number|null;totalHalf:number|null;peakToZero:number|null;totalZero:number|null};
const fmt=(n:number|null,rate:string)=>{
  if(n===null)return '—';
  const h=hoursFor(n,rate);
  return n.toLocaleString('zh-CN')+'口 / '+(h===null?'—':h.toFixed(2)+'小时');
};
/** New panel reads existing row history only. It never updates or replaces the user's book. */
export default function DownwindRecovery({book,direction='B'}:{book:any;direction?:'B'|'P'}){
  const [entries,setEntries]=useState<RecoveryRow[]>([]);
  const [loading,setLoading]=useState(false);
  const [seen,setSeen]=useState(0);
  const [error,setError]=useState('');
  const [order,setOrder]=useState<'latest'|'small'|'large'>('latest');
  const [rate,setRate]=useState('100');
  const [limit,setLimit]=useState(250);
  useEffect(()=>{
    try{const x=localStorage.getItem('81858-recovery-rate-'+direction);
      if(x&&Number(x)>0&&Number.isFinite(Number(x)))setRate(x);}catch{}
  },[direction]);
  const recordCount=Number(book?.head?.state?.S||0);
  useEffect(()=>{
    let cancelled=false;
    const calculate=async()=>{
      setLoading(true);setError('');setSeen(0);setEntries([]);
      const tracker=freshRecovery(direction);
      try{
        for(let first=1;first<=recordCount;first+=500){
          if(cancelled)return;
          const rows=await store.ascendingRows(book.id,first,500);
          if(!rows.length)throw Error('本机逐口记录不完整，请先完成同步或检查账本。');
          for(const row of rows)feedRecovery(tracker,row.result);
          if(!cancelled&&((first-1)%5000===0||first+500>recordCount))setSeen(tracker.count);
          if(rows.length<Math.min(500,recordCount-first+1))throw Error('本机记录出现缺口，请先检查账本。');
        }
        if(!cancelled)setEntries(recoveryRows(tracker,'latest') as RecoveryRow[]);
      }catch(e:any){if(!cancelled)setError(e?.message||'统计未完成');}
      finally{if(!cancelled)setLoading(false);}
    };
    if(book?.id)void calculate();
    return()=>{cancelled=true;};
  },[book?.id,book?.seq,recordCount,direction]);
  const ordered=useMemo(()=>{
    const a=[...entries];
    if(order==='small')a.sort((x,y)=>x.peak-y.peak||y.number-x.number);
    else if(order==='large')a.sort((x,y)=>y.peak-x.peak||y.number-x.number);
    return a;
  },[entries,order]);
  const perHour=Number(rate);
  const validRate=rate.trim()!==''&&Number.isFinite(perHour)&&perHour>0&&perHour<=1e9;
  function changeRate(next:string){
    setRate(next);
    if(next.trim()&&Number.isFinite(Number(next))&&Number(next)>0&&Number(next)<=1e9){
      try{localStorage.setItem('81858-recovery-rate-'+direction,next);}catch{}
    }
  }
  return <section className="recovery25" aria-label="下风总口数回归50%与100%统计">
    <h3>下风总口数回归50%与100%统计</h3>
    <p className="fineprint">{direction==='B'?'只打庄：闲领先，庄追回。':'只打闲：庄领先，闲追回。'} 50%回归后仍保留剩余下风，直至零轴才完成100%。口数包括所有有效庄闲牌面及中间震荡，和局不计。</p>
    <div style={{display:'flex',alignItems:'center',gap:10,flexWrap:'wrap',margin:'12px 0'}}>
      <label>每小时口数 <input aria-label="下风回归每小时口数" style={{width:105,marginLeft:6}} inputMode="decimal" value={rate} onChange={e=>changeRate(e.target.value)}/> 口／小时</label>
      <button className={order==='latest'?'button':'button secondary'} onClick={()=>{setOrder('latest');setLimit(250);}}>最新回合</button>
      <button className={order==='small'?'button':'button secondary'} onClick={()=>{setOrder('small');setLimit(250);}}>从小到大</button>
      <button className={order==='large'?'button':'button secondary'} onClick={()=>{setOrder('large');setLimit(250);}}>从大到小</button>
    </div>
    {!validRate&&<p role="alert">请输入有效的每小时口数；原始牌路统计不受影响。</p>}
    <p className="fineprint">{loading?'正在读取并核对庄闲记录：'+seen.toLocaleString()+' / '+recordCount.toLocaleString()+'口':error?'读取未完成：'+error:'已统计'+recordCount.toLocaleString()+'口，共'+entries.length.toLocaleString()+'轮（包括进行中）'}</p>
    <div style={{maxHeight:420,overflow:'auto',border:'1px solid #dce3eb',borderRadius:8}}>
      <table style={{minWidth:1160,width:'100%',borderCollapse:'collapse'}}>
        <thead><tr>{['回合','状态','下风峰值','到峰值口数/小时','峰值至50%口数/小时','累计50%口数/小时','峰值至100%口数/小时','累计100%口数/小时'].map(x=><th key={x} style={{padding:8,borderBottom:'1px solid #ddd',position:'sticky',top:0,background:'#fff'}}>{x}</th>)}</tr></thead>
        <tbody>{ordered.slice(0,limit).map(r=><tr key={r.number}>
          <td>{r.number}</td><td>{r.status}</td><td>{r.peak}口</td>
          <td>{fmt(r.toPeak,validRate?rate:'')}</td>
          <td>{fmt(r.peakToHalf,validRate?rate:'')}</td>
          <td>{fmt(r.totalHalf,validRate?rate:'')}</td>
          <td>{fmt(r.peakToZero,validRate?rate:'')}</td>
          <td>{fmt(r.totalZero,validRate?rate:'')}</td>
        </tr>)}</tbody>
      </table>
    </div>
    {limit<ordered.length&&<button className="button secondary" style={{marginTop:8}} onClick={()=>setLimit(n=>Math.min(n+250,ordered.length))}>继续显示后面250条（共{ordered.length}条）</button>}
    <p className="fineprint">只读统计。排序与换算参数不改写原始记录、真实资金、下注或云端账本。更正或恢复后重新打开可全量重新计算。</p>
  </section>;
}
