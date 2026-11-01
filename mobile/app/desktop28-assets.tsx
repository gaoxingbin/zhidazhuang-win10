'use client';
import {virtualBreakdown} from '../lib/modification-one.mjs';
import {virtualView} from '../lib/engine.mjs';
const fmt=(a:any)=>{const n=Number(a??0);return Number.isFinite(n)?n.toLocaleString('zh-CN',{minimumFractionDigits:2,maximumFractionDigits:2}):'—';};
/** Actual desktop v28/B3 8-line asset order with native mobile touch controls. */
export default function DesktopAssets({head,onMoneyClose,onQuickVirtual,busy}:{head:any,onMoneyClose:()=>void,onQuickVirtual:()=>void,busy:boolean}){
 const m=head.modification,breakdown=virtualBreakdown(m),account=virtualView(head);
 const lines=[
  {label:'本回合资产',amount:account.funds},
  {label:'初始资产',amount:head.initial},
  {label:'最大动用资产',amount:m.current.moneyPeak,action:'结束回合'},
  {label:'虚拟追加',amount:breakdown.total},
  {label:'自动／手动追加',amount:breakdown.auto+' / '+breakdown.manual,virtual:true},
  {label:'手动虚拟增加',amount:'',action:'＋追加',virtual:true},
  {label:'账户实盈亏',amount:head.state.I},
  {label:'做盘盈亏',amount:account.profit}
 ];
 return <section className="desktop28-assets" aria-label="只打庄/只打闲最新版电脑版右侧八行资产">
  <h3 className="desktop28-asset-caption">本回合资产</h3>
  <div className="desktop28-asset-grid">
   {lines.map((row,i)=><div className={'desktop28-asset-line '+(row.virtual?'is-virtual ':'')+(i===7?(Number(account.profit)<0?'is-profit-negative':'is-profit-positive'):'')} key={row.label}>
    <span className="asset-desc">{row.label}：</span>
    <strong className="asset-amount">{row.amount!==''?i===4?row.amount:fmt(row.amount):''}</strong>
    {row.action&&<button className="asset-row-button" type="button" disabled={busy} onClick={i===2?onMoneyClose:onQuickVirtual}>{row.action}</button>}
   </div>)}
  </div>
  {breakdown.legacy&&<small className="desktop28-preview-note">旧版记录的自动/手动拆分为历史推算；请先核对账本。</small>}
 </section>;
}
