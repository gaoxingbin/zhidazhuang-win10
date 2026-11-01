'use client';
import {DESKTOP34} from '../lib/desktop34.mjs';
/** Same 34 categories and labels as desktop. Actions are routed via the
 * actual mobile handlers. No inert buttons advertising completed actions. */
export default function Desktop34Menu({onInvoke,busy}:{onInvoke:(key:string)=>void,busy:boolean}){
 let previous='';
 return <details className="desktop34-index">
  <summary>电脑版34项分类操作导航</summary>
  <p className="desktop28-preview-note">触控操作对应电脑版入口；删除历史等高风险操作须在账本页面核对，不能直接跳过备份。</p>
  <div className="desktop34-menu-list">
  {DESKTOP34.map((item:any,i:number)=>{
    const showHeader=previous!==item.category;previous=item.category;
    return <div className="desktop34-item" key={item.key}>
      {showHeader&&<h4>{item.category}</h4>}
      <button type="button" disabled={busy} onClick={()=>onInvoke(item.key)}>
       {String(i+1).padStart(2,'0')}. {item.label}
      </button>
    </div>;
  })}
  </div>
 </details>;
}
