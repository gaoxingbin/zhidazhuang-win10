import {freshModification,recordModification,virtualModification,updateModification} from './modification-one.mjs';
import {DIRECTION} from './edition.mjs';
import {uuid} from './store.mjs';
import {scalePlan} from './twenty-plan.mjs';
import initSqlJs from 'sql.js';
import {unzipSync,zipSync,strToU8} from 'fflate';
import {freshHead,zero,money,cents,apply,virtualView} from './engine.mjs';
let sqlPromise;
export function sql(wasmBinary){return sqlPromise ||=initSqlJs(wasmBinary?{wasmBinary}:{locateFile:()=>'/sql-wasm.wasm'});}
export function values(db,query,args=[]){const s=db.prepare(query);try{s.bind(args);const rows=[];while(s.step())rows.push(s.getAsObject());return rows;}finally{s.free();}}
const exists=(db,name)=>values(db,"SELECT name FROM sqlite_master WHERE name=?",[name]).length>0;
export async function digestBytes(bytes){return [...new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))].map(n=>n.toString(16).padStart(2,'0')).join('');}
export function toBase64(bytes){let s='';for(let i=0;i<bytes.length;i+=8192)s+=String.fromCharCode(...bytes.subarray(i,i+8192));return btoa(s);}
export function fromBase64(s){return Uint8Array.from(atob(s),c=>c.charCodeAt(0));}
export async function unpackWindows(buffer){let bytes=new Uint8Array(buffer);if(bytes[0]===80&&bytes[1]===75){const files=unzipSync(bytes);if(!files['database.sqlite']||!files['manifest.json'])throw Error('请导入原程序的完整ZIP备份');const meta=JSON.parse(new TextDecoder().decode(files['manifest.json']));bytes=files['database.sqlite'];if(meta.format!=='zdb-sqlite-backup'||meta.version!==1||meta.database_size!==bytes.length||meta.database_sha256!==await digestBytes(bytes))throw Error('电脑版备份校验失败');}
 if(new TextDecoder().decode(bytes.subarray(0,15))!=='SQLite format 3')throw Error('不是有效的电脑版SQLite数据');return bytes;}
