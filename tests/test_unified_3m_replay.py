"""3m generated-data workload for schema3 history replay; never opens a user DB."""
from pathlib import Path
from decimal import Decimal
import ctypes,json,shutil,sqlite3,subprocess,sys,tempfile,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'core'))
from app_controller import Controller
from ledger_engine import step,zero
from history_edit import prepare_edit,finish_edit,verify_replay
from backup_core import file_sha256,restore
from health_check import check_database
base=Path(tempfile.mkdtemp(prefix='zdb-unified-3m-generated-'));report={'status':'running','capacity':3000000,'fixture':'newly generated deterministic 4B/1P mixed stress fixture; not the preserved original 3m archive','formal_database_opened':False,'windows10_client':False,'phase':'starting','timings':{},'checks':[]}
def memory():
    if sys.platform!='win32':return None
    from ctypes import wintypes
    class PMC(ctypes.Structure):
        _fields_=[('cb',wintypes.DWORD),('faults',wintypes.DWORD)]+[(x,ctypes.c_size_t) for x in ('peak_working','working','peak_paged','paged','peak_nonpaged','nonpaged','pagefile','peak_pagefile')]
    kernel=ctypes.WinDLL('kernel32',use_last_error=True);kernel.GetCurrentProcess.restype=wintypes.HANDLE
    psapi=ctypes.WinDLL('psapi',use_last_error=True);psapi.GetProcessMemoryInfo.argtypes=[wintypes.HANDLE,ctypes.POINTER(PMC),wintypes.DWORD]
    data=PMC();data.cb=ctypes.sizeof(data)
    if not psapi.GetProcessMemoryInfo(kernel.GetCurrentProcess(),ctypes.byref(data),data.cb):raise ctypes.WinError(ctypes.get_last_error())
    return round(data.peak_working/1048576,2)
