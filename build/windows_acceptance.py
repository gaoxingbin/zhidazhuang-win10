"""Run only in an explicitly designated clean Windows VM. Never use real user data."""
import argparse,ctypes,hashlib,json,os,platform,subprocess,sys,time
from pathlib import Path
def digest(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
def tree_hash(root):return {str(p.relative_to(root)):digest(p) for p in root.rglob('*') if p.is_file()}
def validate_retained(result):
    from decimal import Decimal
    if result['count']!=3 or Decimal(str(result['funds']))!=Decimal('2140.00'):
        raise RuntimeError('Retained history could not be reopened')
def checked_report(command,report,env=None):
    report=Path(report)
    if report.exists():raise ValueError('Stale report refused')
    subprocess.run(list(map(str,command)),check=True,env=env,timeout=900)
    result=json.loads(report.read_text(encoding='utf-8'))
    if result.get('status')!='passed':raise RuntimeError('Application check failed: '+str(report))
    return result
def assert_pe_x64(path):
    with Path(path).open('rb') as f:
        h=f.read(64)
        if len(h)!=64 or h[:2]!=b'MZ':raise ValueError('Not PE')
        f.seek(int.from_bytes(h[60:64],'little'))
        if f.read(6)!=b'PE\x00\x00\x64\x86':raise ValueError('Not AMD64 PE')
def preflight():
    import winreg
    key=r'Software\Microsoft\Windows\CurrentVersion\Uninstall\{B8F18581-8185-4858-9302-202610248161}_is1'
    for hive in (winreg.HKEY_CURRENT_USER,winreg.HKEY_LOCAL_MACHINE):
        for view in (winreg.KEY_WOW64_32KEY,winreg.KEY_WOW64_64KEY):
            try:
                with winreg.OpenKey(hive,key,0,winreg.KEY_READ|view):pass
            except FileNotFoundError:continue
            raise RuntimeError('Existing installation; clean VM required')
    for folder_id in (0x10,0x02):
        buffer=ctypes.create_unicode_buffer(32768)
        if ctypes.windll.shell32.SHGetFolderPathW(None,folder_id,None,0,buffer)!=0:raise RuntimeError('Shortcut folder unresolved')
        if any((Path(buffer.value)/name).exists() for name in ('只打庄81858-1 加权平均独立版.lnk',)):raise RuntimeError('Existing shortcut')
def main():
    p=argparse.ArgumentParser();p.add_argument('--installer',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--isolated-windows-vm',action='store_true');a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False)
    r={'status':'blocked','platform':platform.platform(),'release_approved':False}
    try:
        if sys.platform!='win32' or not a.isolated_windows_vm:r['reason']='Requires explicitly designated isolated Windows VM';return 2
        preflight();install=a.output/'安装目录 含中文';data=a.output/'独立用户数据';data.mkdir();env=dict(os.environ,LOCALAPPDATA=str(data))
        def setup(log):subprocess.run([str(a.installer.resolve()),'/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART','/SP-',f'/DIR={install}',f'/LOG={a.output/log}'],check=True,timeout=900)
        setup('install.log')
        import winreg
        key=r'Software\Microsoft\Windows\CurrentVersion\Uninstall\{B8F18581-8185-4858-9302-202610248161}_is1'
        display_names=[]
        for view in (winreg.KEY_WOW64_32KEY,winreg.KEY_WOW64_64KEY):
            try:
                with winreg.OpenKey(winreg.HKEY_CURRENT_USER,key,0,winreg.KEY_READ|view) as registered:
                    display_names.append(winreg.QueryValueEx(registered,'DisplayName')[0])
            except FileNotFoundError:pass
        if not display_names or any(not name.startswith('只打庄81858-1') for name in display_names):raise RuntimeError('Wrong installed display name')
        r['installed_display_name']=display_names
        for folder_id in (0x10,0x02):
            buffer=ctypes.create_unicode_buffer(32768)
            if ctypes.windll.shell32.SHGetFolderPathW(None,folder_id,None,0,buffer)!=0 or not (Path(buffer.value)/'只打庄81858-1 加权平均独立版.lnk').exists():raise RuntimeError('New named shortcut missing')
        exe=install/'ZhiDaZhuang16.exe';assert_pe_x64(exe)
        checked_report([exe,'--profile-check',a.output/'profile.json'],a.output/'profile.json',env)
        application=checked_report([exe,'--application-check',a.output/'application.json','--acceptance-root',data/'模拟验收'],a.output/'application.json',env)
        checked_report([exe,'--ui-smoke-test',a.output/'ui.json'],a.output/'ui.json',env)
        before=tree_hash(data)
        if not before:raise RuntimeError('No test data produced')
        setup('reinstall.log')
        if tree_hash(data)!=before:raise RuntimeError('Reinstall changed data')
        # Inno may number uninstallers unins001+ after a same-version reinstall.
        # Use only a paired EXE/DAT inside this isolated test directory.
        uninstallers=[p for p in install.glob('unins[0-9][0-9][0-9].exe')
                      if p.stem[5:].isdigit() and p.with_suffix('.dat').is_file()]
        if not uninstallers:raise RuntimeError('No paired isolated uninstaller')
        uninstaller=max(uninstallers,key=lambda p:int(p.stem[5:]))
        subprocess.run([str(uninstaller.resolve()),'/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART',f'/LOG={(a.output/"uninstall.log").resolve()}'],check=True,timeout=900)
        deadline=time.monotonic()+60
        while exe.exists() and time.monotonic()<deadline:time.sleep(.2)
        if exe.exists() or tree_hash(data)!=before:raise RuntimeError('Uninstall retention failed')
        setup('install-after-uninstall.log')
        if tree_hash(data)!=before:raise RuntimeError('Install after uninstall changed retained data')
        recovered=checked_report([exe,'--profile-check',a.output/'retained-profile.json','--data-directory',Path(application['directory'])/'profile'],a.output/'retained-profile.json',env)
        validate_retained(recovered)
        r.update(status='passed',checks=['installed EXE','profile','application and batch boundary','native Tk','same-version reinstall retains data','uninstall retains data','install after uninstall retains hashes','reopen retained history and funds'],retained_sha256=before);return 0
    except Exception as error:r.update(status='failed',error=repr(error));return 1
    finally:
        with (a.output/'installer-acceptance.json').open('x',encoding='utf-8') as f:json.dump(r,f,ensure_ascii=False,indent=2)
if __name__=='__main__':sys.exit(main())

