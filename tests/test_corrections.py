from pathlib import Path
import hashlib,json,shutil,sqlite3,sys,tempfile
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'core'))
from application_core import Ledger
from ledger_engine import zero
from upgrade_core import Workspace
from backup_core import file_sha256
from dynamic_controls import Controls
directory=Path(tempfile.mkdtemp(prefix='zdb-corrections-'));results=[]
workspace=Workspace(directory/'profile');ledger=workspace.open_ledger();events=[]
Controls(ledger).set_tier('history',1,77)
for n in range(5003):
    event={'a':'B' if n%5 else 'P','b':100,'c':1 if n in (2499,4999) else 0,'u':20 if n==2501 else 0}
    if n==2497:event={'a':None,'b':None,'u':-50}
    events.append(event);ledger.record(str(n),event)
ledger.close();old=workspace.active_path();old_hash=file_sha256(old)
outcome=workspace.correct_event(2500,'P',45,'自动跨批错口修改测试')
assert file_sha256(old)==old_hash and outcome['verification']['status']=='passed'
results.append('修改前完整库及备份保留')
expected=Ledger(directory/'expected.sqlite')
for n,event in enumerate(events):
    if n==2500:event=dict(event,a='P',b=45)
    expected.record(str(n),event)
expected.close()
actual=sqlite3.connect(workspace.active_path());oracle=sqlite3.connect(directory/'expected.sqlite')
assert actual.execute('SELECT id,payload,state,global_count,valid FROM events ORDER BY id').fetchall()==oracle.execute('SELECT id,payload,state,global_count,valid FROM events ORDER BY id').fetchall()
assert actual.execute('SELECT * FROM batches').fetchall()==oracle.execute('SELECT * FROM batches').fetchall()
assert actual.execute("SELECT value FROM configuration WHERE key='history.tier1'").fetchone()==('77',)
assert actual.execute('SELECT COUNT(*) FROM correction_history').fetchone()==(1,)
actual.close();oracle.close();results.extend(['跨2500/5000边界逐字段与全新原引擎重放一致','回合/资金存取/批末状态全部重新接续','左右设置及修改审计保留'])
for phase in ('after_backup','after_replay','after_activation'):
    current=workspace.active_path();digest=file_sha256(current)
    def fail(value):
        if value==phase:raise OSError('injected '+phase)
    try:workspace.correct_event(1,'P',50,hook=fail)
    except OSError:pass
    else:raise AssertionError('expected failure')
    assert workspace.active_path()==current and file_sha256(current)==digest
    results.append('更正失败安全回退_'+phase)
for count,result in [(99999,'B'),(1,'T')]:
    try:workspace.correct_event(count,result)
    except ValueError:pass
    else:raise AssertionError('bad correction accepted')
results.append('不存在口数及和局删除请求拒绝改写')
hashes={str(path.relative_to(ROOT)):hashlib.sha256(path.read_bytes()).hexdigest() for path in [ROOT/'core/corrections.py',ROOT/'core/ledger_engine.py']}
(ROOT/'本轮错口修改测试.json').write_text(json.dumps({'status':'passed','tests':results,'tested_source_sha256':hashes,'directory':str(directory),'limits':['当前支持修改已有有效口的B/P及注额；不删除记录、不插入历史口','大库早期错口修改性能尚未测量']},ensure_ascii=False,indent=2),encoding='utf-8')
shutil.copytree(directory/'profile/audit',ROOT/'correction_audit',dirs_exist_ok=True)
print('correction checks passed',len(results))
