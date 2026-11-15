'use client';
/**
 * 盈亏整理 79: strictly a display-only, user-ordered list.
 * Never modifies indexedDB, the BP journal, or any account/strategy calculation.
 */
import {useEffect,useRef,useState} from 'react';
import {NAMESPACE} from '../lib/edition.mjs';
import {whole} from '../lib/display-rounding.mjs';

type OrganizerState={removed:string[],order:string[]};
const keyFor=(id:string)=>'81858-pnl-organizer-79:'+NAMESPACE+':'+id;
const legacyKey=(id:string)=>'81858-pnl-organizer-78:'+NAMESPACE+':'+id;
function readState(id:string):OrganizerState{
 if(!id)return {removed:[],order:[]};
 try{
  const raw=localStorage.getItem(keyFor(id));
  if(raw){
   const val=JSON.parse(raw);
   if(val&&Array.isArray(val.removed)&&Array.isArray(val.order))
    return {removed:val.removed.map(String),order:val.order.map(String)};
  }
  // 78 deleted markers remain available; never overwrite that version.
  const earlier=JSON.parse(localStorage.getItem(legacyKey(id))||'[]');
  return {removed:Array.isArray(earlier)?earlier.map(String):[],order:[]};
 }catch{return {removed:[],order:[]};}
}
export function usePnlOrganizer(bookId:string|undefined){
 const key=bookId?keyFor(bookId):'';
 const [data,setData]=useState<{key:string,state:OrganizerState}>({key:'',state:{removed:[],order:[]}});
 useEffect(()=>{setData({key,state:readState(bookId||'')});},[bookId,key]);
 const state=data.key===key?data.state:{removed:[],order:[]};
 function save(next:OrganizerState){
  if(!bookId)return;
  try{localStorage.setItem(key,JSON.stringify(next));setData({key,state:next});}
  catch{window.alert('独立整理状态无法保存；原始账本不受影响。');}
 }
 function dismiss(id:string){save({...state,removed:[...new Set([...state.removed,String(id)])]});}
 function reorder(from:string,to:string,rows:any[]){
  if(from===to)return;
  const entries=orderedEntries(rows,state.removed,state.order);
  const source=entries.find(r=>String(r.number)===from),target=entries.find(r=>String(r.number)===to);
  if(!source||!target)return;
  const originalFrom=entries.findIndex(r=>String(r.number)===from);
  const originalTarget=entries.findIndex(r=>String(r.number)===to);
  const rest=entries.filter(r=>String(r.number)!==from);
  const targetIndex=rest.findIndex(r=>String(r.number)===to);
  rest.splice(targetIndex+(originalFrom<originalTarget?1:0),0,source);
  save({...state,order:rest.map(r=>String(r.number))});
 }
 return {...state,dismiss,reorder};
}
export function orderedEntries(rows:any[],removed:string[],order:string[]):any[]{
 const excluded=new Set(removed);
 const valid=rows.filter(r=>Number.isFinite(Number(r.profit))&&Math.abs(Number(r.profit))>0.1000000001&&!excluded.has(String(r.number)));
 const byId=new Map(valid.map(r=>[String(r.number),r]));
 const used=new Set<string>(),arr:any[]=[];
 for(const raw of order){
  const id=String(raw);
  if(byId.has(id)&&!used.has(id)){arr.push(byId.get(id));used.add(id);}
 }
 return [...arr,...valid.filter(r=>!used.has(String(r.number)))];
}
/** The last retained entry stays aligned with the last authentic BP row. */
export function alignedPnlRows(rows:any[],removed:string[],order:string[]):Array<any|null>{
 const entries=orderedEntries(rows,removed,order);
 return [...Array(Math.max(0,rows.length-entries.length)).fill(null),...entries];
}
export function PnlOrganizerCell({row,dismiss,move}:{row:any|null|undefined;dismiss:(id:string)=>void;move:(from:string,to:string)=>void}){
 const start=useRef<{x:number,y:number}|null>(null);
 if(!row)return <span className="pnl-organizer-blank"> </span>;
 const id=String(row.number),gain=Number(row.profit)>0,cls=gain?'pnl-organizer-gain':'pnl-organizer-loss';
 return <span data-pnl-target={id} className={'pnl-organizer-entry '+cls}>
   <button type="button" className={'pnl-organizer-x '+cls} aria-label={'从盈亏整理删除第'+id+'口'} onClick={()=>dismiss(id)}>×</button>
   <span draggable tabIndex={0} role="button" className="pnl-organizer-grip"
    title="按住金额拖上或拖下，只有整理栏会移动"
    aria-label={'拖动整理第'+id+'口金额'}
    onDragStart={e=>e.dataTransfer.setData('text/x-pnl-id',id)}
    onDragOver={e=>e.preventDefault()}
    onDrop={e=>{e.preventDefault();const from=e.dataTransfer.getData('text/x-pnl-id');if(from)move(from,id);}}
    onPointerDown={e=>{if(e.pointerType==='mouse')return;start.current={x:e.clientX,y:e.clientY};e.currentTarget.setPointerCapture(e.pointerId);}}
    onPointerUp={e=>{
     if(!start.current)return;
     const distance=Math.hypot(e.clientX-start.current.x,e.clientY-start.current.y);start.current=null;
     if(distance<9)return;
     const hit=document.elementFromPoint(e.clientX,e.clientY)?.closest('[data-pnl-target]');
     const to=hit?.getAttribute('data-pnl-target');
     if(to)move(id,to);
    }}>
    {gain?'+':''}{whole(row.profit)}
   </span>
  </span>;
}