export function inspectDatabase(db){
 if(!exists(db,'events')||!exists(db,'configuration'))throw Error('缺少81858记录表');
 const integrity=db.exec('PRAGMA quick_check');if(integrity[0]?.values[0]?.[0]!=='ok')throw Error('数据库完整性检查失败');
 const conf=Object.fromEntries(values(db,'SELECT key,value FROM configuration').map(r=>[r.key,r.value]));const h=freshHead(conf.initial||'2000');
 const last=values(db,'SELECT id,state FROM events ORDER BY id DESC LIMIT 1')[0];if(last){h.state=JSON.parse(last.state);h.eventCount=Number(last.id);}
 const s=h.state;h.virtualRound=s.S===0?1:s.R+Number(s.F===0);h.originInitial=exists(db,'virtual_metadata')?(values(db,"SELECT value FROM virtual_metadata WHERE key='initial_origin'")[0]?.value||h.initial):h.initial;
 for(const side of ['current','history'])h.tiers[side]=[1,2,3,4].map(i=>conf[side+'.tier'+i]||h.tiers[side][i-1]);
 if(conf.mobile_twenty_plan){const plan=JSON.parse(conf.mobile_twenty_plan);if(typeof plan.enabled!=='boolean'||!Number.isInteger(plan.reached)||plan.reached<0||plan.reached>20)throw Error('二十口方案状态无效');scalePlan(plan.goal);h.twenty=plan;}
 const hasSessions=exists(db,'virtual_sessions');
 h.nextSession=hasSessions?Number(values(db,'SELECT COALESCE(MAX(id),0)+1 AS n FROM virtual_sessions')[0].n):1;
 const active=hasSessions?values(db,'SELECT id,anchor_event FROM virtual_sessions WHERE real_round=? ORDER BY created_ns DESC,id DESC LIMIT 1',[h.virtualRound])[0]:null;
 if(active){
  h.session=Number(active.id);let lower='0';
  if(exists(db,'virtual_provenance'))lower=values(db,"SELECT CAST(COALESCE(MAX(s.created_ns),0) AS TEXT) AS n FROM virtual_sessions s JOIN virtual_provenance p ON p.session_id=s.id WHERE s.real_round=? AND p.kind='manual'",[h.virtualRound])[0].n;
  h.anchorEvent=Number(values(db,'SELECT MIN(anchor_event) AS n FROM virtual_sessions WHERE real_round=? AND created_ns>=CAST(? AS INTEGER)',[h.virtualRound,lower])[0].n);
  const base=values(db,'SELECT state FROM events WHERE id=?',[h.anchorEvent])[0];h.anchorProfit=base?String(JSON.parse(base.state).L):'0.00';
  let target=0n;const amounts=db.prepare('SELECT v.amount FROM virtual_entries v JOIN virtual_sessions s ON s.id=v.session_id WHERE s.real_round=? AND s.created_ns>=CAST(? AS INTEGER)');
  try{amounts.bind([h.virtualRound,lower]);while(amounts.step())target+=cents(amounts.getAsObject().amount);}finally{amounts.free();}
  h.target=money(target);
 }else{h.session=h.nextSession++;h.anchorEvent=h.eventCount;h.anchorProfit=String(s.L);h.target='0.00';}
 if(exists(db,'turnover_periods')){h.periods=values(db,'SELECT * FROM turnover_periods ORDER BY rowid').map(r=>({id:r.id,name:r.name,start:r.start_day,end:r.end_day}));const p=values(db,'SELECT * FROM turnover_periods WHERE end_utc IS NULL')[0];if(p){h.periodId=p.id;h.period=p.name;}}
 else{h.periods=[{id:'legacy',name:'旧记录（日期未知）',start:null,end:'未知'},{id:'period-1',name:'第一期',start:null,end:null}];}
 h.modification=reconstructModification(db);return h;
}

export function reconstructModification(db){
 if(exists(db,'mobile_modification_head')){const r=values(db,'SELECT data FROM mobile_modification_head WHERE id=1')[0];if(r){const m=JSON.parse(r.data);if(m.direction!==DIRECTION)throw Error('账本投注方向不同，请使用对应版本');return m;}}
 const m=freshModification(DIRECTION),settings=exists(db,'modification_settings')?Object.fromEntries(values(db,'SELECT key,value FROM modification_settings').map(r=>[r.key,r.value])):{};
 if(settings.direction&&settings.direction!==DIRECTION)throw Error('账本投注方向不同，请使用对应版本');
 for(const side of ['current','history'])if(settings[side+'.goal'])m.goals[side]=settings[side+'.goal'];
 const additions=new Map();if(exists(db,'virtual_entry_anchors'))for(const r of values(db,'SELECT a.event_id,v.amount FROM virtual_entries v JOIN virtual_entry_anchors a USING(request_id)')){const list=additions.get(r.event_id)||[];list.push(r.amount);additions.set(r.event_id,list);}
 let priorRound=null;const stmt=db.prepare('SELECT id,payload,state,valid FROM events ORDER BY id');try{while(stmt.step()){const r=stmt.getAsObject(),s=JSON.parse(r.state),p=JSON.parse(r.payload);if(r.valid){if((p._direction||'B')!==DIRECTION)throw Error('历史含其他投注方向，原账本保留，请使用对应版本');recordModification(m,s.E,s.D,{restart:priorRound!==null&&priorRound!==s.R});priorRound=s.R;}for(const amount of additions.get(r.id)||[])virtualModification(m,amount);}}finally{stmt.free();}
 m.clock.rate=settings['clock.rate']||'';m.discipline=settings.discipline||null;
 if(settings['clock.boundaries'])for(const b of JSON.parse(settings['clock.boundaries'])){const total=Number(values(db,'SELECT COUNT(*) AS n FROM events WHERE valid=1 AND id<=?',[b.end])[0].n);m.clock.rate=b.rate;updateModification(m,{key:'clock-end'},total);}m.clock.rate=settings['clock.rate']||m.clock.rate;
 if(settings['wage.segments']){const segments=JSON.parse(settings['wage.segments']);for(let i=0;i<segments.length;i++){const a=segments[i],end=segments[i+1]?.after??Number.MAX_SAFE_INTEGER;const rows=values(db,"SELECT json_extract(state,'$.D') AS profit FROM events WHERE valid=1 AND id>? AND id<=?",[a.after,end]);m.wages.push({after:a.after,rate:a.rate,count:rows.length,profit:money(rows.reduce((n,r)=>n+cents(r.profit),0n))});}}
 return m;
}

