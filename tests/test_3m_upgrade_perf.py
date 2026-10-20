from pathlib import Path
import json,resource,shutil,statistics,sys,tempfile,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'core'))
from upgrade_core import Workspace
from app_controller import Controller
from backup_core import file_sha256

baseline=Path(sys.argv[1]).resolve();original_hash=file_sha256(baseline)
if original_hash!='990d3266a7f1bdeb3a96fefbab44f377e509d8fe596d8e9168feb34e6ba6f2b7':raise ValueError('baseline hash mismatch')
directory=Path(tempfile.mkdtemp(prefix='zdb-3m-upgrade-perf-'));profile=directory/'profile';profile.mkdir()
shutil.copyfile(baseline,profile/'records.sqlite')
report={'status':'running','baseline_sha256':original_hash,'test_directory':str(directory),'windows_verified':False,'long_term_verified':False,'record_limit':3000000}
def save(): (ROOT/'300万升级容量与性能测试.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
save()
try:
    workspace=Workspace(profile);started=time.perf_counter();result=workspace.upgrade_to_current()
    assert result['record_limit']==3000000 and result['history_fingerprint']['events']['rows']==3000000 and result['history_fingerprint']['batches']['rows']==1200
    report['upgrade']={'seconds':time.perf_counter()-started,'result':result};save();print('3m staged upgrade passed',flush=True)
    started=time.perf_counter();controller=Controller(profile);report['open_seconds']=time.perf_counter()-started
    before=controller.snapshot()['state'].copy()
    try:controller.record('B','100')
    except ValueError:pass
    else:raise AssertionError('current release exceeded 3m')
    assert controller.snapshot()['state']==before
    report['capacity_gate']='passed; next valid record refused without altering history'
    timings=[]
    for index in range(20):
        batch=1+(index*67)%1200;started=time.perf_counter();page=controller.batch_rows(batch);timings.append(time.perf_counter()-started)
        assert len(page['rows'])==2500 and page['rows'][0]['count']==(batch-1)*2500+1 and page['rows'][-1]['count']==batch*2500
    report['batch_queries']={'samples':20,'rows_each':2500,'median_seconds':statistics.median(timings),'max_seconds':max(timings)};save()
    check=controller.self_check(True);assert check['status']=='passed' and check['valid_count']==3000000 and check['funds']=='285002000.00'
    report['full_self_check']=check;save();print('3m funds/history/self-check passed',flush=True)
    started=time.perf_counter();loops=0;samples=[];next_sample=0
    while time.perf_counter()-started<60:
        assert controller.snapshot()['state']['S']==3000000
        assert len(controller.batch_rows(1200)['rows'])==2500
        loops+=1;elapsed=time.perf_counter()-started
        if elapsed>=next_sample:
            samples.append({'seconds':elapsed,'peak_rss_mb':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024});next_sample+=10
        time.sleep(.02)
    report['read_soak']={'seconds':time.perf_counter()-started,'loops':loops,'samples':samples,'scope':'60-second read soak; not days/months stability proof'};save()
    started=time.perf_counter();verified=controller.backup_now();report['backup']={'seconds':time.perf_counter()-started,'result':verified}
    assert verified['verification']['status']=='passed'
    controller.close(False)
    assert file_sha256(baseline)==original_hash
    report['baseline_unchanged']=True;report['peak_rss_mb_linux']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024;report['status']='passed';save()
    print('3m upgrade/performance/backup tests passed',flush=True)
except Exception as error:report['status']='failed';report['error']=repr(error);save();raise
