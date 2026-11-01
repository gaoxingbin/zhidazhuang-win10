import {apply,cents} from './engine.mjs';
const allowed=new Set(['record','cash','virtual','target','initial','virtual-reset','tiers','period','twenty-plan','modification','money-close']);
export class SyncError extends Error{constructor(message,status=409){super(message);this.status=status;}}
const fail=(message,status=409)=>{throw new SyncError(message,status);};
const parse=book=>book?{...book,head:JSON.parse(book.head),base_head:JSON.parse(book.base_head)}:null;
export async function activeShared(db,owner){return parse(await db.prepare('SELECT b.* FROM sync_books b JOIN sync_accounts a ON a.active_book=b.id WHERE a.owner=? AND b.owner=?').bind(owner,owner).first());}
export async function sharedState(db,owner,after=0){
 const book=await activeShared(db,owner);
 if(!book){const rows=await db.prepare('SELECT id,name,seq,head FROM cloud_books WHERE owner=? AND seq>0 ORDER BY updated DESC LIMIT 30').bind(owner).all();let candidate=null;for(const b of rows.results){try{if(JSON.parse(b.head)?.state?.S>0){candidate={id:b.id,name:b.name,seq:b.seq};break;}}catch{}}return {book:null,entries:[],candidate};}
 const rows=await db.prepare('SELECT data FROM sync_events WHERE book=? AND seq>? AND seq<=? ORDER BY seq LIMIT 500').bind(book.id,Math.max(book.base_seq,after),book.seq).all();
 return {book,entries:rows.results.map(e=>JSON.parse(e.data))};
}
async function sourceBook(db,owner,id){
 if(typeof id!=='string'||id.length>100)fail('来源账本无效',400);
 const b=await db.prepare('SELECT * FROM cloud_books WHERE id=? AND owner=?').bind(id,owner).first();if(!b||b.seq<1)fail('来源账本尚未完整上传');
 const chunks=await db.prepare('SELECT MIN(start_seq) AS first,MAX(end_seq) AS last,SUM(end_seq-start_seq+1) AS count FROM cloud_chunks WHERE book=?').bind(id).first();
 if(chunks?.first!==1||chunks?.last!==b.seq||chunks?.count!==b.seq)fail('来源账本备份不完整，原数据保留');
 let head;try{head=JSON.parse(b.head);}catch{fail('来源账本状态无效',400);}
 if(!head?.state||!Number.isSafeInteger(head.state.S)||head.state.S<0||head.state.S>3000000)fail('来源账本状态无效',400);
 return b;
}
export async function activateShared(db,owner,body){
 const source=await sourceBook(db,owner,body.sourceId),now=new Date().toISOString(),id=crypto.randomUUID(),current=await activeShared(db,owner);
 if(body.mode==='init'){
  if(current)return {book:current};
  // Account primary key makes first-device selection atomic. Losing device's source stays intact.
  await db.batch([
   db.prepare('INSERT INTO sync_books(id,owner,name,base_book,base_seq,base_head,seq,head,created,updated) VALUES(?,?,?,?,?,?,?,?,?,?)').bind(id,owner,source.name,source.id,source.seq,source.head,source.seq,source.head,now,now),
   db.prepare('INSERT OR IGNORE INTO sync_accounts(owner,active_book,updated) VALUES(?,?,?)').bind(owner,id,now),
  ]);
 }else{
  if(!current||body.expectedBook!==current.id||body.expectedSeq!==current.seq)fail('另一设备已有新记录，已保留双方账本；请同步后再切换或更正');
  await db.batch([
   db.prepare('INSERT INTO sync_books(id,owner,name,base_book,base_seq,base_head,seq,head,created,updated) SELECT ?,?,?,?,?,?,?,?,?,? WHERE EXISTS(SELECT 1 FROM sync_accounts a JOIN sync_books b ON b.id=a.active_book WHERE a.owner=? AND b.id=? AND b.seq=?)').bind(id,owner,source.name,source.id,source.seq,source.head,source.seq,source.head,now,now,owner,current.id,current.seq),
   db.prepare('UPDATE sync_accounts SET active_book=?,updated=? WHERE owner=? AND active_book=? AND EXISTS(SELECT 1 FROM sync_books WHERE id=? AND owner=?)').bind(id,now,owner,current.id,id,owner),
  ]);
  const result=await activeShared(db,owner);if(result?.id!==id)fail('切换期间另一设备有更新，副本已保留，请同步后重试');
 }
 return {book:await activeShared(db,owner)};
}
export async function appendShared(db,owner,body){
 const book=await activeShared(db,owner);if(!book||book.id!==body.bookId)fail('共同账本已切换，请先同步');
 const a=body.action;if(!a||typeof a.id!=='string'||a.id.length<1||a.id.length>100||!allowed.has(a.type)||typeof a.at!=='string'||!Number.isFinite(Date.parse(a.at))||typeof a.day!=='string'||!/^\d{4}-\d{2}-\d{2}$/.test(a.day)||JSON.stringify(a).length>12000)fail('操作格式无效',400);
 const amount=value=>{if(!['string','number'].includes(typeof value))fail('金额格式无效',400);const n=cents(value);if(n>100000000000000n||n< -100000000000000n)fail('金额超出支持范围',400);return n;};
 try{if(a.type==='record'){if(!a.value||!['B','P'].includes(a.value.result)||amount(a.value.bet)<0n||('manual'in a.value&&typeof a.value.manual!=='boolean'))fail('B/P登记格式无效',400);}else if(['cash','virtual','target','initial'].includes(a.type)){const n=amount(a.value);if(['virtual','target'].includes(a.type)&&n<0n)fail('虚拟金额不能为负数',400);}else if(a.type==='twenty-plan'){if(typeof a.value?.enabled!=='boolean'||amount(a.value.goal)<=0n)fail('二十口方案格式无效',400);}else if(a.type==='period'){if(!a.value||typeof a.value.id!=='string'||!a.value.id||a.value.id.length>100||typeof a.value.name!=='string'||!a.value.name||a.value.name.length>100)fail('流水期格式无效',400);}else if(a.type==='tiers'){for(const side of ['current','history']){if(!Array.isArray(a.value?.[side])||a.value[side].length!==4)fail('注码档位格式无效',400);for(const value of a.value[side])if(amount(value)<0n)fail('注码不能为负数',400);}}}catch(error){if(error.status)throw error;fail(error.message,400);}
 const event={id:a.id,type:a.type,value:a.value,at:a.at,day:a.day};
 const existing=await db.prepare('SELECT data FROM sync_events WHERE book=? AND event_id=?').bind(book.id,event.id).first();
 if(existing){const {seq,...saved}=JSON.parse(existing.data);if(JSON.stringify(saved)!==JSON.stringify(event))fail('操作标识重复但内容不同，未覆盖记录');return {book:await activeShared(db,owner),event:{...saved,seq},duplicate:true};}
 if(!Number.isSafeInteger(body.expectedSeq)||body.expectedSeq!==book.seq)fail('其他设备已有更新，正在重新同步');
 let next;try{next=apply(book.head,event).head;}catch(error){fail(error.message,400);}
 const entry={...event,seq:book.seq+1},now=new Date().toISOString();
 await db.batch([
  db.prepare('INSERT INTO sync_events(book,seq,event_id,data) SELECT ?,?,?,? WHERE EXISTS(SELECT 1 FROM sync_books b JOIN sync_accounts a ON a.active_book=b.id WHERE a.owner=? AND b.owner=? AND b.id=? AND b.seq=?)').bind(book.id,entry.seq,entry.id,JSON.stringify(entry),owner,owner,book.id,book.seq),
  db.prepare('UPDATE sync_books SET seq=?,head=?,updated=? WHERE id=? AND owner=? AND seq=? AND EXISTS(SELECT 1 FROM sync_events WHERE book=? AND seq=? AND event_id=?)').bind(entry.seq,JSON.stringify(next),now,book.id,owner,book.seq,book.id,entry.seq,entry.id),
 ]);
 const saved=await db.prepare('SELECT data FROM sync_events WHERE book=? AND event_id=?').bind(book.id,event.id).first();if(!saved)fail('其他设备同时登记，正在重新同步');
 return {book:await activeShared(db,owner),event:JSON.parse(saved.data)};
}
