# 只打庄 / 只打闲 81858 手机网页版

- `engine.mjs`：核心计算，逐行移植自电脑版 215（账本、回合、均负、自动追加含 B9、
  13 档动态注码、按口数回收、注码区间、假如赢/输、资金回合、最大动用资产）。
- `template.html` + `build.mjs`：生成 `dist/zhuang.html`（只打庄）和 `dist/xian.html`（只打闲）。
- 发布为两个私人网页（Claude 网页），记录存在本人账号云端，可导出/导入备份。

## 与电脑版逐口对照

    python3 mobile-web/tests/desktop_run.py <种子> <B或P> <口数> > out.json
    node mobile-web/tests/compare.mjs out.json <B或P>

已验证：庄、闲各数万次操作（含存取款、虚拟追加、重新做盘、结束资金回合、
修改自动追加、下风 80 口以上的 B9 追加）与电脑版 215 完全一致。

## 第二期待做
K 线图、买点提示（含只打闲镜像）、小回合与码洞、收盘日志与资金曲线、强弱。
