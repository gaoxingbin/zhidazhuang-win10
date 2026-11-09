/**
 * Mobile 81858-43 feature classification, shared by Banker(B) and Player(P).
 * Only the presentations and existing navigation/action hooks change.
 * "unsupported" is deliberate: desktop-only 43 features are not fabricated.
 */
export const CURRENT_43 = [
 { title:'资金回合、目标与结算', items:[
  {label:'资金回合编号',metric:'moneyNumber'},
  {label:'本资金回合真实盈亏',metric:'moneyReal'},
  {label:'本资金回合虚拟目标',metric:'moneyTarget'},
  {label:'自动结束资金回合',note:'沿用现有手机版计算规则，不能等同电脑版43的资金回合规则'},
  {label:'手动结束资金回合',unsupported:'手机版原业务尚未接入此独立操作'}]},
 { title:'真实账户资产、资金余额及最大动用',items:[
  {label:'当前真实资产',metric:'funds'},
  {label:'初始真实资金',metric:'initial'},
  {label:'本资金回合最大动用资产',metric:'moneyPeak'},
  {label:'资金存取',action:'cash'},
  {label:'修改初始资金',action:'initial'},
  {label:'最大可动用注码数及峰值动态档位',unsupported:'手机版尚未保存电脑版43所需的完整档位历史'}]},
 { title:'真实盈亏、虚拟做盘盈亏',items:[
  {label:'本回合真实盈亏',metric:'real'},
  {label:'做盘虚拟盈亏',metric:'virtualProfit'},
  {label:'历史累计真实盈亏',metric:'cumulativeProfit'},
  {label:'说明',note:'真实资金与虚拟追加分开，不改变内部计算精度'}]},
 { title:'下注注码、加权平均负和动态档位',items:[
  {label:'当前加权平均负',metric:'average'},
  {label:'当前动态参考注额',metric:'dynamicText'},
  {label:'资金动态13档',note:'在原版详细统计内保留13档显示'},
  {label:'编辑当前及历史手动四档注码',action:'tiers'},
  {label:'下一口输赢预览',metric:'preview'},
  {label:'注码动态6档（90、80、70、60、50、40%）',unsupported:'手机版尚无与电脑版43相同的六档回归计算模块'},
  {label:'动态模式及档位选择时间线',unsupported:'手机版原账本未保存完整切换记录'}]},
 { title:'虚拟追加、预盈设置及B9比例补差',items:[
  {label:'本回合虚拟追加总额',metric:'target'},
  {label:'新增一笔虚拟追加',action:'virtual'},
  {label:'修改本回合虚拟追加总额',action:'target'},
  {label:'重新做盘（仅虚拟）',action:'reset'},
  {label:'原有20口预盈分布',note:'保留在原版详细统计中'},
  {label:'B9比例追加与30—100口补差',unsupported:'手机版原计算模块尚未接入电脑版43的完整B9算法'},
  {label:'独立逐笔修改及删除虚拟追加',unsupported:'手机版账本暂未提供电脑版43同等逐笔管理入口'}]},
 { title:'庄闲差、胜率、最大上下风及回归',items:[
  {label:'当前庄闲差',metric:'diff'},
  {label:'有效口数与庄胜率',metric:'winRate'},
  {label:'本轮庄闲回归状态',metric:'recovery'},
  {label:'独立最大下风与最大上风历史',unsupported:'手机版尚未保存与电脑版43完全一致的资金回合峰值'}]},
 { title:'B/P录入、和局与本口操作',items:[
  {label:'庄B、闲P与实际注额',note:'主界面保留实时输入及两枚记录按钮'},
  {label:'下一口重开普通回合',note:'主界面保留下一口重开勾选框'},
  {label:'查看当前本回合逐口B/P记录',action:'record'},
  {label:'单独和局T登记',unsupported:'手机版当前界面没有与电脑版43独立对应的和局操作'}]},
 { title:'口数时间、回合计时与时薪',items:[
  {label:'当前有效口数',metric:'hands'},
  {label:'当前每小时口数设置',metric:'hourRate'},
  {label:'时薪、时间和计时回合',note:'展开下方「原手机版完整统计设置」查看与设置'}]},
 { title:'定盘令、界面与运行状态',items:[
  {label:'定盘令编辑和保存',note:'展开下方「原手机版完整统计设置」进行修改'},
  {label:'查看同步状态',metric:'sync'},
  {label:'立即同步共同账本',action:'sync'},
  {label:'原有工具及更新检查',action:'tools'}]}
];
export const HISTORY_43 = [
 {title:'历史资金回合、真实资产及结算',items:[
  {label:'已结束资金回合数',metric:'moneyRounds'},
  {label:'历史累计真实盈亏',metric:'cumulativeProfit'},
  {label:'已保存资金回合最大动用资产',metric:'historyPeak'},
  {label:'历史结算、上下风、可动用注码完整详情',unsupported:'手机版旧数据没有保存电脑版43的全部资金回合字段'}]},
 {title:'历史注码、动态档位与加权平均负',items:[
  {label:'历史加权平均负',metric:'historicalAverage'},
  {label:'历史动态参考注额',metric:'historicalDynamic'},
  {label:'修改原有历史手动四档注码',action:'tiers'},
  {label:'历史资金动态13档与注码动态6档时间线',unsupported:'手机版旧账本未保存完整动态档位选择时间线'}]},
 {title:'历史虚拟追加、预盈与B9',items:[
  {label:'累计虚拟追加参考',metric:'target'},
  {label:'历史预盈分布',note:'原版详细统计中保留'},
  {label:'独立逐笔追加修改及B9完整历史',unsupported:'手机版目前没有与电脑版43同等的逐笔和B9归档数据'}]},
 {title:'历史庄闲统计、最高上下风及回归',items:[
  {label:'历史庄闲累计口数、庄胜率',metric:'historyWinRate'},
  {label:'历史庄闲差',metric:'historyDiff'},
  {label:'历史回归轮数',metric:'recoveryRounds'},
  {label:'回归50%、100%详细统计',note:'展开原手机版完整统计后可查看'},
  {label:'资金回合最高下风与最高上风独立归档',unsupported:'手机版暂无与电脑版43一致的独立峰值归档'}]},
 {title:'历史普通回合、逐口记录与区间',items:[
  {label:'全部历史B/P记录及逐口更正',action:'history'},
  {label:'历史有效总口数',metric:'historyHands'},
  {label:'当前区间盈亏查询',note:'原手机版详细统计中保留按起止口查询'}]},
 {title:'历史计时、口速与时薪',items:[
  {label:'已完成计时回合',metric:'endedClock'},
  {label:'时薪阶段数',metric:'wageStages'},
  {label:'时薪曲线和回合折算',note:'展开原手机版完整统计查看'}]},
 {title:'历史下注流水、日期与分期',items:[
  {label:'总下注流水',metric:'turnover'},
  {label:'按日期与分期查询流水',action:'turnover'},
  {label:'历史流水导出',note:'进入流水页面使用原有导出'}]},
 {title:'历史统计曲线与图表',items:[
  {label:'历史资金和盈亏曲线',action:'charts'},
  {label:'回归曲线和时薪曲线',note:'展开原手机版完整统计查看'}]},
 {title:'历史记录更正、删除与撤销',items:[
  {label:'进入历史表修改选中记录',action:'history'},
  {label:'撤销最近一口（确认后操作）',action:'undo'},
  {label:'按口号批量更正和删除',unsupported:'手机版尚未实现电脑版43同等批量历史维护'}]},
 {title:'历史导入、导出、备份及安全',items:[
  {label:'独立账本、共同同步与历史备份',action:'books'},
  {label:'导出完整手机版备份',action:'export'},
  {label:'导入旧版完整备份',action:'import'},
  {label:'核对本机账本',action:'audit'},
  {label:'刷新并检查手机版更新',action:'tools'}]}
];
export function validateFeatureGroups43(){
 if(CURRENT_43.length!==9||HISTORY_43.length!==10)throw Error('43 groups count mismatch');
 for(const groups of [CURRENT_43,HISTORY_43]){
  for(const g of groups){
   if(!g.title||!g.items.length)throw Error('Empty group');
   for(const item of g.items){
    const kinds=['metric','action','note','unsupported'].filter(k=>item[k]!==undefined);
    if(kinds.length!==1)throw Error('Feature must be either working, descriptive, or unavailable: '+item.label);
   }
  }
 }
 return true;
}
validateFeatureGroups43();
