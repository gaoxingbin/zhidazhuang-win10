import {NAMESPACE} from '../../../lib/edition.mjs';
import {env} from 'cloudflare:workers';
import {getChatGPTUser} from '../../chatgpt-auth';
import {sharedState,activateShared,appendShared} from '../../../lib/shared-cloud.mjs';
export const dynamic='force-dynamic';
const json=(data:unknown,status=200)=>Response.json(data,{status,headers:{'Cache-Control':'no-store'}});
export async function GET(request:Request){
 const user=await getChatGPTUser();if(!user)return json({error:'请登录同一个账号，才能同步各设备资料'},401);
 if(!env.DB)return json({error:'共同账本服务尚未就绪'},503);
 try{const url=new URL(request.url);const eventId=url.searchParams.get('eventId'),bookId=url.searchParams.get('bookId');if(eventId&&bookId){const saved=await env.DB.prepare('SELECT e.event_id FROM sync_events e JOIN sync_books b ON b.id=e.book WHERE b.owner=? AND b.id=? AND e.event_id=?').bind((user.userId+':'+NAMESPACE),bookId,eventId).first();return json({saved:!!saved});}const after=Number(url.searchParams.get('after')||0);if(!Number.isSafeInteger(after)||after<0)return json({error:'同步序号无效'},400);return json({account:{id:(user.userId+':'+NAMESPACE),email:user.email},...await sharedState(env.DB,(user.userId+':'+NAMESPACE),after)});}catch{return json({error:'同步连接暂时不可用，本机记录保留'},503);}
}
export async function POST(request:Request){
 const user=await getChatGPTUser();if(!user)return json({error:'请登录同一个账号，才能同步各设备资料'},401);
 if(!env.DB)return json({error:'共同账本服务尚未就绪'},503);
 if(new URL(request.url).origin!==new URL(request.headers.get('origin')||request.url).origin)return json({error:'请求来源无效'},403);
 try{if(Number(request.headers.get('content-length')||0)>20000)return json({error:'操作过大'},413);const raw=await request.text();if(raw.length>20000)return json({error:'操作过大'},413);const body=JSON.parse(raw);
  if(body.mode==='append')return json(await appendShared(env.DB,(user.userId+':'+NAMESPACE),body));
  if(body.mode==='init'||body.mode==='replace')return json(await activateShared(env.DB,(user.userId+':'+NAMESPACE),body));
  return json({error:'同步操作无效'},400);
 }catch(error:any){return json({error:error.status?error.message:'同步保存未确认，请重试同一笔操作；不会重复记账'},error.status||503);}
}
