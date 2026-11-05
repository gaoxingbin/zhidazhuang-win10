import {NAMESPACE,DEVICE_KEY} from './edition.mjs';
import {apply,freshHead,money,cents} from './engine.mjs';
export function uuid(){if(crypto.randomUUID)return crypto.randomUUID();const a=crypto.getRandomValues(new Uint8Array(16));a[6]=(a[6]&15)|64;a[8]=(a[8]&63)|128;return [...a].map((v,i)=>([4,6,8,10].includes(i)?'-':'')+v.toString(16).padStart(2,'0')).join('');}
let connection;
const request=r=>new Promise((resolve,reject)=>{r.onsuccess=()=>resolve(r.result);r.onerror=()=>reject(r.error);});
export async function db(){
 if(connection)return connection;
 connection=await new Promise((resolve,reject)=>{const r=indexedDB.open('zhidazhuang-81858-'+NAMESPACE,1);r.onupgradeneeded=()=>{
  const d=r.result;d.createObjectStore('books',{keyPath:'id'});
  const e=d.createObjectStore('events',{keyPath:['book','seq']});e.createIndex('book','book');
  const rows=d.createObjectStore('rows',{keyPath:['book','number']});rows.createIndex('book','book');
  const daily=d.createObjectStore('daily',{keyPath:['book','period','day']});daily.createIndex('book','book');
  d.createObjectStore('checkpoints',{keyPath:['book','seq']});
 };r.onsuccess=()=>resolve(r.result);r.onerror=()=>reject(r.error);});return connection;
}
const complete=t=>new Promise((resolve,reject)=>{t.oncomplete=resolve;t.onerror=()=>reject(t.error);t.onabort=()=>reject(t.error||Error('保存未完成'));});
export function device(){let id=localStorage.getItem(DEVICE_KEY);if(!id){id=uuid();localStorage.setItem(DEVICE_KEY,id);}return id;}
// Startup scanning is read-only: malformed legacy entries remain intact for recovery.
export function usableBooks(rows){
 if(!Array.isArray(rows))throw Error('本机账本列表读取异常，原数据未修改');
 return rows.filter(b=>b!==null&&typeof b==='object'&&typeof b.id==='string'&&b.id.length>0&&['active','archived','importing'].includes(b.status));
}
export async function books(){const d=await db(),all=await request(d.transaction('books').objectStore('books').getAll());return usableBooks(all).filter(b=>b.status!=='importing').sort((a,b)=>String(b.updated||'').localeCompare(String(a.updated||'')));}
export async function getBook(id){const d=await db();return request(d.transaction('books').objectStore('books').get(id));}
export async function ensureActiveBook(){
 const d=await db(),t=d.transaction(['books','events'],'readwrite'),done=complete(t),bookStore=t.objectStore('books');
 try{
 const existing=await request(bookStore.getAll()),valid=usableBooks(existing);
 let b=valid.find(entry=>entry.status==='active');
 if(b&&(!b.head||typeof b.head!=='object'||!b.head.state))throw Error('本机活动账本内容不完整，已停止操作并保留原始数据');
 // Never silently replace an old nonempty database with a new blank account.
 if(!b){
  if(existing.length)throw Error('本机存在旧账本但没有可用的活动账本，已停止自动新建；原数据保留，请先检查备份');
  const now=new Date().toISOString();b={id:uuid(),device:device(),name:'手机赌场账本',seq:1,cloudSeq:0,head:freshHead(),status:'active',created:now,updated:now};
  bookStore.put(b);t.objectStore('events').add({...action('import-head',b.head),book:b.id,seq:1});
 }
 await done;return b;
 }catch(error){try{t.abort();}catch{}await done.catch(()=>{});throw error;}
}
export async function createBook(name,initial='2000.00',status='active'){
 if(!name.trim()||name.length>60)throw Error('请输入60字以内账本名称');
 const b={id:uuid(),device:device(),name:name.trim(),seq:0,cloudSeq:0,head:freshHead(initial),status,created:new Date().toISOString(),updated:new Date().toISOString()};
 const d=await db(),t=d.transaction(['books','events'],'readwrite'),done=complete(t);try{if(status==='active'){const seed={...action('import-head',b.head),seq:1,book:b.id};b.seq=1;t.objectStore('events').add(seed);}t.objectStore('books').put(b);await done;return b;
 }catch(error){try{t.abort();}catch{}await done.catch(()=>{});throw error;}
}
export function action(type,value){const now=new Date();return {id:uuid(),type,value,at:now.toISOString(),day:[now.getFullYear(),String(now.getMonth()+1).padStart(2,'0'),String(now.getDate()).padStart(2,'0')].join('-')};}
export async function append(id,a){return appendMany(id,[a]);}
export async function appendMany(id,actions,expectedSeq=null){
 if(!Array.isArray(actions)||actions.length<1||actions.length>500)throw Error('单批保存须为1到500条');
 const d=await db(),t=d.transaction(['books','events','rows','daily','checkpoints'],'readwrite'),done=complete(t);
 try{
  const b=await request(t.objectStore('books').get(id));if(!b)throw Error('账本不存在');if(b.status==='archived')throw Error('备份账本只读，请先恢复副本');if(expectedSeq!==null&&b.seq!==expectedSeq)throw Error('本机另一窗口已更新，请重新同步');
  const daily=new Map();
  for(const input of actions){
   if(!input||typeof input.id!=='string'||typeof input.type!=='string'||!input.at)throw Error('备份记录不完整');
   if(['period','virtual-reset','target','initial','twenty-plan','money-close'].includes(input.type))t.objectStore('checkpoints').put({book:id,seq:b.seq,at:input.at,head:b.head,reason:'操作前自动备份'});
   const result=apply(b.head,input),a={...input,seq:b.seq+1};b.seq=a.seq;b.head=result.head;b.updated=a.at;
   t.objectStore('events').add({...a,book:id});
   if(result.row){
    const row={...result.row,book:id,actionId:a.id,seq:a.seq};t.objectStore('rows').put(row);
    const key=[id,row.periodId,row.day],encoded=JSON.stringify(key),old=daily.get(encoded)||await request(t.objectStore('daily').get(key));
    daily.set(encoded,{book:id,period:row.periodId,day:row.day,total:money(cents(old?.total||0)+cents(row.bet)),count:(old?.count||0)+1});
   }
   if(b.head.state.S>0&&b.head.state.S%2500===0)t.objectStore('checkpoints').put({book:id,seq:b.seq,at:a.at,head:b.head});
  }
  for(const value of daily.values())t.objectStore('daily').put(value);
  t.objectStore('books').put(b);await done;return b;
 }catch(error){try{t.abort();}catch{}await done.catch(()=>{});throw error;}
}
export async function saveBook(b){const d=await db(),t=d.transaction('books','readwrite'),done=complete(t);try{t.objectStore('books').put(b);await done;return b;}catch(error){try{t.abort();}catch{}await done.catch(()=>{});throw error;}}
export async function rowPage(id,page=0,size=100){const b=await getBook(id),end=Math.max(0,b.head.state.S-page*size),start=Math.max(1,end-size+1);if(!end)return [];
 const d=await db();return (await request(d.transaction('rows').objectStore('rows').getAll(IDBKeyRange.bound([id,start],[id,end])))).reverse();}
