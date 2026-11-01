'use client';
import ModificationPanel from './modification-panel';
import DesktopAssets from './desktop28-assets';
import Desktop34Menu from './desktop34-menu';
import {virtualBreakdown} from '../lib/modification-one.mjs';
import {NAME,DIRECTION,BRAND,ACTIVE_KEY} from '../lib/edition.mjs';
import {actualResult,visibleResult,resultDescription} from '../lib/result-symbols.mjs';
import {selectedInterval} from '../lib/selected-interval.mjs';
import {useEffect,useRef,useState} from 'react';
import {BookOpen,BarChart3,History,Wallet,ChevronDown,Plus,ArrowDownToLine,ArrowUpFromLine,CloudCheck,CloudUpload,ShieldCheck,Settings2,X,ArrowRight,RotateCcw,Check,LoaderCircle,Smartphone,MoreHorizontal} from 'lucide-react';
import {createSharedClient} from '../lib/shared-client.mjs';
import * as store from '../lib/store.mjs';
import {APP_VERSION,checkAppUpdate,reloadUrl} from '../lib/app-update.mjs';
import HistoryCharts from './history-charts';
import {planAdvice,simulatePlan} from '../lib/twenty-plan.mjs';
import {money,cents,virtualView,interval,preview,apply,freshHead} from '../lib/engine.mjs';
import {windowsEntries,unpackWindows,populateWindowsRows,exportWindows} from '../lib/sqlite-bridge.mjs';

import {copyLocalBook} from '../lib/local-copy.mjs';
import {auditBook} from '../lib/audit.mjs';
import {storageStatus} from '../lib/storage-status.mjs';
import {exportStreamBackup,readStreamBackup,importStreamBackup} from '../lib/stream-backup.mjs';

type Book=any;type Modal={kind:string,title:string,value?:any};
const fmt=(value:any)=>{try{return Number(value).toLocaleString('zh-CN',{minimumFractionDigits:2,maximumFractionDigits:2});}catch{return String(value);}};
const localDay=()=>{const d=new Date();return `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`;};
function download(data:any,name:string,type='application/json'){const blob=new Blob([data],{type});const url=URL.createObjectURL(blob);const a=document.createElement('a');a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),5000);}

