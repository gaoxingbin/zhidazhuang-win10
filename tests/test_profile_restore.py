from pathlib import Path
import json,shutil,sys,tempfile
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'core'))
from app_controller import Controller
from upgrade_core import Workspace,logical_fingerprint
from backup_core import file_sha256
directory=Path(tempfile.mkdtemp(prefix='zdb-profile-restore-'));results=[]
a=Controller(directory/'a');a.set_initial('1000');a.record('B',100);a.record('P',100);a.record(None,cash=50)
a.set_tiers([45,100,200,300],[77,100,200,300]);a.save_preview(11111,'庄');a.retry_backup(directory/'old-machine-backups')
snapshot=a.snapshot();archive=Path(a.backup_now()['path']);a.close(False)
b=Controller(directory/'b');b.record('P',10);old=b.ledger.path;b.close(False);old_hash=file_sha256(old)
workspace=Workspace(directory/'b');outcome=workspace.restore_backup(archive)
restored=Controller(directory/'b')
assert restored.snapshot()['funds']=='1045.00' and restored.snapshot()['state']==snapshot['state']
assert restored.controls.tiers('current')[0]=='45' and restored.controls.tiers('history')[0]=='77'
assert restored.auto.directory==restored.workspace.root/'backups'
assert file_sha256(old)==old_hash and old.is_file()
results.append({'test':'跨独立目录恢复保留资金、历史、个人设置并使用本机备份目录','status':'passed','safety_backup':outcome['safety_backup']})
current=restored.ledger.path;fingerprint=logical_fingerprint(current);restored.close(False)
def fail(phase):
    if phase=='after_activation':raise OSError('injected restoration activation failure')
try:workspace.restore_backup(archive,fail)
except OSError:pass
else:raise AssertionError('restore failure not reported')
assert workspace.active_path()==current and logical_fingerprint(current)==fingerprint
results.append({'test':'恢复切换后失败自动回退，不覆盖原数据库','status':'passed'})
assert Workspace(directory/'a').installation_id!=Workspace(directory/'b').installation_id
results.append({'test':'每个数据目录本机标识独立','status':'passed'})
for path in directory.rglob('*.jsonl'):
    destination=ROOT/'restore_test_audit'/path.relative_to(directory);destination.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(path,destination)
(ROOT/'跨目录恢复与用户隔离测试.json').write_text(json.dumps({'status':'passed','results':results,'limits':['同一Linux主机的独立目录模拟，不冒充真实两台电脑']},ensure_ascii=False,indent=2),encoding='utf-8')
print('profile restore tests passed',len(results))
