"""Manual Windows build; successful native tests are a prerequisite for output."""
import argparse,json,os,shutil,subprocess,sys,hashlib
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--direction',choices=['B','P'],required=True);p.add_argument('--iscc',required=True);a=p.parse_args()
if sys.platform!='win32':raise SystemExit('Requires native Windows x64 Python and Inno Setup')
root=Path(__file__).resolve().parents[1];out=root/'build-output'/('modification18-'+a.direction);source=out/'source'
if out.exists():raise SystemExit('Build output already exists; preserve it and use a clean checkout')
source.mkdir(parents=True)
for path in root.iterdir():
 if path.name in ('.git','build-output','mobile','node_modules','__pycache__'):continue
 if path.is_dir():shutil.copytree(path,source/path.name,ignore=shutil.ignore_patterns('__pycache__','*.sqlite','*.zip'))
 elif path.suffix in ('.py','.md'):shutil.copy2(path,source/path.name)
side='庄' if a.direction=='B' else '闲';name='只打闲81858-B' if a.direction=='P' else '只打庄81858-18'
(source/'edition.py').write_text(f"DIRECTION={a.direction!r}\nNAME={name!r}\nPROFILE={'ZhiDaZhuang81858-'+a.direction+'-18'!r}\n",encoding='utf-8')
policy=source/'core/version_policy.py';text=policy.read_text(encoding='utf-8');text=text.replace("APP_NAME='只打庄300万口'",f'APP_NAME={name!r}');policy.write_text(text,encoding='utf-8')
env=dict(os.environ,PYTHONUTF8='1');checks=[]
def run(args,cwd=source):subprocess.run(list(map(str,args)),cwd=cwd,env=env,check=True,timeout=900)
run([sys.executable,'tests/test_modification_one_ui.py']);checks.append('native Tk direction, clock, layout and panel acceptance')
run([sys.executable,'-m','PyInstaller','--windowed','--onedir','--name','81858','--paths',source/'core','--distpath',out/'dist','--workpath',out/'work','--specpath',out,source/'desktop_app.py'])
run([a.iscc,f'/DBuildRoot={out}',f'/DDirection={a.direction}',root/'build/modification18.iss'])
installer=out/'installer'/(name+'-Setup.exe')
if not installer.exists():raise SystemExit('Installer absent')
install_dir=out/'installed-test'
import ctypes,winreg
def shell_folder(identity):
 buffer=ctypes.create_unicode_buffer(32768)
 if ctypes.windll.shell32.SHGetFolderPathW(None,identity,None,0,buffer)!=0:raise SystemExit('Windows shortcut folder lookup failed')
 return Path(buffer.value)
shortcut_dirs=[shell_folder(0x10),shell_folder(0x02)]
shortcuts=[directory/(name+'.lnk') for directory in shortcut_dirs]
legacy=[]
if a.direction=='P':
 for directory in shortcut_dirs:
  directory.mkdir(parents=True,exist_ok=True);old=directory/'只打闲81858-18.lnk'
  if not old.exists():old.write_bytes(b'isolated build legacy-shortcut fixture')
  legacy.append(old)
run([installer,'/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART','/SP-',f'/DIR={install_dir}'])
if not all(path.is_file() for path in shortcuts):raise SystemExit('Named desktop/start shortcut absent')
if any(path.exists() for path in legacy):raise SystemExit('Previous Player shortcut name retained')
identity='C27E8185-4858-4300-9523-202610301802' if a.direction=='P' else 'C27E8185-4858-4300-9523-202610301801'
uninstall_key='Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\{'+identity+'}_is1'
names=[]
for view in (winreg.KEY_WOW64_64KEY,winreg.KEY_WOW64_32KEY):
 try:
  with winreg.OpenKey(winreg.HKEY_CURRENT_USER,uninstall_key,0,winreg.KEY_READ|view) as key:names.append(winreg.QueryValueEx(key,'DisplayName')[0])
 except FileNotFoundError:pass
if not names or any(value!=name for value in names):raise SystemExit('Uninstall display name mismatch')
checks.append('desktop/start/uninstall names and old Player shortcut cleanup')
# Check installed EXE imports and an isolated database without user profile writes.
report=out/'installed-check.json'
run([install_dir/'81858.exe','--self-check','--data-directory',out/'isolated-data','--report',report])
if json.loads(report.read_text(encoding='utf-8'))['status']!='passed':raise SystemExit('Installed EXE self-check failed')
run([install_dir/'unins000.exe','/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART'])
if any(path.exists() for path in shortcuts):raise SystemExit('Named shortcuts retained after uninstall')
status={'asset_name':'81858-P-B-Setup.exe' if a.direction=='P' else '81858-B-18-Setup.exe','status':'native_candidate_passed','name':name,'direction':a.direction,'installer':str(installer),'sha256':hashlib.sha256(installer.read_bytes()).hexdigest(),'checks':checks+['silent installation','installed EXE isolated database check','uninstallation','generated 3m modification projection'],'not_verified':['physical Windows10/iPhone','long-duration']}
(out/'build-status.json').write_text(json.dumps(status,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(status,ensure_ascii=False))
