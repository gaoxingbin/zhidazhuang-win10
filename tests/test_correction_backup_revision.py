from pathlib import Path
import json,sys,tempfile
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'core'))
from app_controller import Controller
from upgrade_core import Workspace
from backup_core import file_sha256
directory=Path(tempfile.mkdtemp(prefix='zdb-correction-backups-'));results=[]
controller=Controller(directory)
for n in range(2500):controller.record('B',100)
old=Path(controller.auto.last_backup['file']);old_digest=file_sha256(old);old_database=controller.ledger.path
controller.close(False);workspace=Workspace(directory)
workspace.correct_event(1,'P',100)
restored=Controller(directory);check=restored.auto.ensure_due_backup()
assert check['status']=='saved' and Path(check['file'])!=old and file_sha256(old)==old_digest
results.append('2500口批末更正后新备份另名，修改前备份不变')
new=Path(check['file']);new_digest=file_sha256(new)
assert restored.auto.ensure_due_backup()['status']=='saved' and file_sha256(new)==new_digest
results.append('同一更正状态重复备份可验证复用，不覆盖')
restored.record(None,cash=20)
assert restored.auto.last_backup['status']=='saved' and Path(restored.auto.last_backup['file']) not in (old,new)
results.append('批末现金存入后自动归档连续，资金和旧备份不变')
assert restored.self_check(True)['status']=='passed'
restored.close(False)
(ROOT/'本轮更正后自动备份接续测试.json').write_text(json.dumps({'status':'passed','tests':results,'directory':str(directory)},ensure_ascii=False,indent=2),encoding='utf-8')
print('correction backup revision passed',len(results))
