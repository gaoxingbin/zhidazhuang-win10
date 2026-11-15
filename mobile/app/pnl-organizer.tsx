'use client';
/**
 * 盈亏整理: view-only sidecar. Do not call store/action/engine or change book.
 * Deleted marks live solely in browser localStorage and are keyed per book.
 */
import {useEffect,useState} from 'react';
import {NAMESPACE} from '../lib/edition.mjs';
import {whole} from '../lib/display-rounding.mjs';

function storageKey(bookId:string){return '81858-pnl-organizer-78:'+NAMESPACE+':'+bookId;}
function readRemoved(bookId:string):string[]{
 if(!bookId)return [];
 try{
  const value=JSON.parse(localStorage.getItem(storageKey(bookId))||'[]');
  return Array.isArray(value)?value.filter((item:any)=>typeof item==='string'):[];
 }catch{return [];}
}

export function usePnlOrganizer(bookId:string|undefined){
 const key=bookId?storageKey(bookId):'';
 const [data,setData]=useState<{key:string;removed:string[]}>({key:'',removed:[]});
 useEffect(()=>{setData({key,removed:bookId?readRemoved(bookId):[]});},[bookId,key]);
 const removed=data.key===key?data.removed:[];
 function dismiss(recordNumber:string){
  if(!bookId)return;
  // The only write is to this distinct localStorage key. It is not a book event.
  const next=[...new Set([...readRemoved(bookId),recordNumber])];
  try{localStorage.setItem(key,JSON.stringify(next));setData({key,removed:next});}
  catch{window.alert('独立整理记录无法保存；原始账本未修改，请检查浏览器存储。');}
 }
 return {removed,dismiss};
}

/** Positive wins first, negative losses second; list anchored to last BP row. */
export function alignedPnlRows(rows:any[],removed:string[]):Array<any|null>{
 const excluded=new Set(removed);
 const remaining=rows.filter(row=>Number.isFinite(Number(row.profit))&&Number(row.profit)!==0&&!excluded.has(String(row.number)));
 const ordered=[...remaining.filter(row=>Number(row.profit)>0),...remaining.filter(row=>Number(row.profit)<0)];
 return [...Array(Math.max(0,rows.length-ordered.length)).fill(null),...ordered];
}

export function PnlOrganizerCell({row,dismiss}:{row:any|null|undefined;dismiss:(id:string)=>void}){
 if(!row)return <span className="pnl-organizer-blank"> </span>;
 const gain=Number(row.profit)>0;
 return <button type="button"
  className={'pnl-organizer-erase '+(gain?'pnl-organizer-gain':'pnl-organizer-loss')}
  title="只从盈亏整理删除，不改变原始本口盈亏或账户"
  aria-label={'从盈亏整理删除第'+row.number+'口 '+whole(row.profit)}
  onClick={()=>dismiss(String(row.number))}>× {gain?'+':''}{whole(row.profit)}</button>;
}