export function* databaseRows(db){let total=0n;const stamps=exists(db,'turnover_stamps');const query=stamps?"SELECT e.id,e.payload,e.state,t.recorded_day,t.recorded_utc,t.period_id FROM events e LEFT JOIN turnover_stamps t ON e.request_id=t.request_id WHERE e.valid=1 ORDER BY e.id":"SELECT id,payload,state,NULL AS recorded_day,NULL AS recorded_utc,'legacy' AS period_id FROM events WHERE valid=1 ORDER BY id";
 const initial=values(db,"SELECT value FROM configuration WHERE key='initial'")[0]?.value||'2000';const stmt=db.prepare(query);try{while(stmt.step()){const r=stmt.getAsObject(),p=JSON.parse(r.payload),s=JSON.parse(r.state),rawBet=typeof p.b==='number'&&Number.isFinite(p.b)?cents(p.b):0n,bet=money(rawBet<0n?0n:rawBet);total+=cents(bet);yield {number:s.S,result:s.E,bet,profit:s.D,round:s.R,funds:money(cents(initial)+cents(s.L)+cents(s.V)),history:s.L,roundProfit:s.T,diff:s.F,end:s.Y,periodId:r.period_id||'legacy',day:r.recorded_day||'',at:r.recorded_utc||'',turnover:money(total),actionId:null,seq:0};}}finally{stmt.free();}}