def save(phase):
    report['phase']=phase;report['peak_working_set_mb']=memory()
    (ROOT/'统一整改300万完整重算测试.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(phase,flush=True)
def timed(name,action):
    start=time.perf_counter();value=action();report['timings'][name]=time.perf_counter()-start;save(name);return value
try:
    if shutil.disk_usage(base).free<12*1024**3:raise RuntimeError('Insufficient isolated test disk: 12GB free required; no user data touched')
    c=Controller(base/'profile');c.set_tiers([45,100,200,300],[77,120,400,800]);c.append_virtual(100);w=c.workspace;c.close(False);source=w.active_path()
    def generate():
        db=sqlite3.connect(source);db.execute('PRAGMA synchronous=FULL');db.execute('PRAGMA journal_mode=WAL');previous=zero();rows=[]
        payload_b={'a':'B','b':1,'c':0,'_rules':'20261020'}
        payload_p={'a':'P','b':1,'c':0,'_rules':'20261020'}
        raw_b=json.dumps(payload_b,ensure_ascii=False,sort_keys=True,allow_nan=False)
        raw_p=json.dumps(payload_p,ensure_ascii=False,sort_keys=True,allow_nan=False)
        try:
            for count in range(1,3000001):
                row=(count-1)%2500+11
                if row==11:previous['AE']=0
                payload,raw=(payload_p,raw_p) if count%5==0 else (payload_b,raw_b)
                state,valid=step(previous,payload,row,'2000');state['_input_row']=row
                saved=json.dumps(state,ensure_ascii=False,sort_keys=True,allow_nan=False)
                rows.append((count,'generated-'+str(count),raw,saved,count,1));previous=state
                if count%2500==0:
                    with db:
                        db.executemany('INSERT INTO events(id,request_id,payload,state,global_count,valid) VALUES(?,?,?,?,?,?)',rows)
                        db.execute('INSERT INTO batches VALUES(?,?,?,?,?)',(count//2500,count-2499,count,count,saved))
                    rows.clear()
                    if count%250000==0:report['generated_count']=count;save('generated-'+str(count))
            if db.execute('PRAGMA wal_checkpoint(TRUNCATE)').fetchone()[0]:raise RuntimeError('fixture checkpoint incomplete')
        finally:db.close()
    timed('generate_3m',generate)
    original=file_sha256(source);report['source_sha256']=original;report['source_bytes']=source.stat().st_size
    result=timed('initial_full_health',lambda:check_database(source,True))
    assert result['status']=='passed' and result['valid_count']==3000000 and Decimal(result['funds'])==Decimal('1682000.00')
    # Independent fixture oracle: 2.4M banker wins at 0.95 and 0.6M player losses at 1.
    assert Decimal(result['funds'])==Decimal('2000')+Decimal('2400000')*Decimal('.95')-Decimal('600000')
    db=sqlite3.connect(source);assert db.execute('SELECT COUNT(*) FROM batches').fetchone()[0]==1200;db.close()
    c=Controller(w.root)
    try:
        assert c.snapshot()['virtual']['target']=='100'
        before=c.snapshot()['state']
        try:c.record('B',0)
        except ValueError:pass
        else:raise AssertionError('capacity limit exceeded')
        assert c.snapshot()['state']==before
    finally:c.close(False)
    assert file_sha256(source)==original
    report['checks'].append('3m mixed 4B/1P hands (2.4m B, 0.6m P)/1200 batches; next hand refused; original generated source unchanged')
    plan=timed('backup_restore_full_replay_verify',lambda:prepare_edit(w,{13:{'a':'P','b':'12.34'}},[2500,5000],'generated full-capacity correction'))
    assert plan['requires_confirmation'] and plan['entries_preserved']==1
    timed('safe_activate',lambda:finish_edit(w,plan['ticket'],confirm_virtual=True))
    assert file_sha256(source)==original
    c=Controller(w.root);state=c.snapshot()['state'];view=c.snapshot()
    assert state['S']==2999998 and state['J']==2399999 and state['K']==1800000
    assert Decimal(state['L'])==Decimal('1679988.71') and Decimal(view['funds'])==Decimal('1681988.71')
    # Hand 13 B(0.95) -> P(-12.34): -13.29; delete two P(-1): +2.
    assert Decimal(state['L'])==(Decimal('2400000')*Decimal('.95')-Decimal('600000'))-Decimal('13.29')+Decimal('2')
    assert Decimal(view['virtual']['target'])==100 and Decimal(view['virtual']['assets'])==Decimal('1681888.71')
    assert c.ledger.store.db.execute('SELECT COUNT(*) FROM batches').fetchone()[0]==1199
    assert len(c.batch_rows(1200)['rows'])==2498
    report['checks'].append('hand13 B/P+stake edit and delete2500/5000: independently calculated count, money, targets and rebuilt batches agree')
    chart=timed('full_history_funds_chart',lambda:c.chart('funds'))
    assert chart[-1][0]==2999998 and Decimal(chart[-1][1])==Decimal('1681988.71') and len(chart)<=2000
    archive=timed('new_full_backup_and_restore_validation',c.backup_now)
    assert archive['verification']['status']=='passed'
    active=c.ledger.path;c.close(False);c=None;report['candidate_bytes']=active.stat().st_size
    destination=base/'independent-restore'/'records.sqlite'
    timed('independent_directory_restore',lambda:restore(archive['path'],destination))
    child_code="import json,sys;sys.path.insert(0,sys.argv[1]);from health_check import check_database;from history_edit import verify_replay;print(json.dumps({'health':check_database(sys.argv[2],True),'replay':verify_replay(sys.argv[2])}))"
    child=timed('independent_process_reopen_full_verify',lambda:subprocess.run([sys.executable,'-c',child_code,str(ROOT/'core'),str(destination)],capture_output=True,text=True,check=True,timeout=1800))
    reopened=json.loads(child.stdout);assert reopened['health']['status']=='passed' and reopened['health']['valid_count']==2999998 and reopened['replay']['status']=='passed'
    db=sqlite3.connect(destination);settings=dict(db.execute('SELECT key,value FROM configuration'))
    assert settings['current.tier1']=='45' and settings['history.tier1']=='77' and db.execute('SELECT amount FROM virtual_entries').fetchone()[0]=='100';db.close()
    assert file_sha256(source)==original
    report.update(status='passed',checks=report['checks']+['full backup restored into independent directory; separate process verifies every reconstructed state and real funds; personal settings and target retained'],limits=['Generated deterministic mixed 4B/1P workload measures capacity and replay; not a random 3m pattern or all possible round-reset cases','Preserved historical 3m archive not opened here','Windows Server runner is not Windows10 client','No physical USB unplug, power failure or days-long soak certification'])
    save('completed')
except BaseException as error:
    report.update(status='failed',error=repr(error));save('failed');raise
