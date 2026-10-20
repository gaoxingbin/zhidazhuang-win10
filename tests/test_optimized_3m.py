from pathlib import Path
import json,os,resource,shutil,sqlite3,subprocess,sys,tempfile,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'core'))
from backup_core import backup,restore,file_sha256,verify_archive
from audit_log import AuditLog,verify_audit
from health_check import check_database
baseline=Path(sys.argv[1]).resolve();digest=file_sha256(baseline)
assert digest=='44ddb69c41361d9e63c88d576f6dcdd80f37edf874a419adbbcee708e30c37de'
directory=Path(tempfile.mkdtemp(prefix='zdb-optimized-3m-'));audit=AuditLog(directory/'audit')
report={'status':'running','baseline_sha256':digest,'directory':str(directory),'windows_verified':False,'capacity':3000000}
def save():
    (ROOT/'本轮300万备份优化测试.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
save()
try:
    started=time.perf_counter();source_check=check_database(baseline,True)
    assert source_check['status']=='passed' and source_check['valid_count']==3000000 and source_check['funds']=='285002000.00'
    report['optimized_full_check']=source_check;save();print('optimized full check passed',flush=True)
    start=time.perf_counter();archive=directory/'optimized-full.zip';manifest=backup(baseline,archive,audit)
    backup_seconds=time.perf_counter()-start
    verified=verify_archive(archive,lambda path:check_database(path,True),audit=audit)
    assert verified['verification']['status']=='passed' and manifest['database_sha256']==digest
    report['optimized_backup_restore']={'seconds':time.perf_counter()-start,'backup_seconds':backup_seconds,'verify':verified,'archive':str(archive),'archive_bytes':archive.stat().st_size,'original_seconds':607.0329977870001}
    save();print('optimized backup and full restore verification passed',flush=True)
    target=directory/'independent-restore'/'records.sqlite';restore(archive,target,audit=audit)
    child=subprocess.run([sys.executable,'-c',"import sys,json;sys.path.insert(0,sys.argv[1]);from health_check import check_database;from backup_core import file_sha256;print(json.dumps({'check':check_database(sys.argv[2],False),'sha256':file_sha256(sys.argv[2])}))",str(ROOT/'core'),str(target)],capture_output=True,text=True,check=True)
    reopened=json.loads(child.stdout);assert reopened['check']['valid_count']==3000000 and reopened['sha256']==digest
    report['independent_process_reopen']=reopened;save()
    started=time.perf_counter();loops=0;memory=[]
    connection=sqlite3.connect(target.as_uri()+'?mode=ro',uri=True)
    while time.perf_counter()-started<180:
        first=1+((loops*2500)%3000000)
        rows=connection.execute('SELECT global_count FROM events WHERE valid=1 AND global_count BETWEEN ? AND ? ORDER BY global_count',(first,first+2499)).fetchall()
        assert len(rows)==2500 and rows[0][0]==first and rows[-1][0]==first+2499
        loops+=1
        if loops%30==1:memory.append({'seconds':time.perf_counter()-started,'peak_rss_mb_linux':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024})
        time.sleep(.1)
    connection.close();report['read_soak']={'seconds':time.perf_counter()-started,'loops':loops,'memory':memory,'long_term_verified':False}
    assert file_sha256(baseline)==digest and file_sha256(target)==digest
    report['baseline_unchanged']=True;report['audit_chain']=verify_audit(audit.path);audit.close()
    shutil.copytree(directory/'audit',ROOT/'optimized_3m_audit',dirs_exist_ok=True)
    report['status']='passed';save();print('optimized 3m safety/performance tests passed',flush=True)
except BaseException as error:
    report['status']='failed';report['error']=repr(error);save();raise
