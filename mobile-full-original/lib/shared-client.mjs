import * as localStore from './store.mjs';
export function createSharedClient({store=localStore,fetcher=(...args)=>fetch(...args),storage=localStorage,online=()=>navigator.onLine,baseline=async()=>{},progress=()=>{}}={}){
 let chain=Promise.resolve(),current=null,account=null;
 const serial=work=>{const locked=()=>globalThis.navigator?.locks?globalThis.navigator.locks.request('81858-shared-ledger',work):work();const next=chain.then(locked,locked);chain=next.catch(()=>{});return next;};
 const pendingKey=()=>`81858-pending-sync:${account.id}`;
 async function request(path='/api/sync',body){
  if(!online())throw Error('离线：已保存的账本可查看，请联网后再登记');
  const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),12000);
  try{const response=await fetcher(path,{method:body?'POST':'GET',cache:'no-store',credentials:'same-origin',headers:body?{'Content-Type':'application/json'}:undefined,body:body?JSON.stringify(body):undefined,signal:controller.signal});let data;try{data=await response.json();}catch{throw Error('请用同一个账号重新登录，才能同步资料');}if(!response.ok){const e=Error(data.error||'同步未完成，待确认操作保留');e.status=response.status;throw e;}return data;}catch(error){if(controller.signal.aborted)throw Error('连接超时，已提交的操作待云端确认；联网后会自动核对');throw error;}finally{clearTimeout(timer);}
 }
 async function localCache(remote){
  const all=await store.books();let b=all.find(b=>b.sharedId===remote.id&&b.sharedOwner===account.id&&b.status==='active');
  if(!b){
   const source=await store.getBook(remote.base_book);
   if(source&&source.status==='active'&&source.seq===remote.base_seq&&JSON.stringify(source.head)===JSON.stringify(remote.base_head))b=source;
   else b=await store.importCloudBook({cloudId:remote.base_book,seq:remote.base_seq,name:remote.name,headDigest:await store.hash(JSON.stringify(remote.base_head))},remote.name,null,progress,baseline);
   b={...b,sharedId:remote.id,sharedOwner:account.id};await store.saveBook(b);
  }
  return b;
 }
 async function pull(preferredId){
  let response=await request('/api/sync?after='+(current?.seq||0));
  if(account&&account.id!==response.account.id)current=null;
  account=response.account;
  if(!response.book){
   const found=preferredId?await store.getBook(preferredId):null;const preferred=found&&(!found.sharedOwner||found.sharedOwner===account.id)?found:null;let sourceId;
   if((!preferred||preferred.head.state.S===0)&&response.candidate){const info=await store.cloudBookInfo(response.candidate.id);const validated=await store.importCloudBook(info,response.candidate.name,null,progress,baseline);await store.backupCloud(validated.id,progress);sourceId=validated.id;}
   else{const local=preferred||await store.createBook('共同账本');progress(0,local.seq);await store.backupCloud(local.id,progress);sourceId=local.id;}
   await request('/api/sync',{mode:'init',sourceId});response=await request('/api/sync?after=0');
  }
  let remote=response.book,b=await localCache(remote),changed=current?.id!==remote.id||current?.seq!==remote.seq;
  if(b.seq>remote.seq)throw Error('本机有未匹配记录，已保留双方账本，请勿重复登记');
  while(b.seq<remote.seq){
   response=await request('/api/sync?after='+b.seq);if(response.book.id!==remote.id)return pull(preferredId);remote=response.book;
   const entries=response.entries;if(!entries.length||entries[0].seq!==b.seq+1||entries.some((a,i)=>a.seq!==b.seq+i+1)||entries.at(-1).seq>remote.seq)throw Error('同步记录缺段，暂不允许登记');
   try{b=await store.appendMany(b.id,entries,b.seq);}catch(error){const latest=await store.getBook(b.id);if(latest&&latest.seq>b.seq&&latest.seq<=remote.seq){b=latest;continue;}throw error;}
   progress(b.seq,remote.seq);changed=true;
  }
  if(JSON.stringify(b.head)!==JSON.stringify(remote.head))throw Error('同步核算未一致，本机和云端记录均保留');
  if(b.name!==remote.name){b={...b,name:remote.name};await store.saveBook(b);}
  current=remote;return {book:b,changed,account};
 }
 async function recover(){
  const text=storage.getItem(pendingKey());if(!text)return;
  let pending;try{pending=JSON.parse(text);}catch{throw Error('待确认操作无法读取，请保留本机资料');}
  if(current.id!==pending.bookId){
   const status=await request('/api/sync?bookId='+encodeURIComponent(pending.bookId)+'&eventId='+encodeURIComponent(pending.action.id));
   if(status.saved){storage.removeItem(pendingKey());return;}
   const error=Error('另一设备已切换共同账本，待确认操作保留在本机；请在更多功能中处理');error.code='PENDING_BOOK_CHANGED';throw error;
  }
  for(let retry=0;retry<4;retry++){
   try{await request('/api/sync',{mode:'append',bookId:pending.bookId,expectedSeq:current.seq,action:pending.action});storage.removeItem(pendingKey());return;}
   catch(error){if(error.status!==409)throw error;await pull();if(current.id!==pending.bookId)return recover();}
  }
  throw Error('其他设备正在连续登记，请稍后重试；待确认操作已保留');
 }
 async function sync(preferredId){const result=await pull(preferredId);if(!storage.getItem(pendingKey()))return result;await recover();return {...await pull(preferredId),changed:true};}
 return {
  sync:preferredId=>serial(()=>sync(preferredId)),
  snapshot:()=>current?{bookId:current.id,seq:current.seq,owner:account.id}:null,
  account:()=>account,
  pending:()=>account?storage.getItem(pendingKey()):null,
  mutate:action=>serial(async()=>{await pull();await recover();await pull();storage.setItem(pendingKey(),JSON.stringify({bookId:current.id,action}));await recover();return (await pull()).book;}),
  publish:(sourceId,snapshot)=>serial(async()=>{
   if(!snapshot)throw Error('请先完成共同账本同步');
   const identity=await request(); // Verify sign-in before publishing any local source.
   if(identity.account.id!==snapshot.owner)throw Error('登录账号已变化，请先同步');
   await store.backupCloud(sourceId,progress);
   await request('/api/sync',{mode:'replace',sourceId,expectedBook:snapshot.bookId,expectedSeq:snapshot.seq});current=null;return (await pull()).book;
  }),
  retryPendingInCurrent:()=>serial(async()=>{await pull();const text=storage.getItem(pendingKey());if(text){const p=JSON.parse(text);p.bookId=current.id;storage.setItem(pendingKey(),JSON.stringify(p));await recover();}return (await pull()).book;}),
 };
}
