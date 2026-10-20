from pathlib import Path
import json,os,queue,threading,shutil,sqlite3,subprocess,sys,tempfile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'core'))
from upgrade_core import Workspace,logical_fingerprint
from application_core import Ledger
from dynamic_controls import Controls
from backup_core import file_sha256

if len(sys.argv)>1 and sys.argv[1]=='crash':
    workspace=Workspace(sys.argv[2])
    def hook(phase):
        if phase=='after_activation':print('READY',flush=True);sys.stdin.buffer.read(1)
    workspace.upgrade_to_current(hook);raise AssertionError('interruption missing')

results=[]
def check(name,condition,detail=None):
    results.append({'test':name,'status':'passed' if condition else 'failed','detail':detail})
    (ROOT/'升级自动测试_留档复测.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
    assert condition,name

with tempfile.TemporaryDirectory(prefix='zdb-upgrade-tests-') as temporary:
    base=Path(temporary)
    template=None
    workspaces=[]
    def seeded(name):
        if template is not None:
            directory=base/name;directory.mkdir()
            shutil.copyfile(template,directory/'records.sqlite')
            workspace=Workspace(directory);workspaces.append(workspace)
            return workspace
        workspace=Workspace(base/name)
        workspaces.append(workspace)
        ledger=workspace.open_ledger();controls=Controls(ledger)
        controls.set_tier('current',1,45);controls.set_tier('history',1,77)
        for n in range(1,2503):ledger.record(str(n),{'a':'B' if n%3 else 'P','b':100,'c':1 if n==2499 else 0,'u':20 if n==2501 else 0})
        ledger.store.db.execute("INSERT INTO configuration VALUES('personal.note','原个人设置')")
        ledger.store.db.execute('CREATE TABLE source_archives(name TEXT PRIMARY KEY,raw BLOB)')
        ledger.store.db.execute('INSERT INTO source_archives VALUES(?,?)',('original.xlsx',b'preserved source bytes'))
        ledger.store.db.commit();ledger.close()
        return workspace
    first=seeded('person-a');old=first.active_path();before=logical_fingerprint(old);raw=file_sha256(old)
    template=old
    second=seeded('person-b');second_path=second.active_path();second_hash=file_sha256(second_path)
    outcome=first.upgrade_to_current()
    check('正常升级保留全部表与设置',logical_fingerprint(first.active_path())==before,outcome)
    check('升级保留原始旧库',file_sha256(old)==raw)
    check('不同用户数据互不影响',file_sha256(second_path)==second_hash and first.active_path()!=second_path)
    ledger=first.open_ledger();ledger.record('after-upgrade',{'a':'P','b':50});check('升级后继续原回合和全局序号',ledger.store.status()['count']==2503);ledger.close()
    check('同版本升级不重复迁移',first.upgrade_to_current()['status']=='already_current')
    for repeat in range(2):
        for phase in ('before_backup','after_backup','after_migration','before_activation','after_activation'):
            workspace=seeded(str(repeat)+'-'+phase)
            original=workspace.active_path();original_hash=file_sha256(original)
            def failed(current):
                if current==phase:raise OSError('injected '+phase)
            try:workspace.upgrade_to_current(failed)
            except OSError:pass
            else:raise AssertionError('injected failure not reported')
            check('升级失败恢复_'+str(repeat)+'_'+phase,workspace.active_path()==original and file_sha256(original)==original_hash)
    workspace=seeded('process-crash');old=workspace.active_path();old_hash=file_sha256(old)
    child=subprocess.Popen([sys.executable,__file__,'crash',str(workspace.root)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    messages=queue.Queue()
    threading.Thread(target=lambda:messages.put(child.stdout.readline()),daemon=True).start()
    try:ready=messages.get(timeout=60)
    except queue.Empty:child.kill();child.wait();raise RuntimeError('child timeout')
    assert ready.strip()=='READY'
    child.kill();child.wait(timeout=10)
    recovered=Workspace(workspace.root)
    workspaces.append(recovered)
    check('切换活动库后强制中断可启动恢复',recovered.active_path()==old and file_sha256(old)==old_hash)
    # Compatibility gates must stop, not open and initialize an unknown schema.
    ledger=recovered.open_ledger();ledger.store.db.execute('PRAGMA user_version=99');ledger.store.db.commit();ledger.close()
    try:recovered.open_ledger()
    except ValueError:check('较新数据库拒绝降级写入',True)
    else:raise AssertionError('newer schema accepted')
    retained=ROOT/'upgrade_test_audit'
    for journal in base.rglob('*.jsonl'):
        destination=retained/journal.relative_to(base);destination.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(journal,destination)
    for workspace in workspaces:workspace.audit.close()
print('upgrade tests passed',len(results))
