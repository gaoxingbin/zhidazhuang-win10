from pathlib import Path
import hashlib,json,os,shutil,sys,tempfile
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'core'))
from audit_log import AuditLog,verify_audit
from application_core import Ledger

directory=Path(tempfile.mkdtemp(prefix='zdb-audit-safety-'));results=[]
for repeat in range(3):
    audit=AuditLog(directory/str(repeat));sample=directory/'sample'
    for n in range(100):audit.record('stable_probe',sample,index=n)
    assert verify_audit(audit.path)['entries']==100
    results.append({'test':'稳定文件身份及完整链校验_'+str(repeat),'status':'passed'})
    for mutation in ('truncate','replace','same_size_tail','missing','append'):
        log=AuditLog(directory/(str(repeat)+'-'+mutation));log.record('before',sample)
        if mutation=='truncate':
            with log.path.open('r+b') as handle:handle.truncate(0)
        elif mutation=='replace':
            replacement=log.path.with_suffix('.replacement');replacement.write_bytes(log.path.read_bytes());os.replace(replacement,log.path)
        elif mutation=='same_size_tail':
            with log.path.open('r+b') as handle:handle.seek(-3,2);handle.write(b'XX')
        elif mutation=='missing':log.path.rename(log.path.with_suffix('.held'))
        else:
            with log.path.open('ab') as handle:handle.write(b'external\n')
        try:log.record('must_reject',sample)
        except RuntimeError:pass
        else:raise AssertionError(mutation)
        if mutation=='missing':assert not log.path.exists()
        assert list((log.path.parent/'diagnostics').glob('*.json'))
        log.close();results.append({'test':mutation+'_'+str(repeat),'status':'passed'})
    audit.close()
for mutation in ('truncate','replace'):
    ledger=Ledger(directory/(mutation+'.sqlite'),audit=AuditLog(directory/('db-'+mutation)))
    ledger.record('first',{'a':'B','b':100});ledger.store.db.execute('PRAGMA wal_checkpoint(TRUNCATE)')
    # Capture the normal checkpointed size before the injected external change.
    ledger.store._check_main_file()
    if mutation=='truncate':
        with ledger.path.open('r+b') as handle:handle.truncate(4096)
    else:
        clone=ledger.path.with_suffix('.clone');shutil.copyfile(ledger.path,clone);os.replace(clone,ledger.path)
    try:ledger.record('must_not_write',{'a':'P','b':100})
    except RuntimeError:pass
    else:raise AssertionError('database change accepted')
    try:ledger.close()
    except RuntimeError:pass
    results.append({'test':'数据库外部'+mutation+'停止写入','status':'passed'})
destination=ROOT/'本轮审计与数据库保护测试.json'
code_hashes={name:hashlib.sha256((ROOT/'core'/name).read_bytes()).hexdigest() for name in ('audit_log.py','audit_safety.py','storage_core.py')}
destination.write_text(json.dumps({'status':'passed','results':results,'tested_source_sha256':code_hashes,'test_directory':str(directory),'root_cause_of_original_incident':'unknown'},ensure_ascii=False,indent=2),encoding='utf-8')
shutil.copytree(directory,ROOT/'new_safety_evidence',ignore=shutil.ignore_patterns('*.sqlite','*.clone'),dirs_exist_ok=True)
print('audit/database guard checks passed',len(results))
