"""Explicit baseline input, fresh copy, read-only 3m validation, incremental reports."""
from pathlib import Path
import hashlib,json,shutil,subprocess,sys,tempfile,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'core'))
from backup_core import file_sha256
baseline=Path(sys.argv[1]).resolve()
expected='44ddb69c41361d9e63c88d576f6dcdd80f37edf874a419adbbcee708e30c37de'
assert file_sha256(baseline)==expected
fixture=Path(tempfile.mkdtemp(prefix='zdb-continuation-3m-'))/'records.sqlite';shutil.copyfile(baseline,fixture)
report={'status':'running','capacity':3000000,'baseline_sha256':expected,'fixture':str(fixture),'windows_verified':False,'checks':[]}
output=ROOT/'delivery_reports/独立接续复测.json'
def save():
    output.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
save()
try:
    for script in ('test_windows_delivery.py','test_desktop_actions.py','test_audit_safety.py','test_backup_space_and_validation.py','test_profile_restore.py'):
        start=time.perf_counter();p=subprocess.run([sys.executable,ROOT/'tests'/script],cwd=ROOT,capture_output=True,text=True,timeout=300)
        report['checks'].append({'script':script,'status':'passed' if p.returncode==0 else 'failed','seconds':time.perf_counter()-start,'stdout':p.stdout[-2000:],'stderr':p.stderr[-2000:]});save()
        if p.returncode:raise RuntimeError('Test failed: '+script)
    command="import sys,json;sys.path.insert(0,sys.argv[1]);from health_check import check_database;print(json.dumps(check_database(sys.argv[2],True)))"
    for round_no in range(2):
        p=subprocess.run([sys.executable,'-c',command,str(ROOT/'core'),str(fixture)],capture_output=True,text=True,check=True,timeout=300)
        result=json.loads(p.stdout)
        assert result['status']=='passed' and result['valid_count']==3000000 and result['funds']=='285002000.00'
        report['checks'].append({'independent_full_3m_round':round_no+1,'result':result});save();print('full 3m round passed',round_no+1,flush=True)
    assert file_sha256(fixture)==expected and file_sha256(baseline)==expected
    report.update(status='passed',original_unchanged=True,fixture_unchanged=True);save()
except BaseException as error:report.update(status='failed',error=repr(error));save();raise
