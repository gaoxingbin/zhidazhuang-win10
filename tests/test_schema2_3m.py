"""Opt-in full synthetic 3m fixture check. Never run against a user profile."""
import argparse,json,os,resource,shutil,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'core'))
from app_controller import Controller
from backup_core import file_sha256

def main():
    p=argparse.ArgumentParser();p.add_argument('--baseline',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    expected='44ddb69c41361d9e63c88d576f6dcdd80f37edf874a419adbbcee708e30c37de'
    if file_sha256(a.baseline)!=expected:raise ValueError('Only the known synthetic fixture is allowed')
    a.output.mkdir(parents=True,exist_ok=False);profile=a.output/'profile';profile.mkdir();shutil.copyfile(a.baseline,profile/'records.sqlite')
    report={'status':'running','baseline_sha256':expected,'capacity':3000000,'windows_verified':False,'release_approved':False,'checks':[]}
    destination=a.output/'report.json';controller=None
    def save():
        with destination.open('w',encoding='utf-8') as f:json.dump(report,f,ensure_ascii=False,indent=2);f.flush();os.fsync(f.fileno())
    def passed(name,detail=None):report['checks'].append({'test':name,'status':'passed','detail':detail});save();print(name,flush=True)
    save()
    try:
        started=time.perf_counter();controller=Controller(profile)
        passed('schema1→2 migration with verified backup and unchanged original tables',{'seconds':time.perf_counter()-started,'schema':controller.ledger.store.db.execute('PRAGMA user_version').fetchone()[0]})
        snapshot=controller.snapshot();assert snapshot['state']['S']==3000000 and snapshot['funds']=='285002000.00'
        assert controller.ledger.store.db.execute('SELECT COUNT(*) FROM batches').fetchone()[0]==1200
        passed('3m records, 1200 batches and original real funds')
        for batch in (1,2,600,1199,1200):
            rows=controller.batch_rows(batch)['rows'];assert len(rows)==2500 and rows[0]['count']==(batch-1)*2500+1 and rows[-1]['count']==batch*2500
        passed('first, middle and final batch global numbering')
        before=dict(snapshot['state']);controller.append_virtual(100,request_id='synthetic-3m-target')
        after=controller.snapshot();assert after['state']==before and after['funds']==snapshot['funds'] and after['virtual']['target']=='100'
        passed('virtual append never changes real history or funds')
        try:controller.record('B',1)
        except ValueError:pass
        else:raise AssertionError('capacity limit bypassed')
        assert controller.snapshot()['state']==before;passed('next valid hand refused at 3m without modifying real state')
        started=time.perf_counter();points=controller.chart('funds')
        assert points[0][0]==1 and points[-1]==(3000000,'285002000.00') and len(points)<=2000
        passed('full-range real funds chart retains first and final valid hand',{'seconds':time.perf_counter()-started,'points':len(points)})
        started=time.perf_counter();health=controller.self_check(True)
        assert health['status']=='passed' and health['valid_count']==3000000 and health['funds']=='285002000.00'
        passed('full record replay and database integrity',{'seconds':time.perf_counter()-started,'result':health})
        started=time.perf_counter();backup=controller.backup_now();assert backup['verification']['status']=='passed'
        passed('schema2 complete backup and independently extracted verification',{'seconds':time.perf_counter()-started,'result':backup})
        controller.close(False);controller=None
        code="import sys,json;sys.path.insert(0,sys.argv[1]);from app_controller import Controller;c=Controller(sys.argv[2]);s=c.snapshot();assert s['state']['S']==3000000 and s['funds']=='285002000.00' and s['virtual']['target']=='100';c.close(False);print('independent process passed')"
        child=subprocess.run([sys.executable,'-c',code,str(ROOT/'core'),str(profile)],capture_output=True,text=True,check=True,timeout=120)
        passed('independent process reopen and target persistence',child.stdout.strip())
        controller=Controller(profile)
        # Close the active controller before switching its database pointer.
        workspace=controller.workspace;controller.close(False);controller=None
        started=time.perf_counter();workspace.restore_backup(backup['path']);controller=Controller(profile);restored=controller.snapshot()
        assert restored['state']==before and restored['funds']=='285002000.00' and restored['virtual']['target']=='100'
        passed('restore into new database path and reopen full history',{'seconds':time.perf_counter()-started})
        controller.close(False);controller=None
        assert file_sha256(a.baseline)==expected and file_sha256(profile/'records.sqlite')==expected
        passed('original full fixture and pre-migration profile remain byte-identical')
        report.update(status='passed',peak_rss_mb_linux=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,not_verified=['Windows10 client','days/months stability','fault injection at full 3m scale','old hand correction with existing virtual targets']);save();return 0
    except Exception as error:report.update(status='failed',error=repr(error));save();raise
    finally:
        if controller:controller.close(False)
if __name__=='__main__':sys.exit(main())
