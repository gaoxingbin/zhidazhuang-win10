# 81858流水统计副本检查点

- 基准：aa1cb17a102d38f52614d7d47dc6747e27e6f9c7，最新81858 v0.522数字紧凑预赢独立显示副本。
- 开发分支：zhidazhuang-81858-turnover-20261023。
- 已测试代码：5c061c7e700a93396a130ceff9b063aae8703990。
- Windows构建：https://github.com/gaoxingbin/zhidazhuang-win10/actions/runs/39927529665。
- 核心35个文件逐字节不变；原Desktop业务函数逐字节不变，仅新增turnover只读入口及独立个人数据目录。
- 新模块turnover_report.py按只读SQLite一致性快照统计有效记录注额，Decimal累计；不改数据库结构、不插入金额缓存。
- 更多功能→流水统计：本回合/最近回合和历史总流水、200条分页、中文CSV全量导出。新增或更正后点击刷新。
- 0.1历史记录缺少占位标志，按记录注额0.1计入并在窗口说明；虚拟追加、资金存取、0元和空白滚动行不增加流水。
- 独立AppId BAFC8B7E-8185-4858-9302-202610238160；安装程序ZhiDaZhuang-81858-v0522-Turnover-Setup.exe；个人数据目录ZhiDaZhuang16-Compact-v0522-Turnover。
- 已通过：本地流水合成测试、完整迁移12项、实际旧版源码10个方向迁移、300万条最小合成事件统计（总额30000.00元，末页200条；Linux约8.49秒，不等于真实Windows数据库性能）。
- Windows源码流水窗口、原紧凑界面、27项完整回归、已安装EXE及安装/卸载保留数据检查全部通过。发布为Windows测试候选，尚无用户Windows10实机验收。
- 前两次失败为测试清理时审计日志句柄未关，以及严格源码比对未排除新增只读入口/复制多余空行；没有变更业务核心修复这些测试问题。
- 未触及用户电脑数据；正式转入需用户从原版导出完整备份，在独立副本通过原有选择文件导入流程迁移。

## 完成发布

- 发布页：https://github.com/gaoxingbin/zhidazhuang-win10/releases/tag/v0.522-81858-turnover-candidate
- 安装包：ZhiDaZhuang-81858-v0522-Turnover-Setup.exe，12320377字节。
- SHA256：3722f0094d1bb6ffca3e78087676a838da22599b1f3c013e678cbf43cba49f99。
- Actions 39927529665 / job 120327874218 成功；artifact 12490029698保存安装包及截图。
- 个人Excel对照未运行：构建包不含个人工作簿；其余27项回归通过。