const yieldToUI=()=>new Promise(resolve=>setTimeout(resolve,0));
export async function windowsEntries(bytes,onProgress=()=>{}){const SQL=await sql(),db=new SQL.Database(bytes);try{const head=inspectDatabase(db);let turnover=0n,checked=0;for(const r of databaseRows(db)){turnover+=cents(r.bet);if(++checked%2500===0){onProgress(checked,head.state.S);await yieldToUI();}}onProgress(checked,head.state.S);head.turnover=money(turnover);const entries=[];for(let i=0;i<bytes.length;i+=32768)entries.push({id:uuid(),type:'source-piece',value:toBase64(bytes.subarray(i,i+32768)),at:new Date().toISOString(),day:''});entries.push({id:uuid(),type:'import-head',value:head,at:new Date().toISOString(),day:''});return entries;}finally{db.close();}}
export function baselineBytes(entries){const pieces=entries.filter(e=>e.type==='source-piece').map(e=>fromBase64(e.value));if(!pieces.length)return null;const bytes=new Uint8Array(pieces.reduce((n,p)=>n+p.length,0));let offset=0;for(const p of pieces){bytes.set(p,offset);offset+=p.length;}return bytes;}
export async function populateWindowsRows(bookId,entries,populate){const bytes=baselineBytes(entries);if(!bytes)return;const SQL=await sql(),db=new SQL.Database(bytes);try{await populate(bookId,databaseRows(db));}finally{db.close();}}
export async function exportWindows(entries,onProgress=()=>{}){
 const SQL=await sql(),base=baselineBytes(entries),template=base||new Uint8Array(await (await fetch('/windows-empty.sqlite')).arrayBuffer());const db=new SQL.Database(template);
 let h=base?inspectDatabase(db):freshHead();let skip=!!base;const trigger=values(db,"SELECT sql FROM sqlite_master WHERE name='turnover_stamp_insert'")[0]?.sql;db.run('DROP TRIGGER IF EXISTS turnover_stamp_insert');db.run('BEGIN');
 db.run('CREATE TABLE IF NOT EXISTS turnover_periods(id TEXT PRIMARY KEY,name TEXT NOT NULL,start_utc TEXT,start_day TEXT,end_utc TEXT,end_day TEXT)');
 db.run('CREATE TABLE IF NOT EXISTS turnover_stamps(request_id TEXT PRIMARY KEY,recorded_utc TEXT,recorded_day TEXT,period_id TEXT NOT NULL REFERENCES turnover_periods(id))');
 const run=(query,args=[])=>db.run(query,args);
 let nano=BigInt(values(db,'SELECT CAST(COALESCE(MAX(n),0) AS TEXT) AS n FROM (SELECT MAX(created_ns) AS n FROM virtual_sessions UNION ALL SELECT MAX(created_ns) AS n FROM virtual_entries)')[0].n);const now=BigInt(Date.now())*1000000n;if(now>nano)nano=now;
 function session(head,kind='auto'){
  if(values(db,'SELECT id FROM virtual_sessions WHERE id=?',[head.session]).length)return;
  run('INSERT INTO virtual_sessions VALUES(?,?,?,?)',[head.session,head.virtualRound,head.anchorEvent,String(++nano)]);
  run('INSERT INTO virtual_provenance VALUES(?,?,?,?)',[head.session,head.virtualRound,head.anchorEvent,kind]);
 }
 function target(head,id){session(head);const rows=values(db,"SELECT v.request_id,v.amount FROM virtual_entries v JOIN virtual_sessions s ON s.id=v.session_id WHERE s.real_round=? AND s.created_ns>=COALESCE((SELECT MAX(s2.created_ns) FROM virtual_sessions s2 JOIN virtual_provenance p ON p.session_id=s2.id WHERE s2.real_round=? AND p.kind='manual'),0) ORDER BY v.created_ns DESC",[head.virtualRound,head.virtualRound]);let existing=rows.reduce((n,r)=>n+cents(r.amount),0n),goal=cents(head.target);
  if(goal>existing){run('INSERT INTO virtual_entries VALUES(?,?,?,?)',[id,head.session,money(goal-existing),String(++nano)]);run('INSERT INTO virtual_entry_anchors VALUES(?,?)',[id,head.eventCount]);}
  else if(goal<existing){let remaining=existing-goal;for(const r of rows){if(remaining<=0n)break;const cut=remaining<cents(r.amount)?remaining:cents(r.amount);if(cut===cents(r.amount)){run('DELETE FROM virtual_entry_anchors WHERE request_id=?',[r.request_id]);run('DELETE FROM virtual_entries WHERE request_id=?',[r.request_id]);}else run('UPDATE virtual_entries SET amount=? WHERE request_id=?',[money(cents(r.amount)-cut),r.request_id]);remaining-=cut;}}
 }
 try{
  if(!base){run('DELETE FROM turnover_stamps');run('DELETE FROM turnover_periods');}
  let processed=0;for(const a of entries){if(++processed%2500===0){onProgress(processed,entries.length);await yieldToUI();}if(a.type==='source-piece')continue;if(skip){if(a.type==='import-head'){h=structuredClone(a.value);skip=false;for(const p of h.periods)run('INSERT OR IGNORE INTO turnover_periods(id,name,start_utc,start_day,end_utc,end_day) VALUES(?,?,?,?,?,?)',[p.id,p.name,p.start?p.start+'T00:00:00Z':null,p.start,p.end?a.at:null,p.end]);}continue;}
   const before=h,result=apply(h,a);h=result.head;
   if(a.type==='import-head'&&!base){run('UPDATE configuration SET value=? WHERE key=?',[h.initial,'initial']);run("UPDATE virtual_metadata SET value=? WHERE key='initial_origin'",[h.originInitial]);}
   if(a.type==='period'||a.type==='import-head'||before.periods.find(p=>p.id===before.periodId)?.start!==h.periods.find(p=>p.id===h.periodId)?.start)for(const p of h.periods)run('INSERT INTO turnover_periods(id,name,start_utc,start_day,end_utc,end_day) VALUES(?,?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET name=excluded.name,start_day=excluded.start_day,end_utc=excluded.end_utc,end_day=excluded.end_day',[p.id,p.name,p.start?p.start+'T00:00:00Z':null,p.start,p.end?a.at:null,p.end]);
   if(['record','cash','raw'].includes(a.type)){
    const event=a.type==='raw'?a.value:a.type==='cash'?{a:null,b:null,c:0,u:Number(a.value),_rules:'20261020'}:{a:a.value.result,b:Number(a.value.bet),c:a.value.manual?1:0,_rules:'20261020',_direction:h.modification?.direction||'B'};const valid=['B','P'].includes(h.state.E);const raw=JSON.stringify(h.state);
    run('INSERT INTO events VALUES(?,?,?,?,?,?)',[h.eventCount,a.id,JSON.stringify(event),raw,h.state.S,Number(valid)]);
    if(valid){run('INSERT INTO turnover_stamps VALUES(?,?,?,?)',[a.id,a.at,a.day||null,h.periodId]);if(h.state.S%2500===0)run('INSERT INTO batches VALUES(?,?,?,?,?)',[h.state.S/2500,h.state.S-2499,h.state.S,h.eventCount,raw]);}
   }
   session(h,a.type==='virtual-reset'?'manual':'auto');
   if(['virtual','target'].includes(a.type)||(a.type==='record'&&before.virtualRound===h.virtualRound&&cents(before.target)!==cents(h.target)))target(h,a.id);
   if(a.type==='tiers')for(const side of ['current','history'])h.tiers[side].forEach((v,i)=>run('UPDATE configuration SET value=? WHERE key=?',[v,side+'.tier'+(i+1)]));
   if(a.type==='initial')run("UPDATE configuration SET value=? WHERE key='initial'",[h.initial]);
  }
  if(h.modification){run('CREATE TABLE IF NOT EXISTS mobile_modification_head(id INTEGER PRIMARY KEY,data TEXT NOT NULL)');run('INSERT OR REPLACE INTO mobile_modification_head VALUES(1,?)',[JSON.stringify(h.modification)]);run('CREATE TABLE IF NOT EXISTS modification_settings(key TEXT PRIMARY KEY,value TEXT NOT NULL)');for(const [key,value] of Object.entries({'direction':h.modification.direction,'current.goal':h.modification.goals.current,'history.goal':h.modification.goals.history,'clock.rate':h.modification.clock.rate,'clock.boundaries':JSON.stringify(h.modification.clock.ended.map(r=>({end:values(db,'SELECT MAX(id) AS id FROM events WHERE global_count<=?',[r.end])[0].id,rate:r.rate}))), 'wage.segments':JSON.stringify(h.modification.wages.map(r=>({after:values(db,'SELECT COALESCE(MAX(id),0) AS id FROM events WHERE global_count<=?',[r.after])[0].id,rate:r.rate}))),discipline:h.modification.discipline||''}))run('INSERT OR REPLACE INTO modification_settings VALUES(?,?)',[key,value]);}
  if(h.twenty)run("INSERT INTO configuration(key,value) VALUES('mobile_twenty_plan',?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",[JSON.stringify(h.twenty)]);else run("DELETE FROM configuration WHERE key='mobile_twenty_plan'");
  if(trigger)run(trigger);db.run('COMMIT');onProgress(entries.length,entries.length);const bytes=db.export();const manifest={format:'zdb-sqlite-backup',version:1,database_sha256:await digestBytes(bytes),database_size:bytes.length,schema_version:3};return zipSync({'database.sqlite':bytes,'manifest.json':strToU8(JSON.stringify(manifest))});
 }catch(error){try{db.run('ROLLBACK');}catch{}throw error;}finally{db.close();}
}
