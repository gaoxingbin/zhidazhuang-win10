"""Manual Windows build; successful native tests are a prerequisite for output."""
import argparse,json,os,shutil,subprocess,sys,hashlib
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--direction',choices=['B','P'],required=True);p.add_argument('--iscc',required=True);a=p.parse_args()
if sys.platform!='win32':raise SystemExit('Requires native Windows x64 Python and Inno Setup')
root=Path(__file__).resolve().parents[1];out=root/'build-output'/('modification36-'+a.direction);source=out/'source'
if out.exists():raise SystemExit('Build output already exists; preserve it and use a clean checkout')
source.mkdir(parents=True)
for path in root.iterdir():
 if path.name in ('.git','build-output','mobile','node_modules','__pycache__'):continue
 if path.is_dir():shutil.copytree(path,source/path.name,ignore=shutil.ignore_patterns('__pycache__','*.sqlite','*.zip'))
 elif path.suffix in ('.py','.md'):shutil.copy2(path,source/path.name)
side='庄' if a.direction=='B' else '闲';name='只打闲81858-B7' if a.direction=='P' else '只打庄81858-36'
(source/'edition.py').write_text(f"DIRECTION={a.direction!r}\nNAME={name!r}\nPROFILE={'ZhiDaZhuang81858-'+a.direction+'-25'!r}\n",encoding='utf-8')
policy=source/'core/version_policy.py';text=policy.read_text(encoding='utf-8');text=text.replace("APP_NAME='只打庄300万口'",f'APP_NAME={name!r}');policy.write_text(text,encoding='utf-8')
env=dict(os.environ,PYTHONUTF8='1');checks=[]
def run(args,cwd=source):subprocess.run(list(map(str,args)),cwd=cwd,env=env,check=True,timeout=900)
run([sys.executable,'tests/test_stake_recovery.py']);checks.append('six recovery tiers, current-loss boundaries and replay')
run([sys.executable,'tests/test_stake_recovery_ui.py']);checks.append('native six-tier display, black triangle and retained 13 money tiers')
run([sys.executable,'tests/test_latest33_reserve.py']);checks.append('real-loss capacity, independent funding rounds, persistence and unchanged wagers')
run([sys.executable,'tests/test_latest32_scaled_cap.py']);checks.append('proportional B9 cap in current edition, history, restart and cash checks')
run([sys.executable,'tests/test_player_backup_reset.py']);checks.append('B/P direction-aware restored backup verification and manual 100-to-zero regression')
run([sys.executable,'tests/test_modification_one_ui.py']);checks.append('native Tk direction, clock, layout and panel acceptance')
run([sys.executable,'-m','PyInstaller','--windowed','--onedir','--name','81858','--paths',source/'core','--distpath',out/'dist','--workpath',out/'work','--specpath',out,source/'desktop_app.py'])
run([a.iscc,f'/DBuildRoot={out}',f'/DDirection={a.direction}',root/'build/modification18.iss'])
installer=out/'installer'/(name+'-Setup.exe')
if not installer.exists():raise SystemExit('Installer absent')
install_dir=out/'installed-test'
run([installer,'/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART','/SP-',f'/DIR={install_dir}'])
# Check installed EXE imports and an isolated database without user profile writes.
report=out/'installed-check.json'
run([install_dir/'81858.exe','--self-check','--data-directory',out/'isolated-data','--report',report])
if json.loads(report.read_text(encoding='utf-8'))['status']!='passed':raise SystemExit('Installed EXE self-check failed')
run([install_dir/'unins000.exe','/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART'])
status={'status':'native_candidate_passed','name':name,'direction':a.direction,'installer':str(installer),'sha256':hashlib.sha256(installer.read_bytes()).hexdigest(),'checks':checks+['silent installation','installed EXE isolated database check','uninstallation','generated 3m modification projection'],'not_verified':['physical Windows10/iPhone','long-duration']}
(out/'build-status.json').write_text(json.dumps(status,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(status,ensure_ascii=False))


