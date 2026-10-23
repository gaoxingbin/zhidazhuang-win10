# 日期分期流水版检查点

基准88465bc3ae540a7dbebfffc2d2a2a322e7d406dc，复制现有81858紧凑流水副本。原35个核心Python文件逐字节保留，独立新增turnover_periods.py及界面入口，不修改下注、资金、盈亏、虚拟追加、回合与原有动态区间公式。

分支zhidazhuang-81858-liushui-dates-20261023，已验收候选代码a00a81e6eeea2ffe07428d041740b21cde12facb，Windows运行40018245105。

新增turnover_periods/turnover_stamps表及仅针对新有效记录的原子INSERT触发器；每口日期和流水期与事件同事务保存。旧记录不虚构日期，也不批量复制数百万条占位元数据。统计JOIN现有有效记录，所以更正金额后自动重算、逻辑删除后不计流水，保留原日期/分期。

期次有独立起止时刻；手动结束前用现有完整备份流程验证备份，随后事务结束旧期并创建新期。完整SQLite备份/恢复/导入包含元数据和触发器。报告与分期不会写入任何原有账户或公式字段。

界面：更多功能→流水统计，中文日期范围输入（含首尾天数）、期次选择、每日流水/逐口明细/历史分期三个标签页。明细分页200口、所选范围CSV导出。旧记录日期未知明确列出并在日期筛选中排除。0.1按原记录计流水。

独立AppId C27E8185-4858-4300-9523-202610230201，快捷方式“只打庄81858 日期分期流水”，个人目录ZhiDaZhuang16-Compact-v0522-LiuShuiDates，安装包ZhiDaZhuang-81858-LiuShui-DatePeriods-Setup.exe。

专项测试已通过日期范围、未知历史、分期隔离、同日新期、重试不重复、事务回滚、备份/恢复/完整导入、真实更正保留时间和分期。Windows新窗口、原紧凑布局、迁移检查及28项完整回归通过，已安装EXE、安装/卸载保留数据和旧版共存检查全部通过。不得将其称为用户Windows10实机验收通过。

手机版需求保存在docs/mobile-development-requirements.md。本次先交付Windows日期分期流水，手机版尚未开发完成。

## 发布结果

- 发布页：https://github.com/gaoxingbin/zhidazhuang-win10/releases/tag/v0.522-81858-liushui-dates-candidate
- 安装包ZhiDaZhuang-81858-LiuShui-DatePeriods-Setup.exe，12331706字节。
- SHA256：39b7d9fc120806d419c8cd0a60d26c349abecc8c6df44d86b7fae593a6fb4000。
- Actions 40018245105 / job 120635829422 成功，artifact 12530695233含安装包及每日/历史分期截图。
- 28项回归通过；个人Excel对照未运行，原因是构建包不含该个人工作簿。
- Linux最小300万条合成旧记录查询通过，总流水30000.00元，未知日期同额，没有生成300万条占位元数据；约8.58秒，仅代表开发环境和该最小夹具。
- 未访问真实用户数据；尚无用户Windows10实机验收。
