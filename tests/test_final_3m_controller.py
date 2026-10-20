from pathlib import Path
import hashlib,json,shutil,sys,tempfile,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'core'))
from app_controller import Controller
from backup_core import file_sha256
baseline=Path(sys.argv[1]).resolve();digest=file_sha256(baseline)
assert digest=='44ddb69c41361d9e63c88d576f6dcdd80f37edf874a419adbbcee708e30c37de'
directory=Path(tempfile.mkdtemp(prefix='zdb-final-controller-3m-'));shutil.copyfile(baseline,directory/'records.sqlite')
sources={str(p.relative_to(ROOT)):file_sha256(p) for p in (ROOT/'core').glob('*.py')}
report={'status':'running','directory':str(directory),'tested_source_sha256':sources,'baseline_sha256':digest,'windows_verified':False}
def save():(ROOT/'本轮最终300万录入层与备份测试.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
save()
try:
    controller=Controller(directory);before=controller.snapshot()['state']
    try:controller.record('B',100)
    except ValueError:pass
    else:raise AssertionError('3m cap not enforced')
    assert controller.snapshot()['state']==before
    start=time.perf_counter();result=controller.backup_now();seconds=time.perf_counter()-start
    assert result['verification']['status']=='passed' and result['verification']['valid_count']==3000000 and result['verification']['funds']=='285002000.00'
    report['backup']={'seconds':seconds,'result':result};report['capacity_gate']='passed';save()
    controller.close(False)
    assert file_sha256(baseline)==digest
    assert sources=={str(p.relative_to(ROOT)):file_sha256(p) for p in (ROOT/'core').glob('*.py')}
    report['baseline_unchanged']=True;report['status']='passed';save()
    print('final 3m controller/current source/backup passed',seconds,flush=True)
except BaseException as error:report['status']='failed';report['error']=repr(error);save();raise
