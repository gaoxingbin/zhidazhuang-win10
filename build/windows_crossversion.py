"""Isolated installed 0.4.1 -> candidate upgrade with generated records only."""
import argparse,json,os,sqlite3,subprocess,sys,time
from pathlib import Path
from windows_acceptance import checked_report,digest,tree_hash,validate_retained

def select_isolated_uninstaller(folder):
    """Inno Setup may create unins001.exe after an uninstall/reinstall race.

    Select the highest numbered, matching EXE/DAT pair only inside the known
    isolated test installation, never an uninstaller from another directory.
    """
    folder=Path(folder)
    if not (folder/'ZhiDaZhuang16.exe').is_file():
        raise RuntimeError('expected isolated test application missing')
    valid=[]
    for exe in folder.glob('unins[0-9][0-9][0-9].exe'):
        if exe.stem[5:].isdigit() and exe.with_suffix('.dat').is_file():
            valid.append(exe)
    if not valid:
        raise RuntimeError('expected isolated test uninstaller missing')
    return max(valid,key=lambda p:int(p.stem[5:]))
def run():
    p=argparse.ArgumentParser();p.add_argument('--old',type=Path,required=True);p.add_argument('--new',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--current-test-install',type=Path,default=None);a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False);report={'status':'running','windows10_client':False,'actual_user_data':False,'release_approved':False};checks=[]
    def call(args,env=None):subprocess.run(list(map(str,args)),check=True,timeout=900,env=env)
    def uninstall(folder,name):
        exe=select_isolated_uninstaller(folder)
        call([exe.resolve(),'/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART','/LOG='+str((a.output/name).resolve())])
        deadline=time.monotonic()+60
        while (folder/'ZhiDaZhuang16.exe').exists() and time.monotonic()<deadline:time.sleep(.2)
        if (folder/'ZhiDaZhuang16.exe').exists():raise RuntimeError('uninstall did not finish')
    def install(setup,folder,name):call([setup.resolve(),'/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART','/SP-','/DIR='+str(folder),'/LOG='+str(a.output/name)])
    try:
        if sys.platform!='win32':raise RuntimeError('native isolated Windows only')
        if digest(a.old)!='5f5498947cd33f92a47f29b50971bedc2e591bf97dc5a1510c20542b54a58a94':raise RuntimeError('preserved 0.4.1 installer digest mismatch')
        # The preceding acceptance test created this path in the same clean VM.
        if a.current_test_install is not None:
            uninstall(a.current_test_install,'remove-prior-test.log')
        olddir=a.output/'旧版0.4.1';newdir=a.output/'新版统一整改';data=a.output/'仅模拟数据';data.mkdir()
        env=dict(os.environ,LOCALAPPDATA=str(data))
        install(a.old,olddir,'install-old.log');oldexe=olddir/'ZhiDaZhuang16.exe'
        result=checked_report([oldexe,'--application-check',a.output/'old-application.json','--acceptance-root',data],a.output/'old-application.json',env)
        profile=Path(result['directory'])/'profile';pointer=json.loads((profile/'active.json').read_text(encoding='utf-8'));old_db=profile/pointer['database']
        db=sqlite3.connect(old_db)
        assert db.execute('PRAGMA user_version').fetchone()[0]==2
        sid=db.execute('SELECT id FROM virtual_sessions WHERE real_round=2 ORDER BY id DESC LIMIT 1').fetchone()[0]
        with db:db.execute('INSERT INTO virtual_entries VALUES(?,?,?,?)',('cross-version-generated',sid,'50',time.time_ns()))
        db.close()
        validate_retained(checked_report([oldexe,'--profile-check',a.output/'old-profile.json','--data-directory',profile],a.output/'old-profile.json',env))
        old_hash=digest(old_db);old_program_hash=digest(oldexe);before_install=tree_hash(data)
        install(a.new,newdir,'upgrade-install.log')
        if not oldexe.is_file() or digest(oldexe)!=old_program_hash:
            raise RuntimeError('Independent installer altered previous 0.4.1 program')
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,r'Software\Microsoft\Windows\CurrentVersion\Uninstall\{26955EEB-F656-4A46-B161-91FB1B6547D0}_is1'):
            pass
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,r'Software\Microsoft\Windows\CurrentVersion\Uninstall\{B8F18581-8185-4858-9302-202610248161}_is1'):
            pass
        if tree_hash(data)!=before_install:raise RuntimeError('installer changed databases before application startup')
        exe=newdir/'ZhiDaZhuang16.exe'
        validate_retained(checked_report([exe,'--profile-check',a.output/'new-profile.json','--data-directory',profile],a.output/'new-profile.json',env))
        if digest(old_db)!=old_hash:raise RuntimeError('migration changed old schema2 database')
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
        from app_controller import Controller
        c=Controller(profile)
        try:
            assert c.snapshot()['virtual']['target']=='50' and c.snapshot()['tiers']['history'][0]=='77'
            assert c.self_check(True)['status']=='passed' and len(c.virtual.rows())==1
        finally:c.close(False)
        checks.append('real installed 0.4.1 synthetic profile upgraded; original DB byte-identical; virtual target and independent settings retained')
        before=tree_hash(data);install(a.new,newdir,'reinstall-new.log')
        if tree_hash(data)!=before:raise RuntimeError('new reinstall changed private profile')
        uninstall(newdir,'uninstall-new.log')
        if not oldexe.is_file() or digest(oldexe)!=old_program_hash:
            raise RuntimeError('Uninstall of independent edition removed or altered old 0.4.1')
        if tree_hash(data)!=before:raise RuntimeError('new uninstall changed retained profile')
        install(a.new,newdir,'reinstall-after-uninstall.log')
        if tree_hash(data)!=before:raise RuntimeError('new reinstall after uninstall changed retained profile')
        validate_retained(checked_report([newdir/'ZhiDaZhuang16.exe','--profile-check',a.output/'reopened-profile.json','--data-directory',profile],a.output/'reopened-profile.json',env))
        assert digest(old_db)==old_hash
        checks.append('distinct installer IDs coexist; previous program unchanged during install and independent uninstall')
        checks.append('new-version reinstall/uninstall/reinstall preserves all profile bytes; retained migrated profile reopens')
        report.update(status='passed',checks=checks,original_schema2_sha256=old_hash)
        return 0
    except Exception as e:report.update(status='failed',error=repr(e),checks=checks);return 1
    finally:(a.output/'cross-version-acceptance.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
if __name__=='__main__':sys.exit(run())

