// Optional browser storage diagnostics must never block opening the ledger.
export async function storageStatus(storage,timeoutMs=3000){
 async function bounded(read){let timer;try{return await Promise.race([Promise.resolve().then(read),new Promise((_,reject)=>{timer=setTimeout(()=>reject(Error('timeout')),timeoutMs);})]);}finally{clearTimeout(timer);}}
 const [protection,space]=await Promise.allSettled([
  bounded(async()=>{if(!storage)return '浏览器未提供长期保存状态';if(storage.persisted&&await storage.persisted())return '已获长期保存保护';if(!storage.persist)return '浏览器未提供长期保存状态';return await storage.persist()?'已获长期保存保护':'未获长期保存保护，请保留完整备份';}),
  bounded(async()=>{if(!storage?.estimate)return '';const q=await storage.estimate();return Number.isFinite(q.usage)&&q.usage>=0?`本机已用约 ${(q.usage/1048576).toFixed(1)} MB`:'';})
 ]);
 return [space.status==='fulfilled'?space.value:'空间信息暂不可用',protection.status==='fulfilled'?protection.value:'长期保存状态暂不可用'].filter(Boolean).join(' · ');
}
