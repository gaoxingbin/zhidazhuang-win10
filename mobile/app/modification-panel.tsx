'use client';
import {useState,useEffect} from 'react';
import All25DesktopTopics from './all25-panel';
import {modificationView,clockRows,foldedTime,wageView} from '../lib/modification-one.mjs';
import {NAME,BRAND,DIRECTION} from '../lib/edition.mjs';
import {recoveryRows,recoveryHours} from '../lib/downwind-recovery.mjs';
import * as store from '../lib/store.mjs';
function ClockText({row}:{row:any}){let t=null;try{t=foldedTime(row.count,row.rate);}catch{}return <span>第{row.number}回合｜{row.ended?'本回合已结束｜共':'本回合进行中｜累计'}{row.count}口｜{t?`折算${t.hours}小时${Number(t.minutes.toFixed(6))}分钟`:'请填写每小时口数'}</span>;}
function Line({values,label}:{values:any[],label:string}){const rows=values.filter(x=>x.value!==null);if(!rows.length)return <p>暂无{label}</p>;const max=Math.max(1,...rows.map(x=>Number(x.value)));const point=(r:any,i:number)=>[30+i*640/Math.max(1,rows.length-1),150-Number(r.value)/max*110];return <svg viewBox="0 0 700 190" role="img" aria-label={label}><title>{label}</title><polyline points={rows.map((r,i)=>point(r,i).join(',')).join(' ')} fill="none" stroke="#a78126" strokeWidth="2"/>{rows.map((r,i)=>{const [x,y]=point(r,i);return <g key={i}><circle cx={x} cy={y} r="3" fill="#a78126"/><text x={x} y={y-8} textAnchor="middle" fontSize="11">{Number(r.value).toFixed(2)}</text><text x={x} y="175" textAnchor="middle" fontSize="11">{r.number}</text></g>;})}</svg>;}
export default function ModificationPanel({book,run,busy,side='current'}:{book:any,run:(type:string,value:any)=>Promise<any>,busy:boolean,side?:string}){
 const m=book.head.modification;const [clockOpen,setClockOpen]=useState(false),[disciplineOpen,setDisciplineOpen]=useState(false),[details,setDetails]=useState(false),[start,setStart]=useState('1'),[end,setEnd]=useState(''),[range,setRange]=useState<any>(null),[error,setError]=useState('');
 useEffect(()=>{
   const show=()=>setDetails(true);
   window.addEventListener('81858-open-mod-details',show);
   return ()=>window.removeEventListener('81858-open-mod-details',show);
 },[]);
 const [recoverySort,setRecoverySort]=useState('latest'),[draftRecoveryRate,setDraftRecoveryRate]=useState<string|null>(null),[draftRate,setDraftRate]=useState<string|null>(null),[draftGoal,setDraftGoal]=useState<string|null>(null),[draftText,setDraftText]=useState<string|null>(null);
 if(!m)return <p>此旧账本需完整重算后启用修改一。</p>;
 const v=modificationView(m,side),clocks=clockRows(m,book.head.state.S),wages=wageView(m);const text=m.discipline??`利润来自于下风中的码动与胜率的回归。\n做好应对下风六百口、历时三百小时的思想与资金准备。\n以上两点是只打${DIRECTION==='B'?'庄':'闲'}操盘的核心理论，请务必悟透并执行。`;
 async function update(key:string,data:any){setError('');try{return await run('modification',{key,data,side});}catch(e:any){setError(e.message);}}
 async function query(){setError('');try{const a=Number(start),b=Number(end||book.head.state.S);if(!Number.isSafeInteger(a)||!Number.isSafeInteger(b)||a<1||b<a)throw Error('请输入有效起止口号');let total=0,count=0;for(let page=0;page*100<book.head.state.S;page++){const rows=await store.rowPage(book.id,page,100);for(const row of rows)if(row.number>=a&&row.number<=b){total+=Math.round(Number(row.profit)*100);count++;}if(rows.at(-1)?.number<a)break;}setRange({a,b,count,profit:total/100,average:count?total/100/count:null});}catch(e:any){setError(e.message);}}
 return <div className="modification-panel">
 <button type="button" className="discipline-heading approved-desktop-plaque" aria-label={BRAND+' 定盘令，点击展开盘前纪律'} aria-expanded={disciplineOpen} onClick={()=>setDisciplineOpen(!disciplineOpen)}>
  <span className="gold-triangle" aria-hidden="true">{disciplineOpen?'▴':'▾'}</span>
  <strong className="plaque-edition-heading">{BRAND}</strong>
  <span className="plaque-art-row" aria-hidden="true">
   <img className="plaque-animal dragon" src="/approved-dragon.png" width="51" height="34" alt=""/>
   <img className="plaque-approved-image" src="/approved-plaque.png" width="238" height="40" alt=""/>
   <img className="plaque-animal tiger" src="/approved-tiger.png" width="52" height="32" alt=""/>
  </span>
 </button>
 {disciplineOpen&&<div className="discipline-copy"><textarea aria-label="定盘令条文" value={draftText??text} onChange={e=>setDraftText(e.target.value)}/><button disabled={busy} onClick={async()=>{if(await update('discipline',draftText??text))setDraftText(null);}}>保存条文</button></div>}
 <label className="mod-goal">预盈 <input aria-label="预盈" inputMode="decimal" value={draftGoal??m.goals[side]} onChange={e=>setDraftGoal(e.target.value)} onBlur={async()=>{if(draftGoal!==null&&await update('goal',draftGoal))setDraftGoal(null);}}/></label>
 <div className="effective-count">有效口数：{book.head.state.S}／3000000 <button aria-label="展开回合时间" aria-expanded={clockOpen} onClick={()=>setClockOpen(!clockOpen)}>▾</button></div>
 {clockOpen&&<div className="clock-panel"><label>一小时＝<input aria-label="每小时口数" inputMode="decimal" value={draftRate??m.clock.rate} onChange={e=>setDraftRate(e.target.value)} onBlur={async()=>{if(draftRate!==null&&await update('clock-rate',draftRate))setDraftRate(null);}}/>口</label><p><ClockText row={{...clocks[0],rate:draftRate??m.clock.rate}}/></p><button disabled={busy} onClick={()=>update('clock-end',null)}>结束本回合</button>{clocks.slice(1).map(r=><details key={r.number}><summary>第{r.number}回合</summary><ClockText row={r}/></details>)}</div>}
 <button onClick={()=>setDetails(!details)} aria-expanded={details}>更多功能：动态档位、回合、时薪、区间及全部25条 {details?'▴':'▾'}</button>
 {details&&<div className="mod-details"><h3>{NAME} · {side==='current'?'当前回合':'历史系统'}</h3>
 <All25DesktopTopics head={book.head} side={side}/><details><summary>动态下注第4—13档</summary>{v.dynamic.slice(3).map((x:string,i:number)=><div key={i}>×{((16+i)/10).toFixed(1)}：{x}</div>)}</details><details><summary>预盈分布</summary><p>起注基准：{Number(m.goals[side])*15/1000}</p><button disabled={busy} onClick={()=>window.dispatchEvent(new CustomEvent("81858-starting-stake",{detail:String(Number(m.goals[side])*15/1000)}))}>采用起注基准</button><table><thead><tr><th>下风</th><th>新增</th><th>累计</th></tr></thead><tbody>{v.distribution.map((r:any)=><tr key={r.level}><td>{r.level}口</td><td>{r.addition}</td><td>{r.cumulative}</td></tr>)}</tbody></table></details>
 <p>本回合最大动用资产：{v.moneyPeak}</p>
 <details><summary>历史资金回合／手动与自动结束</summary><p>与庄闲胜率回合独立，手动结束不视为真实盈利。</p><div className="mod-table"><table><thead><tr><th>资金回合</th><th>结算类型</th><th>有效口数</th><th>最大动用</th><th>真实盈亏</th><th>未追回目标</th></tr></thead><tbody>{(v.moneyRounds||[]).slice().reverse().map((r:any,i:number)=><tr key={i}><td>{r.number}</td><td>{r.type==='manual'?'手动':'自动'}</td><td>{r.hands??'—'}</td><td>{r.maxAssets}</td><td>{r.realProfit??'—'}</td><td>{r.unrecoveredGoal??'—'}</td></tr>)}</tbody></table></div></details><details><summary>最大动用资产曲线</summary><Line label="本回合最大动用资产" values={[...v.moneyRounds.map((r:any)=>({number:r.number,value:r.maxAssets})),{number:v.moneyNumber,value:v.moneyPeak}]}/></details>
 <details><summary>庄闲回归明细（最高峰值倒序）</summary><div className="mod-table"><table><thead><tr><th>回合</th><th>领先方</th><th>峰值</th><th>到峰值口数</th><th>归零口数</th><th>总口数</th></tr></thead><tbody>{v.returns.map((r:any,i:number)=><tr key={i}><td>{r.number}</td><td>{r.side}</td><td>{r.peak}</td><td>{r.toPeak}</td><td>{r.toZero}</td><td>{r.total}</td></tr>)}</tbody></table></div></details>

 <details><summary>下风总口数回归50%与100%统计</summary>
 <p>50%回归时不归零，继续计算到100%。每个回合独立保存。</p>
 <div style={{display:'flex',gap:6,flexWrap:'wrap'}}>{[['latest','最新回合'],['small','从小到大'],['large','从大到小']].map(([value,label])=><button key={value} type="button" aria-pressed={recoverySort===value} onClick={()=>setRecoverySort(value)}>{label}</button>)}</div>
 <label>每小时口数 <input aria-label="下风回归每小时口数" inputMode="decimal" value={draftRecoveryRate??m.recovery?.rate??'100'} onChange={e=>setDraftRecoveryRate(e.target.value)} onBlur={async()=>{if(draftRecoveryRate!==null&&draftRecoveryRate.trim()&&Number(draftRecoveryRate)>0&&await update('recovery-rate',draftRecoveryRate))setDraftRecoveryRate(null);}}/>口／小时</label>
 <div className="mod-table" style={{maxHeight:400,overflow:'auto'}}>
 <table style={{minWidth:950}}><thead><tr><th>回合</th><th>状态</th><th>最大下风</th><th>到峰值</th><th>峰值→50%</th><th>累计50%</th><th>峰值→100%</th><th>累计100%</th></tr></thead>
 <tbody>{recoveryRows(m.recovery??{count:0,number:1,active:false,rounds:[]},recoverySort).map((r:any)=>{
 const rate=draftRecoveryRate??m.recovery?.rate??'100';
 const fmt=(n:any)=>n===null||n===undefined?'—':(Number(rate)>0?String(n)+'口／'+recoveryHours(n,rate)!.toFixed(2)+'小时':String(n)+'口／—');
 return <tr key={r.number}><td>{r.number}</td><td>{r.state}</td><td>{r.peak}口</td><td>{fmt(r.toPeak)}</td><td>{fmt(r.peakToHalf)}</td><td>{fmt(r.totalHalf)}</td><td>{fmt(r.peakToZero)}</td><td>{fmt(r.totalZero)}</td></tr>;
 })}</tbody></table></div></details>
  <details><summary>时薪统计与曲线</summary><label>一小时＝<input aria-label="时薪每小时口数" inputMode="decimal" defaultValue={m.wages.at(-1)?.rate||''} onBlur={e=>{if(e.target.value)void update('wage-rate',e.target.value);}}/>口（修改后开启新阶段）</label><p>全部有效口数 {wages.count}｜真实净输赢 {wages.profit}｜折算 {wages.hours.toFixed(4)}小时{wages.hourly!==null?`｜综合时薪 ${wages.hourly.toFixed(4)}`:''}</p><Line label="时薪" values={wages.rows.map((r:any,i:number)=>({number:i+1,value:r.hourly}))}/></details>
 <details><summary>区间真实输赢</summary><label>起口<input inputMode="numeric" value={start} onChange={e=>setStart(e.target.value)}/></label><label>末口<input inputMode="numeric" value={end} placeholder={String(book.head.state.S)} onChange={e=>setEnd(e.target.value)}/></label><button disabled={busy} onClick={()=>void query()}>查询</button>{range&&<p>第{range.a}—{range.b}口，共{range.count}口｜真实净输赢 {range.profit}｜平均每口 {range.average??'—'}</p>}</details>
 </div>}{error&&<p role="alert">{error}</p>}</div>;
}
