import * as store from './store.mjs';
import {freshHead,apply,cents,money,roundedDivide} from './engine.mjs';
export async function auditBook(id,onProgress=()=>{}){
 const snapshot=await store.getBook(id);if(!snapshot||snapshot.status==='importing')throw Error('账本尚未完成保存');
 const check=(condition,message)=>{if(!condition)throw Error(message);};
 try{
  let head=freshHead(),after=0;
  while(after<snapshot.seq){
   const entries=(await store.eventPage(id,after,500)).filter(e=>e.seq<=snapshot.seq);check(entries.length>0,'操作记录缺段');
   const expected=[];
   for(const a of entries){check(a.seq===after+1,'操作序号不连续');const result=apply(head,a);head=result.head;if(result.row)expected.push(result.row);after=a.seq;}
   if(expected.length){const saved=await store.ascendingRows(id,expected[0].number,expected.length),map=new Map(saved.map(r=>[r.number,r]));
    for(const want of expected){const actual=map.get(want.number);check(!!actual,`第${want.number}口缺失`);for(const field of ['result','round','diff','end','day','periodId'])check(actual[field]===want[field],`第${want.number}口的${({result:'输赢',round:'回合',diff:'差口',end:'结算',day:'日期',periodId:'流水期'})[field]}与操作记录不一致`);for(const field of ['bet','profit','history','roundProfit'])check(cents(actual[field])===cents(want[field]),`第${want.number}口金额与操作记录不一致`);}
   }
   onProgress('操作记录',after,snapshot.seq);
  }
  check(JSON.stringify(head)===JSON.stringify(snapshot.head),'最终账本与操作记录重算结果不一致');
  check(await store.recordCount(id)===head.state.S,'保存的逐口记录数量与总口数不一致');
  let number=0,banker=0,total=0n,turnover=0n;const daily=new Map();
  while(number<head.state.S){const rows=await store.ascendingRows(id,number+1,Math.min(500,head.state.S-number));check(rows.length>0,'逐口历史缺段');
   for(const row of rows){check(row.number===number+1,'逐口历史序号不连续');check(row.result==='B'||row.result==='P',`第${row.number}口输赢无效`);const bet=cents(row.bet);check(bet>=0n,`第${row.number}口有效注额为负数`);const direction=head.modification?.direction||'B';const profit=row.result===direction?(direction==='B'?roundedDivide(bet*95n,100n):bet):-bet;check(cents(row.profit)===profit,`第${row.number}口收益或扣佣不一致`);total+=profit;turnover+=bet;banker+=Number(row.result==='B');check(cents(row.history)===total,`第${row.number}口累计盈亏不一致`);number=row.number;
    const key=JSON.stringify([row.periodId,row.day]),prior=daily.get(key)||{total:0n,count:0};daily.set(key,{total:prior.total+bet,count:prior.count+1});
   }
   onProgress('逐口历史',number,head.state.S);
  }
  check(head.state.J===banker&&head.state.K===2*banker-number,'历史庄闲统计不一致');check(cents(head.state.L)===total,'历史累计盈亏不一致');check(cents(head.turnover)===turnover,'总流水与逐口注额不一致');
  const summaries=await store.dailyRows(id);check(summaries.length===daily.size,'日期流水汇总存在缺项或多项');
  for(const row of summaries){const value=daily.get(JSON.stringify([row.period,row.day]));check(!!value&&value.count===row.count&&value.total===cents(row.total),'日期或分期流水汇总不一致');}
  const latest=await store.getBook(id);check(latest?.seq===snapshot.seq,'检查期间有新记录，请重试');
  return {seq:snapshot.seq,count:number,turnover:money(turnover),profit:money(total),dailyGroups:daily.size,at:new Date().toISOString(),checks:['操作连续性与最终状态重算','手机版新增记录与操作一致','全部历史口数、庄闲与收益扣佣','逐口累计盈亏、总流水','日期及分期流水汇总']};
 }catch(error){const latest=await store.getBook(id);if(latest?.seq!==snapshot.seq)throw Error('检查期间有新记录，请重试');throw error;}
}
