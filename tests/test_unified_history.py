"""Independent arithmetic and staged edit contracts, generated fixtures only."""
from pathlib import Path
from decimal import Decimal,ROUND_HALF_UP
import json,sys,tempfile
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'core'))
from app_controller import Controller
from history_edit import prepare_edit,finish_edit,verify_replay
from backup_core import file_sha256
base=Path(tempfile.mkdtemp(prefix='zdb-unified-history-'));checks=[]
def revise(c,edits=None,deletes=(),confirm=True):
    w=c.workspace;c.close(False);old=w.active_path();digest=file_sha256(old)
    plan=prepare_edit(w,edits,deletes,'automatic fixture')
    if plan['requires_confirmation']:
        try:finish_edit(w,plan['ticket'])
        except ValueError:pass
        else:raise AssertionError('ambiguous targets silently moved')
    finish_edit(w,plan['ticket'],confirm_virtual=confirm)
    assert file_sha256(old)==digest
    result=Controller(w.root);assert result.self_check(True)['status']=='passed';verify_replay(result.ledger.path)
    return result,plan
def arithmetic(c):
    banker=0;count=0;profit=Decimal(0);cash=Decimal(0)
    for raw,valid in c.ledger.store.db.execute('SELECT payload,valid FROM events ORDER BY id'):
        p=json.loads(raw);cash+=Decimal(str(p.get('u') or 0))
        if valid:
            count+=1;banker+=int(p['a']=='B');v=Decimal(str(p.get('b') or 0))
            profit+=(v*Decimal('.95')).quantize(Decimal('.01'),rounding=ROUND_HALF_UP) if p['a']=='B' else -v
    s=c.snapshot();assert s['state']['S']==count and s['state']['J']==banker and s['state']['K']==2*banker-count
    assert Decimal(s['state']['L'])==profit and Decimal(s['funds'])==Decimal(s['virtual']['initial'])+profit+cash

c=Controller(base/'reset');c.append_virtual(60);c.append_virtual(50);c.append_virtual(100)
c.record('B',210);c.record('P','1.10');s=c.snapshot()
assert Decimal(s['funds'])==Decimal('2198.40') and Decimal(s['virtual']['assets'])==2000 and s['virtual']['target']=='0'
assert sum(Decimal(r['amount']) for r in c.virtual.rows())==210
c.record('B',100,manual=True);assert Decimal(c.snapshot()['virtual']['assets'])==2095
c.reset_virtual();assert Decimal(c.snapshot()['virtual']['assets'])==2000 and c.snapshot()['state']['K']==1
c.close(False);checks.append('natural/manual virtual reset uses initial base; real assets and all 210 targets retained')

c=Controller(base/'edits')
for n in range(30):
    c.record('P' if n%5==4 else 'B',10,manual=n==20)
    if n in (4,14,24):c.append_virtual(50)
c.record(None,cash=100)
eid=c.batch_rows()['rows'][12]['id'];original_count=c.snapshot()['state']['S']
c,p=revise(c,{eid:{'b':'0.00'}});assert c.snapshot()['state']['S']==original_count and c.snapshot()['virtual']['target']=='50';arithmetic(c);checks.append('13th stake becomes zero and B/P still counts with virtual history')
c,p=revise(c,{eid:{'a':'P','b':'12.34'}});assert next(r for r in c.batch_rows()['rows'] if r['id']==eid)['bet']==12.34;arithmetic(c);checks.append('13th B/P and decimal-string stake correction with explicit virtual ownership review')
c,p=revise(c,deletes=[eid]);assert c.snapshot()['state']['S']==29;arithmetic(c);checks.append('13th deletion renumbers all following hands; cash retained')
ids=[r['id'] for r in c.batch_rows()['rows']][2:12];c,p=revise(c,deletes=ids);assert c.snapshot()['state']['S']==19;arithmetic(c);checks.append('delete ten contiguous hands')
ids=[r['id'] for r in c.batch_rows()['rows']][::4];c,p=revise(c,deletes=ids);arithmetic(c);checks.append('delete discontiguous selected hands')
ids=[r['id'] for r in c.batch_rows()['rows']][-3:];c,p=revise(c,deletes=ids);arithmetic(c);checks.append('undo last N hands')
assert c.ledger.store.db.execute('SELECT COUNT(*) FROM virtual_entries').fetchone()[0]==3
w=c.workspace;c.close(False);old=w.active_path();digest=file_sha256(old)
eid=__import__('sqlite3').connect(old).execute('SELECT id FROM events WHERE valid=1 LIMIT 1').fetchone()[0]
for phase in ('after_backup','after_replay'):
    def fail(p):
        if p==phase:raise OSError('injected '+phase)
    try:prepare_edit(w,{eid:{'b':1}},hook=fail)
    except OSError:pass
    else:raise AssertionError('failure not injected')
    assert w.active_path()==old and file_sha256(old)==digest
plan=prepare_edit(w,{eid:{'b':1}})
def fail(p):
    if p=='after_activation':raise OSError('injected activation')
try:finish_edit(w,plan['ticket'],confirm_virtual=True,hook=fail)
except OSError:pass
else:raise AssertionError('activation failure not injected')
assert w.active_path()==old and file_sha256(old)==digest;checks.append('backup/replay/activation faults preserve original database')
report={'status':'passed','checks':checks,'scope':'generated data; not Windows physical power loss'}
(ROOT/'统一整改历史业务测试.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print('unified history passed',len(checks))
