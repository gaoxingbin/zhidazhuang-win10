"""Package verified reports and screenshots only; never include private profiles."""
import argparse,json,zipfile
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('build_root',type=Path);a=p.parse_args()
root=a.build_root;source=root/'source'
def report(path):return json.loads(path.read_text(encoding='utf-8'))
status=report(root/'build-status.json')
if status['status']!='candidate_checks_passed_not_release_approved':raise RuntimeError('Candidate build/install checks did not pass')
for path in [root/'installation-test/installer-acceptance.json',root/'cross-version-test/cross-version-acceptance.json',source/'统一整改原生界面测试.json']:
    if report(path)['status']!='passed':raise RuntimeError('Required acceptance failed: '+str(path))
for name in ['unified-3m-replay-windows-server.json','preserved-3m-schema3-migration.json','excel-native-small-cases.json','excel-native-2500.json','excel-formulas-preserved-small.json','excel-formulas-preserved-2500.json','chart-cash-continuity.json','原版辅助统计及最近30局_小样例.json','原版辅助统计及最近30局_2500口.json','原版辅助图表程序测试.json','original-chart-reference-audit.json']:
    if report(source/'delivery_reports'/name)['status']!='passed':raise RuntimeError('Required business evidence missing/failed: '+name)
if len(report(source/'统一整改原生界面测试.json')['checks'])<17:raise RuntimeError('Manual restart/tie native test evidence required')
checks=report(source/'候选组合测试执行报告.json')
if any(r['status']=='failed' for r in checks):raise RuntimeError('Candidate regression failure')
installer=Path(status['installer'])
if not installer.is_file():raise FileNotFoundError(installer)
delivery=root/'delivery';delivery.mkdir()
notes='''只打庄300万口 0.5.2 紧凑独立界面候选版\n\n本版据戴尔实机反馈，右侧使用“本回合账户资产、初始账户资产、虚拟做盘资产、本回合虚拟追加、账户回合实盈亏、做盘虚拟盈亏”等用户确认标签，全部数字说明统一加中文冒号。分别显示真实下注盈亏和减去虚拟追加后的做盘虚拟盈亏；真实赌场资产不因虚拟追加而变动。\n支持在主界面修改本回合虚拟追加有效总额（可设置0归零），并可在“虚拟追加历史”选择单笔修改或多笔删除；更改前备份，重新计算做盘盈亏、平均差、动态下注和假设预览，保留真实下注与赌场余额。模拟检验11口各输20、追加250后改600再归零，以及20口各输20、虚拟追加400、庄赢净追回800，验证真实资产2400与虚拟资产2000。\n正式 v0.5.1 保持原样：源码标签、安装包、安装位置和历史数据均未覆盖。新 v0.5.2 仅调整界面，计算引擎文件沿用 v0.5.1 完全相同的版本。v0.5.2 默认写入独立的本机数据目录 ZhiDaZhuang16-Compact-v052，不会自动读取或更改 v0.5.1 数据。请先用模拟数据验收，需迁移真实历史必须明确授权另行进行。

功能核对标准：《只打庄主版》。容量固定300万口，每2500口自动归档、换页；换批不结束做盘回合。
本轮包括：选中行修改庄闲及金额、单口/多口删除、撤销最近N口、完整备份后从第一口重算、逐笔虚拟追加归属确认、三账户独立、新回合虚拟资产按初始资金重新起算、实时下注预览、独立注码、紧凑可调界面、历史表格和走势图；“下注核心参考区”中左侧为本回合、右侧为历史，中间红线隔开，假如赢/假如输与平均前均加冒号并按行对齐；预览为较小的正常字体，下方平均差/注码区间/动态下注为醒目加粗，下一注金额、庄闲方向和B/P记录按钮集中在核心区域。和局不会清除“下一口重开回合”的选择，仅下一口B/P执行并清除；补齐原版当前回合归零盈亏、最近30局单线/双线图及长期总览。
原表B9旧公式包含以前回合盈利，本程序按用户2026-10-20确认的新规则计算虚拟资产；真实账户连续保留。报告列明此项授权差异。

安装与安全升级
1. 先在旧版本中使用“完整备份/U盘”，等待“备份已恢复验证”提示。保留旧安装包与全部备份。
2. 关闭旧程序，双击本次Setup.exe，按安装向导操作（Next为下一步，Install为安装，Finish为完成），无需安装Python或执行命令。
3. 安装后从“只打庄300万口（紧凑独立版 v0.5.2）”快捷方式打开。0.5.2使用与0.5.1完全不同的独立安装目录、桌面快捷方式、AppId和记录数据库；绝不卸载或覆盖0.5.1。首次核验较久时请等待，不要强制结束。
4. 新安装不附带赌场数据，也不导入Excel18口测试数据或300万口模拟库。此次请继续使用测试数据验收。
5. 正常输入B/P，下注金额留空按0元计口；和局不计B/P。每2500口归档确认成功后自动下一批。
6. 单击一行后可修改/删除，拖动或Ctrl选择多行可批量删除。删除前展示记录并确认；金额改0仍计口，删除则不计口。
7. 更正历史会先完整备份并全量重算；改变回合边界时须核对虚拟追加的旧/新归属，不确定请选择取消。不要在重算期间关闭程序。
8. “初始资金”调整本金，不计下注盈亏；“资金存取”记录真实存取；“逐笔追加虚拟利润”仅参与虚拟做盘。
9. 完整备份可选择U盘目录，等待恢复验证成功后再安全弹出U盘。恢复时选择完整zip备份，程序保留现有库后恢复到独立库。
10. 如升级提示失败，不要手动删除数据库或强行让旧程序写入新结构。保留提示和备份；未成功的升级按安全机制保留原库。

已完成：详见本包实际生成的自动测试报告、安装/升级日志、主界面及明细截图。测试均使用独立模拟数据。
Windows Server 2022云端自动测试不等于Windows10物理电脑验收。本包是供用户Windows10电脑使用测试数据的可安装候选版，尚未宣布正式生产验收，也未完成用户另行要求的100轮每轮300万口压力测试。
尚未验证：用户戴尔实际屏幕/DPI、物理U盘热拔、真实断电、真实跨电脑硬件恢复及长期连续运行。自动终止进程/独立目录恢复不替代这些物理测试。
低分辨率配合14号粗体，可能不足20行；当前1366x768约14行，1600x900约17行，1920x1080约21行，表格支持滚动和调整上下比例。
最初数据库变短事故的具体写入进程仍未知；已验证防护有效不等于查清历史根因。
安装包未代码签名，Windows可能显示发布者未验证提示。v0.5.1 安装包、GitHub原标签、原数据均未覆盖。
'''
notes+='\n安装包SHA256：'+status['installer_sha256']+'\n'
(delivery/'只打庄300万口_实机验收说明.txt').write_text(notes,encoding='utf-8-sig')
files=[root/'build-status.json',root/'source-ui.json',root/'exe-ui.json',root/'exe-application.json',source/'候选组合测试执行报告.json',source/'批次切换最终验收.json']
files+=list((root/'installation-test').glob('*.json'))+list((root/'installation-test').glob('*.log'))
files+=list((root/'cross-version-test').glob('*.json'))+list((root/'cross-version-test').glob('*.log'))
files+=list(source.glob('统一整改*.json'))+list((source/'delivery_reports').glob('*.json'))+list((source/'docs').glob('*.md'))+list((source/'docs').glob('*.json'))+list((source/'统一整改界面证据').glob('*.png'))
with zipfile.ZipFile(delivery/'只打庄300万口_自动测试报告与检查点.zip','x',zipfile.ZIP_DEFLATED) as z:
    for f in dict.fromkeys(files):
        if not f.is_file():raise FileNotFoundError(f)
        if f.suffix.lower() not in ('.json','.log','.md','.png'):raise RuntimeError('Unexpected report file')
        z.write(f,str(f.relative_to(root)))
    z.write(delivery/'只打庄300万口_实机验收说明.txt','实机验收说明.txt')
print(delivery)