export async function eventPage(id,after=0,limit=500){const d=await db();return request(d.transaction('events').objectStore('events').getAll(IDBKeyRange.bound([id,after+1],[id,Number.MAX_SAFE_INTEGER]),limit));}
export async function dailyRows(id){const d=await db();return request(d.transaction('daily').objectStore('daily').index('book').getAll(id));}
export async function allEvents(id){const out=[];let seq=0;while(true){const list=await eventPage(id,seq,500);if(!list.length)break;out.push(...list.map(({book,...a})=>a));seq=list.at(-1).seq;}return out;}
export async function importJournal(name,entries,replaceId=null,onProgress=()=>{},beforeActivate=async()=>{}){
 if(!Array.isArray(entries)||entries.length>8000000)throw Error('备份格式或记录数无效');
 const replaceSeq=await replacementSeq(replaceId);
 let b=await createBook(name,'2000.00','importing');
 try{for(let i=0;i<entries.length;i+=250){b=await appendMany(b.id,entries.slice(i,i+250));onProgress(Math.min(i+250,entries.length),entries.length);}
 await beforeActivate(b.id);
 return await activateImport(b.id,replaceId,replaceSeq);
 }catch(error){await discardImport(b.id).catch(()=>{});throw error;}
}
export async function replacementSeq(id){if(!id)return null;const b=await getBook(id);if(!b||b.status!=='active')throw Error('覆盖目标不存在或不在使用中');return b.seq;}
export async function activateImport(id,replaceId=null,expectedReplaceSeq=null){
 const d=await db(),t=d.transaction(['books','checkpoints'],'readwrite'),done=complete(t);
 try{
  const b=await request(t.objectStore('books').get(id));if(!b||b.status!=='importing')throw Error('暂存账本不存在或已经启用');
  if(id===replaceId)throw Error('不能覆盖暂存账本自身');
  if(replaceId){const old=await request(t.objectStore('books').get(replaceId));if(!old||old.status!=='active')throw Error('覆盖目标不存在或不在使用中');if(expectedReplaceSeq!==null&&old.seq!==expectedReplaceSeq)throw Error('恢复期间原账本有新增或修改，已停止覆盖；请另存副本或重新导入');t.objectStore('checkpoints').put({book:old.id,seq:old.seq,head:old.head,at:new Date().toISOString(),reason:'覆盖前完整账本保留'});old.status='archived';t.objectStore('books').put(old);}
  b.status='active';b.updated=new Date().toISOString();t.objectStore('books').put(b);await done;return b;
 }catch(error){try{t.abort();}catch{}await done.catch(()=>{});throw error;}
}
export async function discardImport(id){
 const d=await db(),t=d.transaction(['books','events','rows','daily','checkpoints'],'readwrite'),done=complete(t);
 try{
  const b=await request(t.objectStore('books').get(id));if(!b){await done;return;}if(b.status!=='importing')throw Error('只能清理尚未启用的暂存副本');
  const range=IDBKeyRange.bound([id,0],[id,Number.MAX_SAFE_INTEGER]);for(const name of ['events','rows','checkpoints'])t.objectStore(name).delete(range);
  const cursor=t.objectStore('daily').index('book').openKeyCursor(IDBKeyRange.only(id));cursor.onsuccess=()=>{const row=cursor.result;if(row){t.objectStore('daily').delete(row.primaryKey);row.continue();}};
  t.objectStore('books').delete(id);await done;
 }catch(error){try{t.abort();}catch{}await done.catch(()=>{});throw error;}
}
export async function baselineJournal(id){const out=[];let seq=0;while(true){const page=await eventPage(id,seq,250);if(!page.length)return out;for(const {book,...a} of page){out.push(a);if(a.type==='import-head')return out;seq=a.seq;}}}
export async function populateBaseline(id,rows){
 const d=await db();let batch=[];
 async function flush(){if(!batch.length)return;const t=d.transaction(['rows','daily'],'readwrite'),done=complete(t);const daily=new Map();try{for(const r of batch){const row={...r,book:id};t.objectStore('rows').put(row);const key=JSON.stringify([id,r.periodId,r.day]);const old=daily.get(key)||await request(t.objectStore('daily').get([id,r.periodId,r.day]));daily.set(key,{book:id,period:r.periodId,day:r.day,total:money(cents(old?.total||0)+cents(r.bet)),count:(old?.count||0)+1});}for(const v of daily.values())t.objectStore('daily').put(v);await done;batch=[];}catch(error){try{t.abort();}catch{}await done.catch(()=>{});throw error;}}
 for(const r of rows){batch.push(r);if(batch.length>=500)await flush();}await flush();
}
export async function markCloud(id,seq){const d=await db(),t=d.transaction('books','readwrite'),done=complete(t);try{const b=await request(t.objectStore('books').get(id));if(b){b.cloudSeq=Math.max(b.cloudSeq||0,seq);t.objectStore('books').put(b);}await done;return b;}catch(error){try{t.abort();}catch{}await done.catch(()=>{});throw error;}}
async function cloudRequest(url,options={}){
 const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),30000);
 try{const response=await fetch(url,{...options,signal:controller.signal});let result;try{result=await response.json();}catch{throw Error('登录状态可能已过期，请联网重新打开网站后重试');}if(!response.ok)throw Error(result.error||'云端备份未完成');return result;}
 catch(error){if(controller.signal.aborted)throw Error('云端连接超时，本机记录已保留，可点击重试');throw error;}finally{clearTimeout(timer);}
}
export async function backupCloud(id,onProgress=()=>{}){
 let b=await getBook(id);if(!b||b.status==='importing')return;let after=b.cloudSeq||0;
 while(after<b.seq){let entries=await eventPage(id,after,500);let bytes=0;entries=entries.filter(e=>{bytes+=JSON.stringify(e).length;return bytes<1000000;}).map(({book,...e})=>e);if(!entries.length)throw Error('单条记录过大，无法云端备份');
  const r=await cloudRequest('/api/backup',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({id:b.id,device:b.device,name:b.name,head:b.head,entries})});if(!Number.isSafeInteger(r.seq)||r.seq<=after)throw Error('云端确认序号无效，已停止上传，可点击重试');if(r.seq>b.seq)throw Error('云端比本机多出记录，请先另存恢复，停止自动覆盖');after=r.seq;await markCloud(id,after);onProgress(after,b.seq);b=await getBook(id);
 }
 return b;
}
export async function cloudList(){return (await cloudRequest('/api/backup')).books;}
export async function cloudBookInfo(id){
 const r=await cloudRequest('/api/backup?id='+encodeURIComponent(id)+'&after=0');
 if(!Number.isSafeInteger(r.book?.seq)||r.book.seq<1||r.book.seq>8000000)throw Error('云端备份尚未就绪');
 let head;try{head=typeof r.book.head==='string'?JSON.parse(r.book.head):r.book.head;}catch{throw Error('云端账本状态无效');}
 if(!head?.state||!Number.isSafeInteger(head.state.S))throw Error('云端账本状态尚未完整');
 return {cloudId:id,name:r.book.name,seq:r.book.seq,headDigest:await hash(JSON.stringify(head))};
}
async function walkCloudJournal(id,snapshot,onEntries,onProgress){
 let after=0,name='云端恢复账本',expected=snapshot;
 while(true){
  const r=await cloudRequest('/api/backup?id='+encodeURIComponent(id)+'&after='+after);
  if(!Number.isSafeInteger(r.book?.seq)||r.book.seq<0||r.book.seq>8000000||!Array.isArray(r.chunks))throw Error('云端备份格式无效');
  expected??=r.book.seq;name=r.book.name;if(r.book.seq<expected)throw Error('云端备份版本发生变化，请重新恢复');if(after>=expected)break;
  if(!r.chunks.length)throw Error('云端备份尚不完整，已停止恢复，原账本保留');
  for(const c of r.chunks){
   if(after>=expected)break;
   if(typeof c.data!=='string'||await hash(c.data)!==c.digest)throw Error('云端备份校验失败');
   let list;try{list=JSON.parse(c.data);}catch{throw Error('云端备份内容无效');}
   if(!Array.isArray(list)||!list.length||list.length>500||c.start_seq!==after+1||c.end_seq!==after+list.length||list.some((e,i)=>!e||e.seq!==after+1+i||typeof e.id!=='string'||typeof e.type!=='string'||!e.at))throw Error('云端备份不连续');
   if(c.end_seq>expected)throw Error('云端备份版本变化，请重新恢复');
   await onEntries(list);after=c.end_seq;
  }
  onProgress(after,expected);if(after>=expected)break;
 }
 return {name,seq:expected};
}
export async function cloudJournal(id,onProgress=()=>{}){const entries=[];const info=await walkCloudJournal(id,null,async list=>{entries.push(...list);},onProgress);return {name:info.name,entries};}
export async function importCloudBook(info,name,replaceId=null,onProgress=()=>{},beforeActivate=async()=>{}){
 if(typeof info?.cloudId!=='string'||!Number.isSafeInteger(info.seq)||info.seq<1||info.seq>8000000||typeof info.headDigest!=='string')throw Error('请重新选择云端备份');
 const replaceSeq=await replacementSeq(replaceId);
 let b=await createBook(name,'2000.00','importing');
 try{
  await walkCloudJournal(info.cloudId,info.seq,async list=>{b=await appendMany(b.id,list);},onProgress);
  if(b.seq!==info.seq||await hash(JSON.stringify(b.head))!==info.headDigest)throw Error('云端备份尚未完整，或恢复后的账目不一致；原账本已保留');
  await beforeActivate(b.id);return await activateImport(b.id,replaceId,replaceSeq);
 }catch(error){await discardImport(b.id).catch(()=>{});throw error;}
}
export async function hash(text){return [...new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(text)))].map(n=>n.toString(16).padStart(2,'0')).join('');}
export async function exportBackup(id){const b=await getBook(id),entries=await allEvents(id),payload=JSON.stringify(entries);return JSON.stringify({format:'81858-mobile/1',name:b.name,createdAt:new Date().toISOString(),sha256:await hash(payload),entries});}
export async function parseBackup(text){const data=JSON.parse(text);if(data.format!=='81858-mobile/1'||!Array.isArray(data.entries)||await hash(JSON.stringify(data.entries))!==data.sha256)throw Error('不是有效的81858完整备份，或校验失败');return data;}
export async function ascendingRows(id,first=1,size=500){const d=await db();if(!Number.isSafeInteger(first)||first<1||!Number.isSafeInteger(size)||size<1||size>500)throw Error('检查范围无效');return request(d.transaction('rows').objectStore('rows').getAll(IDBKeyRange.bound([id,first],[id,Number.MAX_SAFE_INTEGER]),size));}
export async function recordCount(id){const d=await db();return request(d.transaction('rows').objectStore('rows').index('book').count(id));}