export default function Home(){
 const [book,setBook]=useState<Book>(null),[list,setList]=useState<Book[]>([]),[rows,setRows]=useState<any[]>([]),[daily,setDaily]=useState<any[]>([]);
 const [tab,setTab]=useState('record'),[bet,setBet]=useState('15'),[direction,setDirection]=useState(DIRECTION==='P'?'闲':'庄'),[manual,setManual]=useState(false),[goal,setGoal]=useState('');
 useEffect(()=>{const update=(e:any)=>setBet(e.detail);window.addEventListener('81858-starting-stake',update);return()=>window.removeEventListener('81858-starting-stake',update);},[]);
 const [busy,setBusy]=useState(false),[loading,setLoading]=useState(true),[notice,setNotice]=useState(''),[error,setError]=useState(''),[sync,setSync]=useState('正在检查本机存储'),[page,setPage]=useState(0);
 const [modal,setModal]=useState<Modal|null>(null),[value,setValue]=useState(''),[name,setName]=useState(''),[extra,setExtra]=useState('2000'),[replace,setReplace]=useState(false),[ack,setAck]=useState(false);
 const [period,setPeriod]=useState('active'),[start,setStart]=useState(''),[end,setEnd]=useState(''),[cloud,setCloud]=useState<any[]>([]),[capacity,setCapacity]=useState('');
 const [rangeStartNumber,setRangeStartNumber]=useState<number|null>(null),
       [rangeEndNumber,setRangeEndNumber]=useState<number|null>(null),
       [rangeReport,setRangeReport]=useState<any>(null);
 const roundScroll=useRef<HTMLDivElement>(null);
 function chooseRangeNumber(number:number){
   if(rangeStartNumber===null||rangeEndNumber!==null){setRangeStartNumber(number);setRangeEndNumber(null);}
   else setRangeEndNumber(number);
   setRangeReport(null);
 }
 async function calculateTouchedRange(){
   if(!book||rangeStartNumber===null||rangeEndNumber===null)return;
   const low=Math.min(rangeStartNumber,rangeEndNumber),high=Math.max(rangeStartNumber,rangeEndNumber);
   const chosen:any[]=[];
   for(let first=low;first<=high;first+=500){
     const part=await store.ascendingRows(book.id,first,Math.min(500,high-first+1));
     chosen.push(...part.filter((r:any)=>r.number>=low&&r.number<=high));
     if(!part.length)break;
   }
   setRangeReport(selectedInterval(chosen));
 }
 async function manualMoneyClose(){
   if(!book||busy)return;
   const c=book.head.modification?.current;
   if(!c||c.count<=(c.moneyStart??0)){setError('当前资金回合没有新口，不能重复结束');return;}
   const unrecovered=Math.max(0,Number(c.moneyTarget)-Number(c.moneyReal));
   if(!window.confirm('手动结束第'+c.moneyNumber+'资金回合？\n已开'+(c.count-(c.moneyStart??0))+'口；最大动用资产 '+c.moneyPeak+'；真实净盈亏 '+c.moneyReal+'；未追回目标 '+unrecovered.toFixed(2)+'。\n仅结算资金回合，保留真实余额、B/P记录及旧回合历史。'))return;
   await run('money-close',null);
 }

 useEffect(()=>{if(tab==='record'&&roundScroll.current)roundScroll.current.scrollTop=roundScroll.current.scrollHeight;},[rows,tab]);
 const [cloudReady,setCloudReady]=useState(false),[syncAccount,setSyncAccount]=useState(''),[pendingConflict,setPendingConflict]=useState(false);
 const sharedClient=useRef<any>(null),pageRef=useRef(0),busyRef=useRef(false);pageRef.current=page;busyRef.current=busy;
 function client(){if(!sharedClient.current)sharedClient.current=createSharedClient({baseline:async(id?:string)=>populateWindowsRows(id,await store.baselineJournal(id),store.populateBaseline),progress:(a?:number,b?:number)=>setSync(`正在同步共同账本 ${a}/${b}`)});return sharedClient.current;}
 const [availableUpdate,setAvailableUpdate]=useState<string|null>(null);
 const [editResult,setEditResult]=useState('B');
 const [planEnabled,setPlanEnabled]=useState(true);

 const [audit,setAudit]=useState<any>(null);
 const [preparedBackup,setPreparedBackup]=useState<{blob:Blob,name:string}|null>(null);
 const [offline,setOffline]=useState('离线资源待准备');
 const [tiers,setTiers]=useState<any>({current:['30','100','200','300'],history:['30','100','200','300']});
 const selected=useRef<Book>(null),syncing=useRef(new Set<string>()),fileRef=useRef<HTMLInputElement>(null),importRef=useRef<any>(null),channel=useRef<BroadcastChannel|null>(null),viewRequest=useRef(0);
 async function refresh(id?:string,p=0){
  const token=++viewRequest.current,books=await store.books();if(token!==viewRequest.current)return;
  const wanted=id||selected.current?.id||localStorage.getItem(ACTIVE_KEY),chosen=books.find((b:any)=>b.id===wanted&&b.status==='active')?.id||books.find((b:any)=>b.status==='active')?.id;
  if(!chosen)return;const b=await store.getBook(chosen);if(!b||token!==viewRequest.current)return;
  const [nextRows,nextDaily]=await Promise.all([store.rowPage(b.id,p),store.dailyRows(b.id)]);if(token!==viewRequest.current)return;
  if(selected.current?.id!==b.id){setSync('本机已保存 · 正在检查云端备份');setPeriod('active');setGoal('');setManual(false);}
  selected.current=b;setBook(b);setList(books);localStorage.setItem(ACTIVE_KEY,b.id);setRows(nextRows);setDaily(nextDaily);setPage(p);return b;
 }
 async function chooseBook(id:string){if(busy)return;setBusy(true);try{const b=await store.getBook(id),stamp=client().snapshot();if(!cloudReady||!stamp)throw Error('请先联网完成同步');const chosen=b.sharedId===stamp.bookId?(await client().sync(id)).book:await client().publish(id,stamp);await refresh(chosen.id);setSync('共同账本已同步');}catch(e:any){setError(e.message);}finally{setBusy(false);}}
 function navigateTab(next:string){setTab(next);if((next==='record'||next==='history')&&selected.current)void refresh(selected.current.id);}
 async function syncBook(id?:string){
  if(syncing.current.has('shared'))return;syncing.current.add('shared');
  try{const result=await client().sync(id);if(result.changed||selected.current?.id!==result.book.id)await refresh(result.book.id,selected.current?.id===result.book.id?pageRef.current:0);setSyncAccount(result.account.email);setCloudReady(true);setPendingConflict(false);setSync('共同账本已同步');}
  catch(e:any){setCloudReady(false);if(client().account()?.email)setSyncAccount(client().account().email);setPendingConflict(e.code==='PENDING_BOOK_CHANGED');setSync(e.message||'同步暂未完成，本机记录保留');}
  finally{syncing.current.delete('shared');}
 }
 useEffect(()=>{const check=()=>{if(document.visibilityState!=='hidden'&&!busyRef.current)void syncBook(selected.current?.id);};const disconnected=()=>{setCloudReady(false);setSync('离线，只读；联网后自动同步');};const timer=setInterval(check,2000);window.addEventListener('focus',check);window.addEventListener('online',check);window.addEventListener('offline',disconnected);document.addEventListener('visibilitychange',check);return()=>{clearInterval(timer);window.removeEventListener('focus',check);window.removeEventListener('online',check);window.removeEventListener('offline',disconnected);document.removeEventListener('visibilitychange',check);};},[]);
 useEffect(()=>{let alive=true;
  async function prepareOffline(){
   if(!('serviceWorker' in navigator)||process.env.NODE_ENV!=='production')return;
   try{
    const registration=await navigator.serviceWorker.register('/sw.js');await navigator.serviceWorker.ready;
    let worker=registration.installing||registration.waiting||registration.active;
    if(!worker)return;
    if(worker.state!=='activated')await new Promise<void>((resolve,reject)=>{const candidate=worker!;const timer=setTimeout(()=>{candidate.removeEventListener('statechange',changed);reject(Error('离线资源待重试'));},15000);function changed(){if(candidate.state==='activated'||candidate.state==='redundant'){clearTimeout(timer);candidate.removeEventListener('statechange',changed);resolve();}}candidate.addEventListener('statechange',changed);changed();});
    worker=registration.active;if(!worker)return;
    const port=new MessageChannel(),timeout=setTimeout(()=>{port.port1.close();if(alive)setOffline('离线资源待重试');},30000);
    port.port1.onmessage=e=>{clearTimeout(timeout);port.port1.close();if(alive)setOffline(e.data.ready?'离线资源已准备':'离线资源待重试');};
    worker.postMessage({type:'PREPARE_OFFLINE',urls:performance.getEntriesByType('resource').map(r=>r.name)},[port.port2]);
   }catch{if(alive)setOffline('离线资源待重试');}
  }
  void prepareOffline();(async()=>{try{await store.ensureActiveBook();await refresh();void storageStatus(navigator.storage).then(text=>{if(alive)setCapacity(text);});if(alive){setLoading(false);if(selected.current)void syncBook(selected.current.id);}}catch(e:any){setError('无法打开本机存储：'+e.message);setLoading(false);}})();
  const online=()=>{void prepareOffline();if(selected.current)void syncBook(selected.current.id);};window.addEventListener('online',online);
  if('BroadcastChannel'in window){channel.current=new BroadcastChannel('81858-books');channel.current.onmessage=()=>refresh();}
  return()=>{alive=false;window.removeEventListener('online',online);channel.current?.close();};
 },[]);
 useEffect(()=>{let alive=true,checking=false;
  const check=async()=>{if(checking||document.visibilityState==='hidden'||!navigator.onLine)return;checking=true;try{const version=await checkAppUpdate();if(alive)setAvailableUpdate(version);}catch{}finally{checking=false;}};
  const foreground=()=>{void check();};void check();window.addEventListener('focus',foreground);window.addEventListener('online',foreground);document.addEventListener('visibilitychange',foreground);const timer=setInterval(foreground,60000);
  return()=>{alive=false;clearInterval(timer);window.removeEventListener('focus',foreground);window.removeEventListener('online',foreground);document.removeEventListener('visibilitychange',foreground);};
 },[]);
 async function reloadApp(){if(busy)return;setBusy(true);setError('');try{if('serviceWorker'in navigator){const registration=await navigator.serviceWorker.getRegistration();if(registration)await Promise.race([registration.update().catch(()=>{}),new Promise(resolve=>setTimeout(resolve,3000))]);}window.location.replace(reloadUrl(window.location.href,availableUpdate||APP_VERSION));}catch{setBusy(false);setError('刷新未完成，请重试');}}
 function announce(text:string){setNotice(text);setTimeout(()=>setNotice(''),4500);}
 async function run(type:string,v:any){if(busy||!book)return;setBusy(true);setError('');try{if(!cloudReady)throw Error('请先联网完成共同账本同步，再登记');const b=await client().mutate(store.action(type,v));try{await refresh(b.id);channel.current?.postMessage({book:b.id});}catch{setError('操作已保存，但界面读取失败。请重新打开核对，不要重复登记。');}setManual(false);setCloudReady(true);setSync('共同账本已同步');return b;}catch(e:any){setError(e.message||'保存未完成，请重试');setCloudReady(false);void syncBook(selected.current?.id);}finally{setBusy(false);}}
 function invokeDesktop34(key:string){
   // The exact desktop labels open the corresponding existing mobile action.
   if(['goal','distribution','average','dynamic','statistics','interval','capital','returns','clock','wage'].includes(key)){
     setModal(null);setTab('record');
     setTimeout(()=>window.dispatchEvent(new CustomEvent('81858-open-mod-details')) ,0);
     if(key==='interval')announce('在B/P记录中点第一口、最后一口，点击查看区间输赢');
     return;
   }
   if(key==='virtual'){open('virtual','手动虚拟追加','');return;}
   if(key==='zero'){open('target','手动追加归零（自动分档保留）','0');return;}
   if(key==='reset'){open('reset','重新做盘（仅虚拟）');return;}
   if(key==='next_round'){setManual(true);setModal(null);announce('下一口将重开庄闲口数回合，不改变资金回合');return;}
   if(key==='tie'){setModal(null);void run('record',{result:'T',bet:'0',manual:false});return;}
   if(key==='tiers'){open('tiers','左右独立四档注码区间');return;}
   if(key==='cash'){open('cash','资金存取');return;}
   if(key==='initial'){open('initial','初始账户资产',book?.head.initial);return;}
   if(key==='preview'){setModal(null);setTab('record');announce('下注数字及假赢／假输预览在上方功能区');return;}
   if(['rounds','overview','correct','edit'].includes(key)){setModal(null);setTab('history');return;}
   if(key==='delete'){setModal(null);setTab('history');setError('任意选中记录删除尚未完成跨设备一致性验收；请不要把撤销最近一口当成删除选中记录。');return;}
   if(key==='turnover'){setModal(null);setTab('turnover');return;}
   if(key==='charts'){open('charts','历史资金与统计曲线');return;}
   if(key==='undo'){open('undo','撤销最近一口');return;}
   if(['import_auto','import_file'].includes(key)){setModal(null);fileRef.current?.click();return;}
   if(['backup','export'].includes(key)){setModal(null);void exportFile(false);return;}
   if(key==='restore'){setModal(null);setTab('books');return;}
   if(key==='check'){setModal(null);void checkBook();return;}
   if(key==='retry'){setModal(null);if(book)void syncBook(book.id);return;}
   setError('当前移动版尚不能安全执行该操作，请保留原账本。');
 }
 function closeModal(){if(modal?.kind==='import'){importRef.current=null;setSync('本机记录已保留');}setModal(null);}
 function open(kind:string,title:string,v:any=''){setError('');setModal({kind,title});setValue(String(v));setName('');setReplace(false);setAck(false);if(kind==='tiers')setTiers(structuredClone(book.head.tiers));if(kind==='twenty-plan')setPlanEnabled(book.head.twenty?.enabled??true);}
 async function confirmModal(){if(!modal||busy)return;const kind=modal.kind;const stamp=client().snapshot();try{if(!cloudReady||!stamp)throw Error('请先联网完成共同账本同步');
  if(kind==='new'){setBusy(true);const local=await store.createBook(name||'新账本',extra);const b=await client().publish(local.id,stamp);await refresh(b.id);setModal(null);void syncBook(b.id);return;}
  if(kind==='virtual'||kind==='target'||kind==='cash'||kind==='initial'){cents(value);if(kind==='virtual'&&cents(value)<=0n)throw Error('追加金额须大于0');if(!await run(kind,value))return;}
  if(kind==='twenty-plan'){if(!await run('twenty-plan',{enabled:planEnabled,goal:value}))return;}
  if(kind==='reset'&&!await run('virtual-reset',null))return;
  if(kind==='tiers'&&!await run('tiers',tiers))return;
  if(kind==='period'&&!await run('period',{id:store.uuid(),name:name||`第${book.head.periods.filter((p:any)=>p.id!=='legacy').length+1}期`}))return;
  if(kind==='import'){
   if(replace&&!ack)throw Error('请确认覆盖目标账本');setBusy(true);const imported=importRef.current,destination=name||imported.name||'导入账本',replaceId=replace?book.id:null;
   const progress=(a?:number,b?:number)=>setSync(`正在分段恢复 ${a}/${b}`);
   const baseline=async(id?:string)=>populateWindowsRows(id,await store.baselineJournal(id),store.populateBaseline);
   let b;
   if(imported.localId)b=await copyLocalBook(imported.localId,destination,{replaceId},progress,baseline);
   else if(imported.cloudId)b=await store.importCloudBook(imported,destination,replaceId,progress,baseline);
   else if(imported.streamFile)b=await importStreamBackup(imported.streamFile,destination,replaceId,progress,baseline);
   else b=await store.importJournal(destination,imported.entries,replaceId,progress,baseline);
   b=await client().publish(b.id,stamp);await refresh(b.id);setSync('导入完成，所有设备共用账本已更新');importRef.current=null;void syncBook(b.id);
  }
  if(kind==='undo'||kind==='edit'){
   setBusy(true);const options=kind==='edit'?{replaceId:book.id,editActionId:modal.value?.actionId,editBet:money(cents(value)),editResult:actualResult(editResult,DIRECTION)}:{replaceId:book.id,undoLastRecord:true};
   let b=await copyLocalBook(book.id,book.name,options,(a?:number,b?:number)=>setSync(`正在分段更正副本 ${a}/${b}`),async(id?:string)=>populateWindowsRows(id,await store.baselineJournal(id),store.populateBaseline));
   b=await client().publish(b.id,stamp);await refresh(b.id);void syncBook(b.id);announce('更正已同步所有设备，原账本保留为备份');
  }
  setModal(null);
 }catch(e:any){setError(e.message||'操作未完成');}finally{setBusy(false);}}
 async function exportFile(windows=false){if(busy||!book)return;setBusy(true);try{if(windows){const bytes=await exportWindows(await store.allEvents(book.id),(done?:number,total?:number)=>setSync(`正在导出 ${done}/${total}`));download(bytes,`${book.name}_电脑版完整备份.zip`,'application/zip');}else{const blob=await exportStreamBackup(book.id,(a?:number,b?:number)=>setSync(`正在分段生成备份 ${a}/${b}`));setPreparedBackup({blob,name:`${book.name}_分段完整备份.jsonl`});setSync('备份已生成，请点击保存备份文件');announce('备份已生成，请点击保存备份文件');return;}setSync('导出完成，本机记录已保留');announce('完整备份已导出');}catch(e:any){setError(e.message);}finally{setBusy(false);}}
 async function importFile(file:File){setBusy(true);setError('');try{const streamed=file.name.toLowerCase().endsWith('.jsonl');if(file.size>(streamed?2*1024*1048576:256*1048576))throw Error(streamed?'分段备份超过2GB，暂不支持导入':'旧格式文件超过256MB，请先在电脑保留备份；分段JSONL不受此限制');let data;if(streamed){data={...await readStreamBackup(file,async()=>{},(a?:number,b?:number)=>setSync(`正在校验分段备份 ${a}/${b}`)),streamFile:file};}else if(file.name.toLowerCase().endsWith('.json'))data=await store.parseBackup(await file.text());else data={name:file.name.replace(/\.[^.]+$/,''),entries:await windowsEntries(await unpackWindows(await file.arrayBuffer()),(done?:number,total?:number)=>setSync(`正在检查旧版记录 ${done}/${total}`))};importRef.current=data;setName(data.name||'导入账本');setReplace(false);setAck(false);setModal({kind:'import',title:'导入完整账本'});setSync('备份检查完成，等待确认导入');}catch(e:any){setError(e.message);}finally{setBusy(false);if(fileRef.current)fileRef.current.value='';}}
 async function checkBook(){if(busy||!book)return;setBusy(true);setError('');setAudit(null);try{const result=await auditBook(book.id,(stage?:string,n?:number,total?:number)=>setSync(`正在核对${stage} ${n}/${total}`));setAudit({...result,bookId:book.id});setSync('本机账本核对通过');announce('账本核对通过，未修改任何记录');}catch(e:any){setError(e.message||'核对未完成');setSync('本机核对未通过，请保留原备份');}finally{setBusy(false);}}
 async function prepareLocalRestore(id:string){if(busy)return;setBusy(true);try{const b=await store.getBook(id);if(!b)throw Error('备份账本不存在');importRef.current={localId:b.id,name:b.name+' · 恢复副本'};setName(importRef.current.name);setReplace(false);setAck(false);setModal({kind:'import',title:'恢复本机备份副本'});}catch(e:any){setError(e.message);}finally{setBusy(false);}}
 async function loadCloud(){try{setCloud(await store.cloudList());}catch(e:any){setError(e.message);}}
 async function restoreCloud(id:string){setBusy(true);try{const data=await store.cloudBookInfo(id);setSync('已读取云端备份信息，等待确认恢复');importRef.current=data;setName(data.name+' · 恢复副本');setReplace(false);setAck(false);setModal({kind:'import',title:'恢复云端备份'});}catch(e:any){setError(e.message);}finally{setBusy(false);}}
 const isHistory=tab==='history';
 const h=book?.head,s=h?.state,v=virtualView(h||freshHead()),current=interval(h||freshHead(),true),historical=interval(h||freshHead(),false);
 let planTable:any=null,planError='';if(modal?.kind==='twenty-plan'){try{planTable=simulatePlan(value);}catch(e:any){planError=e.message;}}
 let pre:any=null;try{if(h)pre=preview(h,bet,direction);}catch{}
 const periodId=period==='active'?h?.periodId:period;const filtered=daily.filter(r=>(period==='all'||r.period===periodId)&&(!start||(r.day&&r.day>=start))&&(!end||(r.day&&r.day<=end)));
 const dailyGrouped=filtered.reduce((a:any,r:any)=>{const day=r.day||'日期未知';a[day]=money(cents(a[day]||0)+cents(r.total));return a;},{});
 const selectedTotal=filtered.reduce((n,r)=>n+cents(r.total),0n);const dates=filtered.map(r=>r.day).filter(Boolean).sort();const first=start||dates[0],last=end||dates.at(-1);const days=first&&last?Math.max(0,Math.round((Date.parse(last+'T00:00:00Z')-Date.parse(first+'T00:00:00Z'))/86400000)+1):0;
 const tabs=[{id:'record',name:'记牌',icon:BookOpen},{id:'turnover',name:'流水',icon:BarChart3},{id:'history',name:'历史',icon:History},{id:'books',name:'账本',icon:Wallet}];
 if(loading)return <main className="loading"><span className="brandmark">B<span>P</span></span><h1>{NAME}</h1><p><LoaderCircle className="spin" size={16}/>正在打开本机账本…</p></main>;
 return <div className={(tab==='record'||isHistory)?"app-shell compact-record":"app-shell"}>
  <aside className="sidebar"><div className="side-brand"><span className="brandmark">B<span>P</span></span><div><strong>{NAME}</strong><small>移动记录 · 流水版</small></div></div><div className="side-label">工作空间</div>{tabs.map(t=><button key={t.id} className={tab===t.id?'nav-item active':'nav-item'} onClick={()=>navigateTab(t.id)}><t.icon size={19}/>{t.name}<ArrowRight size={15}/></button>)}<div className="side-note"><ShieldCheck size={21}/><strong>每本账本，独立保存</strong><p>同一个登录账号的设备自动共用当前账本。</p></div><div className="side-footer">81858 · 记录清楚，随时查阅</div></aside>
  <div className="main-wrap"><header className="topbar"><div className="mobile-brand"><span className="brandmark small">B<span>P</span></span><strong>{NAME}</strong></div><div className="breadcrumb">我的账本 <span>/</span> {tabs.find(t=>t.id===tab)?.name}</div><div className="top-actions"><span className="private-label"><ShieldCheck size={14}/>私有空间</span><button className="icon-btn" aria-label="更多功能" onClick={()=>open('tools','账本功能')}><Settings2 size={20}/></button></div></header>
  <main className="content"><section className="page-heading"><div><span className="eyebrow">{tab==='record'?'随手记录 · 自动保存':tab==='turnover'?'独立统计 · 按日期分期':tab==='history'?'完整留存 · 随时复盘':'同一账号 · 设备自动同步'}</span><h1>{tab==='record'?'记好每一口':tab==='turnover'?'流水，一目了然':tab==='history'?'每一笔都有记录':'你的独立账本'}</h1></div><button className="button secondary create-top" onClick={()=>{setExtra('2000');open('new','新建独立账本');}}><Plus size={16}/>新建账本</button></section>
   {error&&<div className="error-banner" role="alert">{error}<button aria-label="关闭提示" onClick={()=>setError('')}><X size={16}/></button></div>}
   {availableUpdate&&<div className="update-banner" role="status"><span>发现新版 {availableUpdate} · 记录保留</span><button disabled={busy} onClick={()=>void reloadApp()}>{busy?"正在保存，请稍候":"更新页面"}</button></div>}
   {notice&&<div className="toast" role="status"><Check size={16}/>{notice}</div>}
   <section className="book-strip"><div className="book-choice"><span className="book-icon"><BookOpen size={20}/></span><div><label htmlFor="book-select">当前账本</label><select id="book-select" disabled={busy} value={book?.id||''} onChange={e=>{setPeriod('active');setGoal('');void chooseBook(e.target.value);}}>{list.filter(b=>b.status==='active').map(b=><option key={b.id} value={b.id}>{b.name}</option>)}</select></div></div><button className="save-state" onClick={()=>book&&syncBook(book.id)} title="点击重试云端备份">{sync==='共同账本已同步'?<CloudCheck size={16}/>:<CloudUpload size={16}/>}<span>{sync}<small className="offline-state">{offline}</small></span></button></section>
   {book&&(tab==='record'||isHistory)&&<div className="phone-workspace">
    <section className="function-zone" aria-label={isHistory?"历史统计功能区":"当前回合功能区"}><ModificationPanel book={book} run={run} busy={busy} side={isHistory?"history":"current"}/>
     <div className="function-heading"><strong>{isHistory?"历史统计 · 全部记录":`资金回合 · 第${h.modification?.current.moneyNumber??1}回合`}</strong><button onClick={()=>navigateTab(isHistory?"record":"history")}>{isHistory?"返回当前回合":"历史统计"}</button><button onClick={()=>open('tools','更多功能')}>更多功能</button></div>
     <div className="sync-line" role="status"><span>{sync}</span><button disabled={busy} onClick={()=>void syncBook(book.id)}>同步</button></div><div className="desktop28-dashboard-columns">
      <div className="desktop28-left">
       <h3 className="desktop28-asset-caption">当前回合</h3>
       <div className="function-sheet desktop28-stats">
        <span>有效口数</span><b>{isHistory?s.S:s.G}</b>
        <span>{DIRECTION==='P'?'闲／庄':'庄／闲'}</span><b>{DIRECTION==='P'?((isHistory?s.S-s.J:s.G-s.H)+' / '+(isHistory?s.J:s.H)):((isHistory?s.J:s.H)+' / '+(isHistory?s.S-s.J:s.G-s.H))}</b>
        <span>庄闲差</span><b>{isHistory?s.K:s.F}</b>
        <span>加权平均负</span><b>{(isHistory?historical:current).average}</b>
        <span>动态下注</span><b>{(isHistory?historical:current).text}</b>
        <span>假赢／假输</span><b>{(isHistory?pre?.historyWinAverage:pre?.winAverage)??'—'} / {(isHistory?pre?.historyLoseAverage:pre?.loseAverage)??'—'}</b>
        <span>注码档位</span><button onClick={()=>open('tiers','左右独立注码档位')}>{h.tiers[isHistory?'history':'current'].join('/')}</button>
        <span>账户胜率</span><b>{(isHistory?s.S:s.G)?((DIRECTION==='P'?(isHistory?s.S-s.J:s.G-s.H):(isHistory?s.J:s.H))/(isHistory?s.S:s.G)*100).toFixed(2)+'%':'—'}</b>
       </div>
      </div>
      <DesktopAssets head={h} onMoneyClose={()=>void manualMoneyClose()} onQuickVirtual={()=>open('virtual','手动虚拟追加','')} busy={busy||!cloudReady}/>
     </div>
     {!h.modification&&!isHistory&&h.twenty?.enabled&&<div className="plan-status"><span>目标 {fmt(h.twenty.goal)} · 本口待追加 {fmt(planAdvice(h)!.addition)} · 上限 {fmt(planAdvice(h)!.cap)}</span><button disabled={busy} onClick={()=>setBet(planAdvice(h)!.stake)}>采用参考注额</button></div>}
     <div className="compact-entry desktop28-bp-keyboard"><label htmlFor="bet">注额</label><input id="bet" inputMode="decimal" value={bet} onChange={e=>setBet(e.target.value)} aria-label="本口实际注额"/><select aria-label="预览方向" value={direction} onChange={e=>setDirection(e.target.value)}><option>庄</option><option>闲</option></select><button className="record-b" disabled={busy||!cloudReady} onClick={()=>run('record',{result:'B',bet,manual})}>{DIRECTION==='P'?'记录赢 B':'记录庄 B'}</button><button className="record-p" disabled={busy||!cloudReady} onClick={()=>run('record',{result:'P',bet,manual})}>{DIRECTION==='P'?'记录输 P':'记录闲 P'}</button></div>
     <div className="desktop28-stake-controls" aria-label="常用注码键盘">
       {['0.1','15','20','50','100'].map(amount=><button key={amount} className="small-stake-btn" type="button" onClick={()=>setBet(amount)}>{amount}</button>)}
       {h.tiers.current.slice(0,4).map((amount:string,i:number)=><button key={i} type="button" className="small-stake-btn" onClick={()=>setBet(amount)}>档{i+1} {amount}</button>)}
      </div>
     <div className="compact-options"><label><input type="checkbox" checked={manual} onChange={e=>setManual(e.target.checked)}/>下一口重开</label><button onClick={()=>open('target','修改虚拟追加总额',h.target)}>修改追加</button><button onClick={()=>open('undo','撤销最近一口')}>撤销</button><button onClick={()=>isHistory?open('charts','历史统计与完整曲线'):navigateTab('history')}>{isHistory?'历史曲线':'历史 / 曲线'}</button></div>
    </section>
    <section className="mobile-range-tools" aria-label="B/P触控区间统计">
      <div><strong>区间统计</strong><small>点第一口，再点最后一口；手机触控代替电脑版鼠标右键</small></div>
      <span>{rangeStartNumber===null?'请选择首口':('首口：'+rangeStartNumber)}　{rangeEndNumber===null?'请选择末口':('末口：'+rangeEndNumber)}</span>
      <button disabled={rangeStartNumber===null||rangeEndNumber===null||busy}
        onClick={()=>void calculateTouchedRange().catch((e:any)=>setError(e.message))}>查看选中区间输赢</button>
      <button onClick={()=>{setRangeStartNumber(null);setRangeEndNumber(null);setRangeReport(null);}}>清除选择</button>
      {rangeReport&&<div role="status" className="mobile-range-result">
        <strong>第{rangeReport.first}—{rangeReport.last}口｜实际{rangeReport.count}口</strong>
        {rangeReport.nonContiguous&&<span>含非连续选择，仅统计找到的有效记录</span>}
        <span>真实净盈亏：{rangeReport.profit}</span>
        <span>盈利{rangeReport.winCount}口，合计{rangeReport.winTotal}，平均每赢一口{rangeReport.winAverage??'—'}</span>
        <span>亏损{rangeReport.lossCount}口，合计{rangeReport.lossTotal}，平均每输一口{rangeReport.lossAverage??'—'}</span>
        <span>全部选中每口平均净盈亏：{rangeReport.mean}</span>
      </div>}
    </section>
    {isHistory?<section className="round-record-zone" aria-label="全部历史B/P记录"><div className="round-record-heading"><strong>历史 B/P 记录</strong><span>累计 {s.S.toLocaleString()} 口 · 最新在前</span></div><div className="round-record-scroll"><RecordTable rows={rows} onPick={chooseRangeNumber} first={rangeStartNumber} last={rangeEndNumber} onEdit={r=>{setModal({kind:'edit',title:'修改第'+r.number+'口记录',value:r});setValue(r.bet);setEditResult(visibleResult(r.result,DIRECTION));}}/></div><div className="round-pagination"><button disabled={page===0||busy} onClick={()=>refresh(book.id,page-1)}>较新100口</button><span>第{page+1}页</span><button disabled={(page+1)*100>=s.S||busy} onClick={()=>refresh(book.id,page+1)}>更早100口</button></div></section>:<section className="round-record-zone" aria-label="当前回合B/P记录">
     <div className="round-record-heading"><strong>本回合 B/P 记录</strong><span>共 {s.G} 口 · 最新在下</span></div>
     <div className="round-record-scroll" ref={roundScroll}><table className="round-record-table"><thead><tr><th>本口</th><th>开B/P</th><th>押注金额</th><th>本口输赢</th><th>庄闲差</th><th>修改</th></tr></thead><tbody>{rows.filter(r=>r.number>s.S-s.G).slice().reverse().map(r=><tr key={r.number} role="button" tabIndex={0} onClick={()=>chooseRangeNumber(r.number)} className={rangeStartNumber!==null&&rangeEndNumber!==null&&r.number>=Math.min(rangeStartNumber,rangeEndNumber)&&r.number<=Math.max(rangeStartNumber,rangeEndNumber)?'range-selected':''}><td>{r.number-(s.S-s.G)}</td><td className={visibleResult(r.result,DIRECTION)==='B'?'bp-red':'bp-blue'}>{visibleResult(r.result,DIRECTION)}</td><td>{fmt(r.bet)}</td><td className={Number(r.profit)<0?'loss':'gain'}>{fmt(r.profit)}</td><td>{r.diff}</td><td><button aria-label={'修改第'+r.number+'口'} onClick={e=>{e.stopPropagation();setModal({kind:'edit',title:'修改第'+r.number+'口记录',value:r});setValue(r.bet);setEditResult(visibleResult(r.result,DIRECTION));}}>···</button></td></tr>)}{Array.from({length:Math.max(3,14-Math.min(s.G,100))},(_,i)=><tr className="blank-record" key={'blank'+i}><td> </td><td> </td><td> </td><td> </td><td> </td><td> </td></tr>)}</tbody></table>{s.G===0&&<p className="round-empty">当前回合还没有记录，点上方 B / P 登记。</p>}</div>
     {s.G>100&&<div className="round-pagination"><button disabled={(page+1)*100>=s.G||busy} onClick={()=>refresh(book.id,page+1)}>更早100口</button><span>第{page+1}页</span><button disabled={page===0||busy} onClick={()=>refresh(book.id,page-1)}>较新100口</button></div>}
    </section>}
   </div>}
   {book&&tab==='turnover'&&<><div className="stats-grid"><Metric label="所选范围流水" value={money(selectedTotal)} unit="元"/><Metric label="历史总流水" value={h.turnover} unit="元"/><Metric label="日期跨度（含首尾）" value={days} unit="天"/></div><section className="card"><div className="card-title"><h2>流水查询</h2><button className="button secondary" onClick={()=>{open('period','结束本期，开始新一期');setName('');}}>结束本期 <ArrowRight size={14}/></button></div><div className="filters"><label>流水期<select value={period} onChange={e=>setPeriod(e.target.value)}><option value="active">当前期 · {h.period}</option><option value="all">全部流水</option>{h.periods.map((p:any)=><option value={p.id} key={p.id}>{p.name}{p.end?'（已结束）':''}</option>)}</select></label><label>开始日期<input type="date" value={start} onChange={e=>setStart(e.target.value)}/></label><label>结束日期<input type="date" value={end} onChange={e=>setEnd(e.target.value)}/></label><button className="text-button" onClick={()=>{setStart('');setEnd('');setPeriod('active');}}>重置筛选</button></div>{start&&end&&start>end&&<p className="loss">开始日期不能晚于结束日期</p>}<div className="table-wrap"><table><thead><tr><th>日期</th><th className="right">当天流水</th></tr></thead><tbody>{Object.entries(dailyGrouped).sort(([a],[b])=>b.localeCompare(a)).map(([day,total])=><tr key={day}><td>{day}</td><td className="right amount">{fmt(total)} 元</td></tr>)}</tbody></table>{!filtered.length&&<Empty text="这个范围还没有流水记录"/>}</div><div className="table-footer"><span>只累计实际记录注额；虚拟追加不计入</span><button className="text-button" onClick={()=>download('\ufeff日期,流水\n'+Object.entries(dailyGrouped).map(([day,total])=>day+','+total).join('\n'),book.name+'_每日流水.csv','text/csv;charset=utf-8')}>导出每日流水 <ArrowDownToLine size={14}/></button></div></section><section className="card"><div className="card-title"><h2>历史分期</h2><span className="subtle">分期独立于牌局与资金</span></div><div className="table-wrap"><table><thead><tr><th>流水期</th><th>起止日期</th><th className="right">本期流水</th><th>状态</th></tr></thead><tbody>{h.periods.map((p:any)=>{const sum=daily.filter(d=>d.period===p.id).reduce((n,r)=>n+cents(r.total),0n);return <tr key={p.id}><td>{p.name}</td><td>{p.start||'日期未知'}<span className="muted"> 至 </span>{p.end||'现在'}</td><td className="right amount">{fmt(money(sum))}</td><td><span className={p.end?'status-tag':'status-tag live'}>{p.end?'已结束':'进行中'}</span></td></tr>;})}</tbody></table></div></section><p className="fineprint">0.1记录按0.1计流水。无日期的旧记录保留总额，在日期筛选中不计入。</p></>}
   {book&&tab==='books'&&<><section className="card"><div className="card-title"><h2>本机独立账本</h2><button className="button" onClick={()=>{open('new','新建独立账本');setExtra('2000');}}><Plus size={15}/>新建</button></div><p className="muted">所有设备共用当前账本。切换或新建后，其他设备也会自动切换；原来的本机账本保留。</p><div className="book-list">{list.map(b=><div className="book-row" key={b.id}><span className="book-icon"><BookOpen size={20}/></span><div><strong>{b.name}</strong><small>{b.head.state.S.toLocaleString()}口 · {b.status==='archived'?'覆盖前保留的备份账本':'本机独立账本'}</small></div>{b.id===book.id?<span className="status-tag live">使用中</span>:<button className="button secondary" onClick={()=>{if(b.status==='archived'){void prepareLocalRestore(b.id);}else{void chooseBook(b.id);setTab('record');}}}>打开</button>}</div>)}</div></section><section className="card"><div className="card-title"><h2>本机账本核对</h2><button className="button secondary" disabled={busy} onClick={checkBook}>检查当前账本</button></div><p className="muted">逐段检查保存的操作、口数、收益扣佣和日期流水，只检查，不修改。</p>{audit&&audit.bookId===book.id&&<div className="audit-result"><strong>已核对 {audit.count.toLocaleString()} 口</strong><span>总流水 {fmt(audit.turnover)} 元 · 真实盈亏 {fmt(audit.profit)} 元</span>{audit.checks.map((label:string)=><span key={label}><Check size={13}/>{label}</span>)}<small>{audit.seq===book.seq?'当前记录核对通过':'检查后有新增记录，可再次核对'}</small></div>}</section><section className="card"><div className="card-title"><h2>完整备份与迁移</h2><ShieldCheck size={20}/></div><div className="transfer-grid"><button onClick={()=>exportFile(false)} disabled={busy}><ArrowDownToLine/><strong>导出手机完整备份</strong><span>包含账本、日期和流水分期</span></button><button onClick={()=>fileRef.current?.click()} disabled={busy}><ArrowUpFromLine/><strong>导入完整备份</strong><span>支持手机版JSONL / JSON、电脑版ZIP / SQLite</span></button><button onClick={()=>exportFile(true)} disabled={busy}><Smartphone/><strong>导出电脑版完整备份</strong><span>在新版Windows中选择文件导入</span></button></div>{preparedBackup&&<div className="prepared-backup"><p><strong>{preparedBackup.name}</strong><br/>备份已生成，请保存到手机“文件”中。此后新增的记录，需要重新导出。</p><button className="button" onClick={()=>{download(preparedBackup.blob,preparedBackup.name,'application/x-ndjson');announce('已请求保存，请在浏览器确认文件位置');}}>保存备份文件</button><button className="text-button" onClick={()=>setPreparedBackup(null)}>清除待保存文件</button></div>}<p className="fineprint">导入默认另存一本。选择覆盖时，原账本会先完整保留为备份账本。</p></section><section className="card"><div className="card-title"><h2>私有云端备份</h2><button className="text-button" onClick={loadCloud}>查看备份 <CloudCheck size={16}/></button></div><p className="muted">当前共同账本自动同步到同一账号的设备；下列旧备份仍保留，可恢复为新的共同账本。</p>{cloud.map(c=><div className="book-row" key={c.id}><CloudCheck size={21}/><div><strong>{c.name}</strong><small>{c.seq}条保存操作 · {String(c.updated).slice(0,10)}</small></div><button className="button secondary" disabled={busy} onClick={()=>restoreCloud(c.id)}>恢复副本</button></div>)}<a href="/signin-with-chatgpt?return_to=/" target="_top" className="text-button">登录 ChatGPT 后使用私有备份 <ArrowRight size={14}/></a></section><p className="fineprint">{capacity}。容量以300万口为开发目标，iPhone与安卓大容量、离线和长期保存仍需实机验证。请定期导出完整备份。</p></>}
   <footer className="page-footer"><span><ShieldCheck size={13}/>同一账号 · 共同账本自动同步</span><span>81858 手机版 · 不自动下注</span></footer>
  </main></div>
  <nav className="mobile-nav" aria-label="主导航">{tabs.map(t=><button key={t.id} className={tab===t.id?'selected':''} onClick={()=>navigateTab(t.id)}><t.icon size={21}/><span>{t.name}</span></button>)}</nav>
  <input ref={fileRef} type="file" hidden accept=".jsonl,.json,.zip,.sqlite,.db" onChange={e=>{const f=e.target.files?.[0];if(f)void importFile(f);}}/>
  {modal&&<div className="modal-backdrop" onMouseDown={e=>{if(e.target===e.currentTarget&&!busy)closeModal();}}><section className="modal" role="dialog" aria-modal="true" aria-label={modal.title}><div className="modal-heading"><h2>{modal.title}</h2><button className="icon-btn" aria-label="关闭" disabled={busy} onClick={closeModal}><X size={20}/></button></div>
   {error&&<p className="error-banner" role="alert">{error}</p>}{!['tools','charts','capacity'].includes(modal.kind)&&<p className="fineprint">此操作会更新同一账号所有设备的共同账本。</p>}
   {modal.kind==='charts'?<><HistoryCharts book={book}/><div className="modal-actions"><button className="button" onClick={closeModal}>关闭</button></div></>:modal.kind==='capacity'?<><p className="muted">当前账本：{book.name}（累计历史，包含已导入记录）</p><div className="stats-grid">{[["已记录",s.S],["开发容量目标",3000000],["距目标还差",Math.max(0,3000000-s.S)]].map(([label,count])=><div className="metric" key={label}><span>{label}</span><strong>{Number(count).toLocaleString()} 口</strong></div>)}</div><p>已记录 {s.S.toLocaleString()} / 3,000,000 口 · {(s.S/3000000*100).toFixed(4)}%</p><progress aria-label="记录口数占300万目标进度" value={Math.min(s.S,3000000)} max={3000000} style={{width:'100%'}}/><p className="muted">按每2,500口一批计，已完成 {Math.floor(s.S/2500).toLocaleString()} 批，当前批已记录 {(s.S%2500).toLocaleString()} 口。回合重开不清除历史累计。</p><p className="fineprint">300万口是开发目标，并非本手机已验证的可用上限；实际容量受设备可用存储影响。此处按当前账本统计，不重复累计备份副本。</p><div className="modal-actions"><button className="button" onClick={closeModal}>关闭</button></div></>:modal.kind==='tools'?<div className="tool-list"><Desktop34Menu busy={busy} onInvoke={invokeDesktop34}/><p className="fineprint"><strong>{BRAND} 手机版最新资金回合版</strong>｜{resultDescription(DIRECTION)}｜虚拟资产仅供参考：{fmt(v.assets)}｜主界面显示本资金回合最大动用资产。</p><a className="text-button" href="/signin-with-chatgpt?return_to=/" target="_top">登录／切换同步账号</a><p className="fineprint">同步账号：{syncAccount||'尚未连接'}。所有设备须登录同一个账号；联网后约2秒同步。离线可查看，暂不新增。</p>{pendingConflict&&<button disabled={busy} onClick={async()=>{setBusy(true);try{const b=await client().retryPendingInCurrent();await refresh(b.id);setPendingConflict(false);setCloudReady(true);}catch(e:any){setError(e.message);}finally{setBusy(false);}}}>将待确认操作登记到当前共同账本</button>}<button disabled={busy} onClick={()=>void reloadApp()}>刷新页面<RotateCcw size={16}/></button><p className="fineprint">当前版本 {APP_VERSION}。重新载入页面，保留本机已保存的记录；不会主动退出账号。</p><button onClick={()=>open('capacity','记录容量／进度')}>记录容量／进度<BarChart3 size={16}/></button><button onClick={()=>{setModal(null);navigateTab('history');}}>历史统计与曲线<History size={16}/></button><button onClick={()=>{setModal(null);navigateTab('turnover');}}>流水查询<BarChart3 size={16}/></button><button onClick={()=>{setExtra('2000');open('new','新建独立账本');}}>新建账本<Plus size={16}/></button>{[['virtual','追加虚拟利润'],['target','修改虚拟追加总额'],['cash','资金存取'],['initial','修改初始资金'],['reset','重新做盘（仅虚拟）'],['tiers','左右独立注码档位']].map(([kind,title])=><button key={kind} onClick={()=>open(kind,title,kind==='twenty-plan'?(h.twenty?.goal||'1000'):kind==='target'?h.target:kind==='initial'?h.initial:'')}>{title}<ArrowRight size={16}/></button>)}<button onClick={()=>{setModal(null);fileRef.current?.click();}}>导入完整备份<ArrowUpFromLine size={16}/></button><button onClick={()=>{setModal(null);setTab('books');}}>备份与账本管理<ArrowRight size={16}/></button></div>:<>
   {modal.kind==='twenty-plan'&&<><label className="field-label">目标虚增利润（元）<input autoFocus inputMode="decimal" value={value} onChange={e=>setValue(e.target.value)} aria-label="二十口目标虚增利润"/></label><label className="checkbox"><input type="checkbox" checked={planEnabled} onChange={e=>setPlanEnabled(e.target.checked)}/>启用按比例自动虚增与参考下注</label><p className="fineprint">前三口平注。按闲领先差口进入对应档，同一档每回合只加一次，登记本口时与真实输赢一起保存；下表是连续输的试算。修改目标只影响后续未执行档位，已登记的真实输赢、自动及手动虚增均保留。暂停只停止后续追加，手动增减仍可用。</p>{planError&&<p className="error-banner" role="alert">{planError}</p>}{planTable&&<><p>起始 {fmt(planTable.minimum)} · 参考上限 {fmt(planTable.cap)} · 计划总虚增 {fmt(planTable.goal)}</p><div className="table-wrap plan-table"><table><thead><tr><th>口数</th><th>本口虚增</th><th>累计虚增</th><th>全输下注</th></tr></thead><tbody>{planTable.rows.map((r:any)=><tr key={r.level}><td>{r.level}</td><td>{fmt(r.addition)}</td><td>{fmt(r.cumulative)}</td><td>{fmt(r.stake)}{r.limited?'（限额）':''}</td></tr>)}</tbody></table></div><p>连输20口后平均负 {fmt(planTable.average)}，第21口参考下注 {fmt(planTable.nextStake)}。{planTable.limited?'已达参考上限，未覆盖全部所需金额。':''}</p></>}</>}
   {modal.kind==='edit'&&<label className="field-label">本口结果<select aria-label="更正本口B/P结果" value={editResult} onChange={e=>setEditResult(e.target.value)}><option value="B">B 赢（{DIRECTION==='P'?'闲':'庄'}）</option><option value="P">P 输（{DIRECTION==='P'?'庄':'闲'}）</option></select></label>}
   {modal.kind==='virtual'&&<div className="desktop28-manual-preview">
       <strong>手动虚拟追加 · 当前账户独立记账</strong>
       {(()=>{const b=virtualBreakdown(book.head.modification);const amount=Number(value);
        const valid=Number.isFinite(amount)&&amount>0&&/^\d+(?:\.\d{1,2})?$/.test(value.trim());
        return <>
         <span className="preview-row"><span>当前手动累计</span><b>{fmt(b.manual)} 元</b></span>
         <span className="preview-row"><span>自动累计（不变）</span><b>{fmt(b.auto)} 元</b></span>
         <span className="preview-row"><span>追加后手动累计</span><b>{valid?fmt(Number(b.manual)+amount):'请输入金额'} 元</b></span>
         <span className="preview-row"><span>追加后虚拟总额</span><b>{valid?fmt(Number(b.total)+amount):'—'} 元</b></span>
         <small className="desktop28-preview-note">虚拟目标不是真实资金；须实际下注盈利兑现。</small>
        </>})()}
      </div>}
    {['virtual','target','cash','initial','edit'].includes(modal.kind)&&<><label className="field-label">{modal.kind==='cash'?'存入为正数，取出为负数':'金额（元）'}<input autoFocus inputMode="decimal" value={value} onChange={e=>setValue(e.target.value)}/></label><p className="muted">{modal.kind==='virtual'||modal.kind==='target'?'只影响虚拟做盘目标，真实资金保持独立。':modal.kind==='edit'?'可修改B/P结果及注额；保存后重新核算资金、回合与曲线。原账本会保留为备份。':'确认前请核对金额。'}</p></>}
   {modal.kind==='new'&&<><label className="field-label">账本名称<input autoFocus value={name} onChange={e=>setName(e.target.value)} placeholder="例如：赌场现场账本"/></label><label className="field-label">初始资金<input inputMode="decimal" value={extra} onChange={e=>setExtra(e.target.value)}/></label><p className="muted">新账本的记录、资金与流水独立计算，并设为所有设备共用的当前账本。</p></>}
   {modal.kind==='period'&&<><p>当前期 <strong>{h.period}</strong> 将完整保留。新一期流水从零累计，牌局和资金不会归零。</p><label className="field-label">新一期名称（可留空）<input value={name} onChange={e=>setName(e.target.value)} placeholder="例如：本周流水"/></label></>}
   {modal.kind==='reset'&&<p>只重新计算虚拟做盘，保留真实下注、资金和全部历史。操作前会保留本机检查点。</p>}
   {modal.kind==='undo'&&<p>撤销共同账本最近一口手机版新增记录并重算，所有设备同步更新。原账本会完整保留为备份，不直接删除原记录。</p>}
   {modal.kind==='tiers'&&<div className="tiers-editor">{['current','history'].map(side=><div key={side}><h3>{side==='current'?'当前回合':'历史参考'}</h3>{tiers[side].map((n:string,i:number)=><label key={i}>第{i+1}档<input inputMode="decimal" value={n} onChange={e=>setTiers({...tiers,[side]:tiers[side].map((v:string,j:number)=>j===i?e.target.value:v)})}/></label>)}</div>)}</div>}
   {modal.kind==='import'&&<><p>默认另存为独立账本。电脑版备份中没有日期的记录会保留为“日期未知”。</p><label className="field-label">导入后的账本名称<input value={name} onChange={e=>setName(e.target.value)}/></label><label className="checkbox"><input type="checkbox" checked={replace} onChange={e=>setReplace(e.target.checked)}/>覆盖当前账本：{book.name}</label>{replace&&<label className="checkbox confirm-warning"><input type="checkbox" checked={ack} onChange={e=>setAck(e.target.checked)}/>我确认替换这本账本；原账本先保留为备份。</label>}</>}
   <div className="modal-actions"><button className="button secondary" disabled={busy} onClick={closeModal}>取消</button><button className="button" disabled={busy||(modal.kind==='import'&&replace&&!ack)||(modal.kind==='twenty-plan'&&!!planError)||(modal.kind==='virtual'&&(!/^\d+(?:\.\d{1,2})?$/.test(value.trim())||Number(value)<=0))} onClick={confirmModal}>{busy?<><LoaderCircle className="spin" size={15}/>正在保存</>:modal.kind==='import'?(replace?'备份原账本并覆盖':'另存为独立账本'):'确认保存'}</button></div></>}
  </section></div>}
 </div>;
}
function Metric({label,value,unit}:{label:string,value:any,unit:string}){return <section className="card metric"><label>{label}</label><strong>{typeof value==='number'?value.toLocaleString():/^-?\d/.test(String(value))?fmt(value):value}<span>{unit}</span></strong></section>;}
function Empty({text}:{text:string}){return <div className="empty"><BookOpen size={28}/><p>{text}</p></div>;}
function RecordTable({rows,onEdit,onPick,first,last}:{rows:any[],onEdit:(row:any)=>void,onPick:(number:number)=>void,first:number|null,last:number|null}){return <div className="table-wrap"><table><thead><tr><th>口数</th><th>输赢</th><th className="right">注额</th><th className="right">本口盈亏</th><th>回合</th><th className="right">操作</th></tr></thead><tbody>{rows.map(r=><tr key={r.number} role="button" tabIndex={0} onClick={()=>onPick(r.number)} className={first!==null&&last!==null&&r.number>=Math.min(first,last)&&r.number<=Math.max(first,last)?'range-selected':''}><td className="muted">{r.number}</td><td><span className={visibleResult(r.result,DIRECTION)==='B'?'result-b':'result-p'}>{visibleResult(r.result,DIRECTION)}</span></td><td className="right amount">{fmt(r.bet)}</td><td className={'right amount '+(Number(r.profit)<0?'loss':'gain')}>{Number(r.profit)>0?'+':''}{fmt(r.profit)}</td><td className="muted">第{r.round}回合</td><td className="right"><button aria-label={'修改第'+r.number+'口'} className="icon-btn" onClick={(e)=>{e.stopPropagation();onEdit(r);}}><MoreHorizontal size={17}/></button></td></tr>)}</tbody></table>{!rows.length&&<Empty text="还没有记录，从第一口开始吧"/>}</div>;}
function Sparkline({rows}:{rows:any[]}){const values=rows.slice().reverse().map(r=>Number(r.history));if(!values.length)return <Empty text="有记录后显示真实盈亏曲线"/>;const max=Math.max(0,...values),min=Math.min(0,...values),span=max-min||1;const pts=values.map((v,i)=>`${20+i*760/Math.max(1,values.length-1)},${180-(v-min)/span*140}`).join(' ');const y=180-(0-min)/span*140;return <svg viewBox="0 0 800 210" className="sparkline" role="img" aria-label="近期真实盈亏曲线"><line x1="20" x2="780" y1={y} y2={y} stroke="#dbe1e8" strokeDasharray="5 5"/><text x="22" y={y-6} fill="#8490a0" fontSize="12">0</text><polyline points={pts} fill="none" stroke="#315f8c" strokeWidth="2.5" strokeLinejoin="round" strokeLinecap="round"/></svg>;}
