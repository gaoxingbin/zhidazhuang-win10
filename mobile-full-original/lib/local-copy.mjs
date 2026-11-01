import * as store from './store.mjs';
async function lastPhoneRecord(id,seq){
 const d=await store.db();return new Promise((resolve,reject)=>{const r=d.transaction('events').objectStore('events').openCursor(IDBKeyRange.bound([id,1],[id,seq]),'prev');r.onerror=()=>reject(r.error);r.onsuccess=()=>{const cursor=r.result;if(!cursor)return resolve(null);if(cursor.value.type==='record')return resolve(cursor.value.id);cursor.continue();};});
}
export async function copyLocalBook(sourceId,name,options={},onProgress=()=>{},beforeActivate=async()=>{}){
 const source=await store.getBook(sourceId);if(!source||source.status==='importing')throw Error('来源账本尚未就绪');
 if('editActionId' in options&&(typeof options.editActionId!=='string'||!options.editActionId))throw Error('这口属于电脑版原始历史，请在原电脑版更正后重新导入');
 if('editResult' in options&&!['B','P'].includes(options.editResult))throw Error('本口结果必须为B或P');
 let actionId=options.editActionId||null;if(options.undoLastRecord){actionId=await lastPhoneRecord(sourceId,source.seq);if(!actionId)throw Error('没有可撤销的手机版新增记录');}
 const replaceSeq=options.replaceId===sourceId?source.seq:await store.replacementSeq(options.replaceId);
 let b=await store.createBook(name,'2000.00','importing'),after=0,changed=0;
 try{
  while(after<source.seq){
   const page=(await store.eventPage(sourceId,after,500)).filter(e=>e.seq<=source.seq);if(!page.length||page.some((e,i)=>e.seq!==after+i+1))throw Error('来源账本记录缺段');
   const next=[];for(const {book,...entry} of page){
    if(actionId&&entry.id===actionId){if(entry.type!=='record'||++changed!==1)throw Error('待更正记录无效或重复');if(options.undoLastRecord)continue;entry.value={...entry.value,bet:options.editBet,...('editResult' in options?{result:options.editResult}:{})};}
    next.push(entry);
   }
   if(next.length)b=await store.appendMany(b.id,next);after=page.at(-1).seq;onProgress(after,source.seq);
  }
  if(actionId&&changed!==1)throw Error('这口属于电脑版原始历史，请在原电脑版更正后重新导入');
  if(!actionId&&JSON.stringify(b.head)!==JSON.stringify(source.head))throw Error('恢复副本与来源账本不一致');
  await beforeActivate(b.id);return await store.activateImport(b.id,options.replaceId||null,replaceSeq);
 }catch(error){await store.discardImport(b.id).catch(()=>{});throw error;}
}
