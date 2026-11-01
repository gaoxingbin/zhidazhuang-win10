import {apply,freshHead,cents,money} from './engine.mjs';
import {getBook,eventPage,baselineJournal} from './store.mjs';
import {baselineBytes,sql} from './sqlite-bridge.mjs';
export const chartChoices=[['funds','总资金（真实余额）'],['current_diff','当前回合庄闲差'],['history_diff','历史庄闲差'],['round_profit','回合真实盈亏'],['history_profit','历史累计盈亏'],['manual_diff','手动区间庄闲差'],['settled_profit','已结算回合盈亏'],['settled_funds','已结算回合资金'],['current_rate','回合庄胜率回归（%）'],['history_rate','历史庄胜率回归（%）'],['original_round_profit','原版当前回合盈亏（归零为0）'],['recent_settled_profit','最近30局·各局结算盈亏'],['recent_settled_history','最近30局·历史累计盈亏（双线）']];
const mapping={current_diff:'F',history_diff:'K',round_profit:'T',history_profit:'L',manual_diff:'N',settled_profit:'X',current_rate:'H',history_rate:'J',original_round_profit:'I'};
// Keep first/last/min/max of each bucket in chronological order, including same-hand cash jumps.
export function collector(total,buckets=500){let group=-1,selected=[],order=0;const output=[],width=Math.max(1,Math.ceil((total+1)/buckets));function flush(){output.push(...[...new Map(selected.map(p=>[p.order,p])).values()].sort((a,b)=>a.order-b.order));}return {add(x,y){if(!Number.isFinite(y))return;const g=Math.floor(x/width);if(g!==group){flush();selected=[];group=g;}const p={x,y,order:order++};if(!selected.length)selected=[p];else selected=[selected[0],[...selected,p].reduce((a,b)=>a.y<=b.y?a:b),[...selected,p].reduce((a,b)=>a.y>=b.y?a:b),p];},finish(){flush();return output;}};}
export async function loadChart(id,series,onProgress=()=>{},cancelled=()=>false){
 if(!chartChoices.some(c=>c[0]===series))throw Error('无效曲线');
 const book=await getBook(id);if(!book)throw Error('账本不存在');const final=book.head,initial=final.initial,points=collector(final.state.S),recent=[];
 const funds=s=>Number(money(cents(initial)+cents(s.L)+cents(s.V)));
 if(series==='funds')points.add(0,Number(initial));
 function accept(s,valid,cash){
  if(series==='funds'){if(valid||cash)points.add(s.S,funds(s));return;}
  if(!valid)return;
  if(series.startsWith('recent_settled')){if(s.W!==''){recent.push({x:Number(s.W),y:Number(s.X),other:Number(s.AD)});if(recent.length>30)recent.shift();}return;}
  if(series==='settled_funds'){if(s.AC!=='')points.add(s.S,Number(money(cents(s.AC)+cents(initial)-cents(s._initial??final.originInitial??initial))));return;}
  let y=s[mapping[series]];if(y===''||y==null)return;
  if(series==='current_rate'||series==='history_rate'){const denominator=series==='current_rate'?s.G:s.S;if(!denominator)return;y=Number(y)*100/denominator;}
  points.add(s.S,Number(y));
 }
 let head=freshHead(initial),after=0,loadedBaseline=false;
 const baseline=await baselineJournal(id),bytes=baselineBytes(baseline);
 if(bytes){const SQL=await sql(),db=new SQL.Database(bytes);try{const stmt=db.prepare('SELECT state,valid,payload FROM events ORDER BY id');try{let n=0;while(stmt.step()){if(cancelled())throw Error('已取消');const r=stmt.getAsObject(),s=JSON.parse(r.state),payload=JSON.parse(r.payload);accept(s,!!r.valid,!!payload.u);if(++n%2500===0){onProgress(s.S,final.state.S);await new Promise(r=>setTimeout(r,0));}}}finally{stmt.free();}}finally{db.close();}loadedBaseline=true;}
 while(after<book.seq){if(cancelled())throw Error('已取消');const entries=await eventPage(id,after,500);if(!entries.length)throw Error('历史记录不完整');for(const a of entries){if(a.seq>book.seq)break;after=a.seq;if(a.type==='source-piece')continue;if(a.type==='import-head'){head=structuredClone(a.value);if(!loadedBaseline&&head.state.S>0)throw Error('缺少导入前的逐口历史，无法绘制完整曲线');continue;}const result=apply(head,a);head=result.head;accept(head.state,!!result.row,a.type==='cash'||(a.type==='raw'&&!!a.value.u));}onProgress(head.state.S,final.state.S);await new Promise(r=>setTimeout(r,0));}
 const data=series.startsWith('recent_settled')?recent:points.finish();
 return {data,baseline:series==='funds'||series==='settled_funds'?Number(initial):series.endsWith('rate')?50:0,unit:series.endsWith('rate')?'%':series.endsWith('diff')?'口':'元',total:final.state.S,seq:book.seq};
}
