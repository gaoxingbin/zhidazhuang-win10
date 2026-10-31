import {NAMESPACE} from '../../../lib/edition.mjs';
import {env} from 'cloudflare:workers';
import {getChatGPTUser} from '../../chatgpt-auth';
export const dynamic='force-dynamic';
const json=(data:unknown,status=200)=>Response.json(data,{status,headers:{'Cache-Control':'no-store'}});
export async function GET(request:Request){
 const user=await getChatGPTUser();if(!user)return json({error:'请先登录，再使用云端备份。'},401);
 if(!env.DB)return json({error:'云端备份尚未就绪，本机记录仍保留。'},503);
 const url=new URL(request.url),id=url.searchParams.get('id');
 if(!id){const r=await env.DB.prepare('SELECT id,name,device,seq,created,updated FROM cloud_books WHERE owner=? ORDER BY updated DESC').bind((user.userId+':'+NAMESPACE)).all();return json({books:r.results});}
 const book=await env.DB.prepare('SELECT * FROM cloud_books WHERE id=? AND owner=?').bind(id,(user.userId+':'+NAMESPACE)).first();if(!book)return json({error:'找不到此备份。'},404);
 const after=Math.max(0,Number(url.searchParams.get('after')||0));
 const r=await env.DB.prepare('SELECT start_seq,end_seq,data,digest FROM cloud_chunks WHERE book=? AND start_seq>? ORDER BY start_seq LIMIT 2').bind(id,after).all();
 return json({book:{...book,owner:undefined},chunks:r.results});
}
export async function POST(request:Request){
 const user=await getChatGPTUser();if(!user)return json({error:'请先登录，再使用云端备份。'},401);
 if(!env.DB)return json({error:'云端备份尚未就绪。'},503);
 try{
  if(Number(request.headers.get('content-length')||0)>1800000)return json({error:'单次备份过大，请分批。'},413);
  const data=await request.json() as any;const {id,device,name,entries,head}=data;
  if(typeof id!=='string'||id.length>100||typeof device!=='string'||typeof name!=='string'||name.length>100||!Array.isArray(entries)||entries.length<1||entries.length>500)return json({error:'备份格式无效。'},400);
  const raw=JSON.stringify(entries);if(raw.length>1500000||JSON.stringify(head).length>100000)return json({error:'备份内容过大。'},413);
  const start=entries[0].seq,end=entries.at(-1).seq;
  if(!Number.isSafeInteger(start)||start<1||entries.some((e:any,i:number)=>e.seq!==start+i||typeof e.id!=='string'||typeof e.type!=='string'))return json({error:'备份序号不连续。'},400);
  const digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(raw)))).map(n=>n.toString(16).padStart(2,'0')).join('');
  const now=new Date().toISOString();
  await env.DB.prepare('INSERT OR IGNORE INTO cloud_books(id,owner,device,name,seq,head,created,updated) VALUES(?,?,?,?,0,?,?,?)').bind(id,(user.userId+':'+NAMESPACE),device,name,JSON.stringify({}),now,now).run();
  const current=await env.DB.prepare('SELECT owner,device,seq FROM cloud_books WHERE id=?').bind(id).first<any>();
  if(!current||current.owner!==(user.userId+':'+NAMESPACE)||current.device!==device)return json({error:'此备份属于另一本账本，请另存后再继续。'},403);
  if(current.seq>=start){const saved=await env.DB.prepare('SELECT data,end_seq FROM cloud_chunks WHERE book=? AND start_seq=?').bind(id,start).first<any>();if(saved){const prior=JSON.parse(saved.data),overlap=Math.min(prior.length,entries.length);if(JSON.stringify(prior.slice(0,overlap))===JSON.stringify(entries.slice(0,overlap)))return json({seq:saved.end_seq});}return json({error:'备份版本不同，已保留两边数据，请手动另存。'},409);}
  if(current.seq!==start-1)return json({error:'备份序号不同，已停止覆盖。'},409);
  await env.DB.batch([
   env.DB.prepare('INSERT INTO cloud_chunks(book,start_seq,end_seq,data,digest,created) VALUES(?,?,?,?,?,?)').bind(id,start,end,raw,digest,now),
   env.DB.prepare('UPDATE cloud_books SET name=?,seq=?,head=?,updated=? WHERE id=? AND owner=? AND seq=?').bind(name,end,JSON.stringify(head),now,id,(user.userId+':'+NAMESPACE),start-1),
  ]);
  return json({seq:end});
 }catch{return json({error:'备份未完成，请重试；本机记录不会删除。'},409);}
}
