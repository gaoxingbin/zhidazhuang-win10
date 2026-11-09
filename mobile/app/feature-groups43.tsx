'use client';
import {useState} from 'react';
import {CURRENT_43,HISTORY_43} from '../lib/feature-groups-43.mjs';

type Entry={label:string,metric?:string,action?:string,note?:string,unsupported?:string};
type Group={title:string,items:Entry[]};
export default function FeatureGroupsMobile43({
 values, onAction, disabled=false,
}:{values:Record<string,string|number|null|undefined>,onAction:(name:string)=>void,disabled?:boolean}){
 const [selected,setSelected]=useState<'current'|'history'|null>(null);
 const [expanded,setExpanded]=useState<Record<string,boolean>>({});
 const groups:Group[]=selected==='history'?HISTORY_43:CURRENT_43;
 function toggle(side:'current'|'history'){setSelected(old=>old===side?null:side);}
 function toggleGroup(key:string){setExpanded(old=>({...old,[key]:!old[key]}));}
 return <div className="feature43-hubs" aria-label="第43版分类指标与功能">
  <div className="feature43-switches">
   <button type="button" aria-expanded={selected==='current'} aria-controls="feature43-current"
      onClick={()=>toggle('current')} className={selected==='current'?'feature43-active':''}>
    当前回合指标与功能集锦 <span aria-hidden="true">{selected==='current'?'▾':'▸'}</span>
   </button>
   <button type="button" aria-expanded={selected==='history'} aria-controls="feature43-history"
      onClick={()=>toggle('history')} className={selected==='history'?'feature43-active':''}>
    历史回合指标与功能集锦 <span aria-hidden="true">{selected==='history'?'▾':'▸'}</span>
   </button>
  </div>
  {selected&&<section id={'feature43-'+selected} className="feature43-content">
   <div className="feature43-caption">第43版同类指标归并 · {groups.length}组，点击小三角展开</div>
   {groups.map((group,i)=>{
    const key=selected+'-'+i,show=!!expanded[key];
    return <div className="feature43-group" key={key}>
     <button type="button" className="feature43-heading" aria-expanded={show}
       onClick={()=>toggleGroup(key)}>
      <span aria-hidden="true">{show?'▾':'▸'}</span><strong>{i+1}. {group.title}</strong>
     </button>
     {show&&<div className="feature43-details">
      {group.items.map((item,j)=><div key={j} className="feature43-item">
       {item.action?<button type="button" disabled={disabled&&item.action!=='tools'}
           onClick={()=>onAction(item.action!)}>{j+1}）{item.label} <span aria-hidden="true">›</span></button>
        :<div className={'feature43-metric '+(item.unsupported?'feature43-unavailable':'')}>
         <span>{j+1}）{item.label}</span>
         {item.metric?<b>{values[item.metric]??'—'}</b>:null}
         {item.note?<small>{item.note}</small>:null}
         {item.unsupported?<small>电脑版43功能；手机版尚未实现：{item.unsupported}</small>:null}
        </div>}
      </div>)}
     </div>}
    </div>;
   })}
  </section>}
 </div>;
}
