# 手机版《修改一》第25条开发状态（2026-11-01）

## 发布状态
尚未部署到用户原有网站 https://zhidazhuang-81858-mobile.calm-drake-3818.chatgpt.site/ 。手机直接刷新不会看到第25条。
本分支 `81858-mobile-full-source-25` 是独立开发副本，不是生产版本，不可覆盖原账本或云端备份。

## 原始来源与限制
- GitHub `mobile-81858` 分支原有 `downloads/81858-mobile-v2026.10.24.2-source.zip`，据README号称包含177份源码，记录期待SHA256 `5cebc57a92217559fc4be080f3ca7482583a46f97648e4faa7f3b5183c971406`。
- 实际Git文件SHA256为 `54419297501c0db4daa5f2e5962dd76914dad4dbb74d3e286ffb5ae004bd0a49`，ZIP中央目录缺失，`public/sql-wasm.wasm` 压缩数据损坏。旧版.1包也存在同类损坏。不能宣称源码完整或可以发布。
- 使用 `tools/recover_mobile_source.py` 逐文件CRC校验恢复了120个源文件到 `mobile-full-original/`；损坏的WASM文件没有恢复，归档尾部及其他文件缺失。原始ZIP和发布站点均未修改。

## 已完成的第25条开发
- `mobile-full-original/lib/downwind-recovery.mjs`：纯读取已有的B/P记录；只打庄统计闲领先→庄追回，支持只打闲反向公式；达到严格新峰值更新标准；50%=追回ceil(M/2)；50%不归零，零轴才完成100%；记录到峰值、峰值到50%、峰值到100%和累计有效口数。
- `mobile-full-original/app/downwind-recovery.tsx`：小时换算默认100，用户可修改；默认最新回合、升序、降序；列表可滚动查看，口数和小时成对展示，未完成的阶段以“—”标识；逐口从现有本机账本只读读取，不写回资金/账本。
- `mobile-full-original/app/page.tsx`：在原有“更多功能”中添加第25条入口和只读面板，不改变原有账户、备份和云端同步操作。
- `mobile-full-original/tests/downwind-recovery.test.mjs`：检验回归50%与100%、奇数、创新峰值重置50%节点、未完成回合、反向对称、排序和时间换算。
- GitHub Actions https://github.com/gaoxingbin/zhidazhuang-win10/actions/runs/41264272628：Node计算测试与新旧页面JSX语法解析成功。这并非正式的Next/Sites完整构建，也非iPhone实机测试。

## 尚未完成
1. 从ChatGPT Sites项目或者一份可通过SHA256和正常unzip的完整原站点源码补齐损坏/缺失文件，确认部署权限及数据安全。不能用损坏归档直接覆盖生产。
2. 完整实现及核对《修改一》第一到第二十四条在原有手机版中的差异；本分支目前专门完成第25条独立统计接入，不宣称全部25条完成。
3. 只打闲独立手机版须单独验证投注方向、结算、IndexedDB命名空间和账号云端隔离；本分支现为只打庄原网站副本，其第25条计算核心同时支持P镜像，但尚未发布只打闲站点。
4. 完整依赖安装、TypeScript类型检查、完整构建、账号备份/迁移测试、真实iPhone界面验收，之后再谨慎发布新版本到原站点。未经用户确认不得清空或迁移任何真实账户。

接续时以此开发分支和 `修改一(1).md` 为准；旧网站与旧版数据不变。

## 2026-11-01 续开发检查点（手机版B/P独立构建）
- 完整原站点代码归档缺损仍然存在；本分支从CRC可核对的120份源码恢复，并补齐缺少的 `public/sql-wasm.wasm`（锁定sql.js依赖，684897字节）及通过SQLite完整性验证且无真实记录的 `public/windows-empty.sqlite`。不将合成空库混充用户正式账本。
- `mobile-full-original/lib/edition.mjs` 允许按 `NEXT_PUBLIC_81858_BET_DIRECTION=B|P` 各自编译。B沿用旧IndexedDB与原云端owner键，P使用不同的IndexedDB名称及带 `P18` 后缀的云端owner键。必须部署为两个独立Site，不能简单让用户在同一个Site切换下注方向。
- `mobile-full-original/lib/engine.mjs` 支持B下注庄赢净95%、P下注闲赢净100%，B/P原始牌面不互换；首页显示名称、胜率及50/100回归方向同步。B版原有预览方向/赔率保留，P版只打闲的预览方向固定为闲。
- `mobile-full-original/scripts/prepare-edition.mjs` 在编译时为两个版本分别设置PWA安装名称和ID；`package.json` 原归档缺失的build/dev/start脚本调整为可执行的vinext命令；`vite.config.ts` 实际原生Cloudflare Vite配置及build模块外部化后编译成功。
- GitHub Actions **41265967154**：B与P两组 `pnpm run build` 均通过，含恢复的数据库二进制、不同PWA manifest身份检查。分别保存临时编译附件 `81858-mobile-B-25-unpublished-build` 和 `81858-mobile-P-25-unpublished-build`（2026-11-15到期）。这是Web构建附件，不是iPhone IPA，也不是已部署的网站。
- GitHub Actions **41265985254**：新增回归统计及原页面语法测试通过。原站点账号同步未连接真实设备测试，真实账本数据完全未读写。
- 本次已经成功形成可编译的B/P独立Web候选，但**并不意味着《修改一》前24条已完整接入原站点**。此前GitHub独立 `mobile/` 副本虽包含前24条的部分计算与面板代码，还需要逐条审计、合并与完整账本回放测试。
- 另外原始ZIP位于damaged wasm之后的Service Worker和其他源文件缺损，离线/更新回退策略无法以现有恢复稿还原验证。真正安全更新用户的 https://zhidazhuang-81858-mobile.calm-drake-3818.chatgpt.site/ 仍需打开原ChatGPT Sites项目，取得原工作区完整源码和发布权限。当前绝不可直接覆盖正式Site。
- 后续工作顺序：取原Sites完整源码→以本分支的算法和B/P隔离改动为补丁逐条合并1-24条→恢复完整sw及离线/备份测试→使用真实账号在副本验收→原站点发布B版、新独立站点发布P版→用户确认原数据及主屏幕刷新。
