# 私人构建状态

统一整改源码从既有0.4.1接续，0.5.0候选构建运行39511183049进行中。未取得实际通过报告前，不称安装包完成。

构建前先运行完整组合回归。构建后验证EXE，再用保留且SHA256固定的0.4.1安装包执行独立模拟数据的升级、卸载、重装与历史保留。保留0.4.1旧release，不覆盖原tag和资产。完成后使用新的v0.5.0-unified-candidate私人预发布。

仓库仅用于源码、配置、非敏感测试和报告。私人Excel、赌场历史、300万口完整技术模拟数据库及私人备份均不上传。

Windows Server云端结果与Windows10物理电脑验收分开报告。

2026-10-21 v0.5.2 compact candidate (separate branch): cloned from the exact v0.5.1 release commit. No core/ financial-calculation files changed. v0.5.2 has a distinct installer identity, installation folder and default data directory, displays six original row fields, and provides history and tools on demand. First CI run passed native Windows UI/business tests but stopped on a test assertion hardcoded to the old installer AppId. Test and installer-verification assertions now updated for v0.5.2; candidate remains unapproved until new CI passes and user performs Windows 10 acceptance. v0.5.1 release tag, setup asset, installed data and original branch are unchanged.

Native screenshot review: first 1366x768 capture showed some account asset lines below the 34% split. Updated the derivative's UI to measure actual fixed content and adjust the top split without changing any core calculation or ledger records. Added Windows native tests for all seven asset lines at 520x768 and functional show/hide clicks for history and auxiliary actions. Keep candidate blocked unless these checks pass.

Third CI run correctly rejected the prior fixed 55% minimum-lower test at 390px: the user requires the full account card permanently visible even in narrow views. The native UI now measures the needed upper panel height, caps it at 49% of the workspace, and keeps more than half below. Native assertions updated to demand majority lower region, all seven assets visible at 520x768, and actual history/tool button clicks. No engine files changed.

Fourth build: ALL 21 synthetic business checks passed; full Windows native UI test passed including fixed seven-line asset visibility at 520x768 and actual history/tools click-to-open/close. PyInstaller and Inno Setup generated a real candidate setup SHA256 d9f6f94b73b2a13d8ead378f657b6894b895fed9f72e99225f734358a491542b. Installation acceptance rejected it only because its test script sought the v0.5.1 shortcut text rather than the new 0.5.2 shortcut. Corrected that check only, leaving all business and UI code identical; rerunning full release gate. Candidate executable is not yet Windows 10 client accepted.
