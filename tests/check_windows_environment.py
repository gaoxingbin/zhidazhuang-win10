from pathlib import Path
import json,os,platform,shutil,sys
ROOT=Path(__file__).resolve().parents[1]
report={'status':'blocked','platform':sys.platform,'architecture':platform.machine(),'native_windows':sys.platform=='win32',
        'display':os.environ.get('DISPLAY'),'tools':{name:shutil.which(name) for name in ['wine','ISCC.exe','makensis','pwsh','Xvfb']},
        'windows10_verified':False,'installer_generated':False,
        'blocked_items':['真实Windows10运行环境未提供','无Windows安装编译器或Wine','当前无图形显示服务，Tk烟雾测试无法启动','打包EXE、安装/升级/卸载及两台Windows电脑恢复未执行']}
(ROOT/'本轮Windows构建障碍.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
