// Version 2 uses independently verified journal blocks and a chained final marker.
// It never builds the complete journal or one complete JSON string in the JS heap.
import * as store from './store.mjs';
const FORMAT='81858-mobile/2',MAX_LINE=2*1024*1024;
const encode=value=>JSON.stringify(value)+'\n';
const chainHash=(prior,start,end,digest)=>store.hash(`${prior}:${start}:${end}:${digest}`);
export async function exportStreamBackup(id,onProgress=()=>{}){
 const b=await store.getBook(id);if(!b||b.status==='importing')throw Error('账本尚未完成保存');
 const header={format:FORMAT,name:b.name,createdAt:new Date().toISOString(),seq:b.seq};
 let chain=await store.hash(JSON.stringify(header)),after=0;const parts=[new Blob([encode(header)])];
 while(after<b.seq){
  const page=(await store.eventPage(id,after,500)).filter(e=>e.seq<=b.seq).map(({book,...a})=>a),entries=[];let bytes=0;for(const a of page){const size=new TextEncoder().encode(JSON.stringify(a)).length;if(size>512*1024)throw Error('单条操作过大，无法分段导出');if(entries.length&&bytes+size>512*1024)break;entries.push(a);bytes+=size;}
  if(!entries.length||entries.some((a,i)=>a.seq!==after+i+1))throw Error('本机记录缺段，已停止导出');
  const start=after+1,end=entries.at(-1).seq,digest=await store.hash(JSON.stringify(entries));chain=await chainHash(chain,start,end,digest);
  parts.push(new Blob([encode({start,end,digest,chain,entries})]));after=end;onProgress(after,b.seq);
 }
 const headDigest=await store.hash(JSON.stringify(b.head));const seal=await store.hash(`${chain}:${headDigest}:${b.seq}`);
 parts.push(new Blob([encode({endOfBackup:true,seq:b.seq,chain,headDigest,seal})]));
 return new Blob(parts,{type:'application/x-ndjson;charset=utf-8'});
}
async function* lines(file){
 const reader=file.stream().getReader(),decoder=new TextDecoder('utf-8',{fatal:true});let pending='';
 try{while(true){const {value,done}=await reader.read();pending+=done?decoder.decode():decoder.decode(value,{stream:true});let pos;while((pos=pending.indexOf('\n'))>=0){const line=pending.slice(0,pos);pending=pending.slice(pos+1);if(line.length>MAX_LINE)throw Error('备份分段过大');if(!line.trim())throw Error('备份包含空白分段');yield line;}if(pending.length>MAX_LINE)throw Error('备份分段过大');if(done)break;}if(pending.trim())yield pending;}
 finally{try{await reader.cancel();}catch{}reader.releaseLock();}
}
export async function readStreamBackup(file,onEntries=async()=>{},onProgress=()=>{}){
 let header=null,chain='',after=0,footer=null;
 for await(const line of lines(file)){
  const item=JSON.parse(line);
  if(!header){if(item.format!==FORMAT||typeof item.name!=='string'||item.name.length>100||!Number.isSafeInteger(item.seq)||item.seq<1||item.seq>8000000)throw Error('不是有效的分段完整备份');header=item;chain=await store.hash(JSON.stringify(header));continue;}
  if(footer)throw Error('备份结束标记之后仍有数据');
  if(item.endOfBackup){if(item.seq!==header.seq||after!==header.seq||item.chain!==chain||typeof item.headDigest!=='string'||item.seal!==await store.hash(`${chain}:${item.headDigest}:${item.seq}`))throw Error('备份尾部校验失败或记录缺段');footer=item;continue;}
  const entries=item.entries;
  if(!Array.isArray(entries)||entries.length<1||entries.length>500||item.start!==after+1||item.end!==after+entries.length||item.end>header.seq||entries.some((a,i)=>!a||a.seq!==after+i+1||typeof a.id!=='string'||typeof a.type!=='string'||!a.at))throw Error('备份记录不连续');
  if(item.digest!==await store.hash(JSON.stringify(entries))||item.chain!==await chainHash(chain,item.start,item.end,item.digest))throw Error('备份分段校验失败');
  chain=item.chain;after=item.end;await onEntries(entries);onProgress(after,header.seq);
 }
 if(!header||!footer)throw Error('备份尚不完整，已停止恢复，原账本保留');
 return {name:header.name,seq:header.seq,headDigest:footer.headDigest};
}
export async function importStreamBackup(file,name,replaceId=null,onProgress=()=>{},beforeActivate=async()=>{}){
 const replaceSeq=await store.replacementSeq(replaceId);
 let b=await store.createBook(name,'2000.00','importing');
 try{const verified=await readStreamBackup(file,async entries=>{b=await store.appendMany(b.id,entries);},onProgress);
 if(b.seq!==verified.seq||await store.hash(JSON.stringify(b.head))!==verified.headDigest)throw Error('恢复后的账本状态不一致，原账本保留');
 await beforeActivate(b.id);return await store.activateImport(b.id,replaceId,replaceSeq);
 }catch(error){await store.discardImport(b.id).catch(()=>{});throw error;}
}
