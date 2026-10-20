"""Package reports only; never package profiles, databases or personal backups."""
import argparse,json,shutil,zipfile,hashlib
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('build_root',type=Path);a=p.parse_args()
root=a.build_root;status=json.loads((root/'build-status.json').read_text(encoding='utf-8'))
if status['status']!='candidate_checks_passed_not_release_approved':raise RuntimeError('Candidate checks did not pass')
delivery=root/'delivery';delivery.mkdir()
installer=Path(status['installer'])
assert installer.is_file()
notes="""只打庄300万口 0.4.1 开发候选版
功能标准统一称为《只打庄主版》，原Excel内容和公式未改变。
每批2500口，总容量300万口、1200批。换批不结束做盘回合，不清真实资金、庄闲差或虚拟追加。
本次补强：批末备份必须解压核对后再换页；失败保留原页并停止录入；批末意外退出后重开自动检查和补归档。
已自动测试2500→2501、5000→5001、归档写入失败、解压核对失败、发布前强制中断和重开恢复，以及原生Tk表格换页。
名称在主界面、安装显示名称和桌面快捷方式核对。
保留原数据库目录、安装升级标识和历史，不重建仓库，不打包真实记录或300万口数据库。
本包只供Windows10测试数据实机验收，不导入赌场正式记录。安装后从桌面“只打庄300万口”打开。
没有附带测试数据库，自动化测试均在云端独立目录完成。
Windows Server云端构建及安装测试通过，不等于Windows10客户端验收。Windows10实机、长期运行、真实断电及已有虚拟目标的历史纠错仍待验证；该组合纠错暂时安全阻止。
安装包尚未代码签名，可能出现发布者未验证提示。本轮不是正式验收通过版本。
旧版安装包和完整备份独立保留。使用期间程序自动保存；不要手工删除数据库或备份目录。
本机新安装和重新安装后显示新名称，不需要注册新仓库或另装Python。
"""
notes+='\n安装包SHA256：'+status['installer_sha256']+'\n'
(delivery/'只打庄300万口_实机验收说明.txt').write_text(notes,encoding='utf-8-sig')
files=[root/'build-status.json',root/'source-ui.json',root/'exe-ui.json',root/'exe-application.json',root/'source/候选组合测试执行报告.json',root/'source/批次切换最终验收.json']
files+=list((root/'installation-test').glob('*.json'))+list((root/'installation-test').glob('*.log'))
with zipfile.ZipFile(delivery/'只打庄300万口_自动测试报告与检查点.zip','x',zipfile.ZIP_DEFLATED) as z:
    for f in files:
        if not f.is_file():raise FileNotFoundError(f)
        z.write(f,str(f.relative_to(root)))
    z.write(delivery/'只打庄300万口_实机验收说明.txt','实机验收说明.txt')
print(delivery)
