from pathlib import Path
from unittest.mock import patch
import json,shutil,sys,tempfile,zipfile
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'core'))
from application_core import Ledger
from backup_core import backup,restore,verify_archive,file_sha256
from audit_log import AuditLog
from health_check import check_database
directory=Path(tempfile.mkdtemp(prefix='zdb-backup-faults-'));source=directory/'records.sqlite';audit=AuditLog(directory/'audit')
ledger=Ledger(source,audit=audit);ledger.record('one',{'a':'B','b':100});ledger.close();digest=file_sha256(source);results=[]
with patch('storage_space.shutil.disk_usage',return_value=shutil._ntuple_diskusage(100,100,0)):
    try:backup(source,directory/'no-space.zip',audit)
    except OSError:pass
    else:raise AssertionError('space failure ignored')
assert not (directory/'no-space.zip').exists() and file_sha256(source)==digest
results.append('空间不足在创建新备份前停止，原库不变')
archive=directory/'good.zip';backup(source,archive,audit)
assert verify_archive(archive,lambda p:check_database(p,True),audit=audit)['verification']['status']=='passed'
results.append('优化验证仍完整解压、核对SHA及资金')
for mutation in ('hash','size','extra','truncated'):
    bad=directory/(mutation+'.zip')
    if mutation=='truncated':bad.write_bytes(archive.read_bytes()[:100])
    else:
        with zipfile.ZipFile(archive) as z:
            raw=z.read('database.sqlite');manifest=json.loads(z.read('manifest.json'))
        if mutation=='hash':manifest['database_sha256']='0'*64
        if mutation=='size':manifest['database_size']+=1
        with zipfile.ZipFile(bad,'w') as z:
            z.writestr('database.sqlite',raw);z.writestr('manifest.json',json.dumps(manifest))
            if mutation=='extra':z.writestr('extra.txt','must reject')
    for method in ('verify','restore'):
        target=directory/(mutation+'-'+method+'.sqlite')
        try:
            if method=='verify':verify_archive(bad,lambda p:check_database(p,True),audit=audit)
            else:restore(bad,target,audit=audit)
        except (ValueError,zipfile.BadZipFile):pass
        else:raise AssertionError('bad archive accepted')
        assert not target.exists()
    assert file_sha256(source)==digest
    results.append('坏备份拒绝验证和发布_'+mutation)
connection=__import__('sqlite3').connect(source)
connection.execute("UPDATE events SET state=json_set(state,'$.L','0')");connection.commit();connection.close()
assert check_database(source,True)['status']=='failed';results.append('财务累计错误被新全量检查发现')
(ROOT/'本轮备份与校验故障测试.json').write_text(json.dumps({'status':'passed','tests':results,'directory':str(directory)},ensure_ascii=False,indent=2),encoding='utf-8')
shutil.copytree(directory/'audit',ROOT/'backup_fault_audit',dirs_exist_ok=True)
print('backup fault validation passed',len(results))
