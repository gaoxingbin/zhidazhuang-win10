'use client';
import {DESKTOP25} from '../lib/desktop25.mjs';
import {modificationView,clockRows,wageView} from '../lib/modification-one.mjs';
import {recoveryRows} from '../lib/downwind-recovery.mjs';
import {DIRECTION,NAME} from '../lib/edition.mjs';
const money=(x:any)=>Number(x??0).toLocaleString('zh-CN',{minimumFractionDigits:2,maximumFractionDigits:2});
/** All twenty-five Windows modification-one topics, with live mobile projections.
 * Descriptions are copied from the actual desktop file, not invented feature labels.
 * Distinguish informational topics from active money-editing controls.
 */
export default function All25DesktopTopics({head,side='current'}:{head:any,side:string}){
 const m=head.modification,v=modificationView(m,side),wage=wageView(m);
 const rec=recoveryRows(m.recovery??{count:0,number:1,active:false,rounds:[]},'latest');
 const real=head.state.L;
 const state=m[side],pieces=[
  `预盈 ${m.goals[side]}；虚增节点：${v.distribution.map((x:any)=>x.level+'口+'+x.addition).join('／')}`,
  `加权平均负：${v.average}；动态13档：${v.dynamic.join(' / ')||'—'}；注码：${head.tiers[side].join('/')}`,
  `回归峰值记录：${v.returns.length}项；当前峰值：${state.returnPeak}`,
  `真实历史净盈亏：${money(real)}；最大动用资产：${money(v.moneyPeak)}`,
  `加权平均负：${v.average}；预盈分布：${v.distribution.map((x:any)=>x.cumulative).join('、')}`,
  `原B/P记录保留 ${head.state.S}口；编辑/撤销在记录表与账本功能中操作`,
  `当前手机版候选：${NAME}；电脑版母版：庄28／闲B3`,
  `前三档：${v.dynamic.slice(0,3).join(' / ')||'—'}；共${v.dynamic.length}档`,
  `不同设备需同账号验证同步，现有账本不会因外观修改而重算。`,
  `当前系统${modificationView(m,'current').count}口；历史系统${modificationView(m,'history').count}口`,
  `当前目标：${m.goals.current}；历史目标：${m.goals.history}`,
  `回归纪录：${v.returns.map((r:any)=>'峰值'+r.peak+' / 到峰'+r.toPeak+'口 / 到零'+r.toZero+'口').slice(0,8).join('；')||'暂无'}`,
  `资金回合已结算：${state.moneyRounds.length}个；本回合最大动用：${money(state.moneyPeak)}`,
  `按实际资金和虚拟目标一起回归；与庄闲胜率是否归零无关。`,
  `资金回合峰值：${money(state.moneyPeak)}；虚拟目标：${money(state.moneyTarget)}`,
  `累计统计口数：${wage.count}；折算小时：${wage.hours.toFixed(2)}`,
  `真实净输赢：${wage.profit}；综合时薪：${wage.hourly===null?'—':wage.hourly.toFixed(2)}`,
  `13档完整金额：${v.dynamic.join(' / ')||'—'}`,
  `点第一口、点最后一口，再点查看区间；也可在上方区间详情输入起止口号。`,
  `区间仅统计已保存的每口实际输赢，虚拟金额绝不计入。`,
  `定盘令可展开编辑文字，保存后各项计算保持不变。`,
  `三角、${DIRECTION==='B'?'只打庄81858':'只打闲81858'}、原始金红牌匾共用一条中心线。`,
  `当前方向：${DIRECTION==='B'?'只打庄（B）':'只打闲（P）'}；方向及账本命名空间独立。`,
  `时间回合：${clockRows(m,head.state.S).length}项；当前口数 ${head.state.S-(m.clock.after??0)}；每小时 ${m.clock.rate||'未设置'}口`,
  `下风回归记录：${rec.length}回合；50%不结束，100%结束。`
 ];
 return <details className="desktop25-mobile-reference">
  <summary>电脑版修改一全部25条 · 数据与操作对照</summary>
  <p className="desktop28-preview-note">这里保留电脑版25条的名称、口径与移动端可获取的实时数据。Windows专属操作和全部菜单的逐项等价仍须实机验收。</p>
  {DESKTOP25.map((entry:any,i:number)=><section className="desktop25-feature" key={i}>
    <strong>{String(i+1).padStart(2,'0')}. {entry.name}</strong>
    <p>{entry.description}</p>
    <div className="desktop25-live-value">{pieces[i]}</div>
  </section>)}
 </details>;
}
