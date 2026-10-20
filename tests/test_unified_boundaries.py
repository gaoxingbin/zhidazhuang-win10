"""Synthetic cross-batch correction, ownership and interrupted-publish tests."""
from pathlib import Path
import json,queue,subprocess,sys,tempfile,threading
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'core'))
from app_controller import Controller
from history_edit import prepare_edit,finish_edit,verify_replay
from backup_core import file_sha256
from upgrade_core import Workspace
if len(sys.argv)>1:
    w=Workspace(sys.argv[1]);phase=sys.argv[2]
    def stop(p):
        if p==phase:print('READY',flush=True);sys.stdin.read(1)
    plan=prepare_edit(w,{13:{'a':'P'}},hook=stop)
    finish_edit(w,plan['ticket'],confirm_virtual=True,hook=stop)
    raise AssertionError('child should be terminated')
base=Path(tempfile.mkdtemp(prefix='zdb-boundaries-'));checks=[]
c=Controller(base/'batch')
for n in range(5001):
    c.record('B',0 if n%7 else 10)
    if n in (2498,2499,2500,4999):c.append_virtual(25)
assert c.snapshot()['input_batch']==3 and len(c.batch_rows()['rows'])==1
assert c.snapshot()['virtual']['target']=='100'
w=c.workspace;c.close(False);source=w.active_path();digest=file_sha256(source)
plan=prepare_edit(w,{2499:{'b':0},2501:{'a':'P'}},[2500,5000],'cross-batch fixture')
assert plan['requires_confirmation']
finish_edit(w,plan['ticket'],confirm_virtual=True)
c=Controller(w.root);assert c.snapshot()['state']['S']==4999 and c.snapshot()['input_batch']==2
assert len(c.batch_rows(1)['rows'])==2500 and len(c.batch_rows(2)['rows'])==2499
assert c.snapshot()['virtual']['target']=='100'
assert c.ledger.store.db.execute('SELECT COUNT(*) FROM batches').fetchone()[0]==1
assert file_sha256(source)==digest and c.self_check(True)['status']=='passed';verify_replay(c.ledger.path)
c.record('B',0);assert c.snapshot()['input_batch']==3 and not c.batch_rows()['rows']
c.record('P',0);assert c.batch_rows()['rows'][0]['count']==5001
c.close(False);checks.append('cross-batch deletion/re-archive: continuous count, all virtual targets retained')
c=Controller(base/'merge');c.record('B',100);c.append_virtual(60);c.record('P',10);c.record('B',100);c.append_virtual(50)
w=c.workspace;c.close(False);source=w.active_path();digest=file_sha256(source)
p=prepare_edit(w,{2:{'a':'B'}},reason='merge natural rounds')
assert p['requires_confirmation'] and len(p['virtual_entry_mapping'])==2
finish_edit(w,p['ticket'],approve=False);assert w.active_path()==source and file_sha256(source)==digest
p=prepare_edit(w,{2:{'a':'B'}},reason='confirmed merge');finish_edit(w,p['ticket'],confirm_virtual=True)
c=Controller(w.root);assert c.snapshot()['virtual']['target']=='110';assert len(c.virtual.rows())==2;c.close(False)
checks.append('natural-boundary merge preserves virtual entries; cancel leaves source byte-identical')
c=Controller(base/'legacy');c.record('B',20);c.append_virtual(60);c.record('P',10);c.record('B',20)
with c.ledger.store.db:c.ledger.store.db.execute('DELETE FROM virtual_entry_anchors')
w=c.workspace;c.close(False);p=prepare_edit(w,{2:{'a':'B'}})
assert p['requires_confirmation'] and p['virtual_entry_mapping'][0]['legacy_missing_anchor']
finish_edit(w,p['ticket'],approve=False);checks.append('legacy missing anchors require explicit review')
c=Controller(base/'crash')
for n in range(30):c.record('B',10)
c.append_virtual(100);w=c.workspace;c.close(False)
for phase in ('after_backup','after_replay','after_activation'):
    for repeat in range(2):
        original=w.active_path();digest=file_sha256(original)
        child=subprocess.Popen([sys.executable,__file__,str(w.root),phase],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
        messages=queue.Queue();threading.Thread(target=lambda:messages.put(child.stdout.readline()),daemon=True).start()
        try:line=messages.get(timeout=90)
        except queue.Empty:child.kill();child.wait();raise RuntimeError('child checkpoint timed out')
        if line.strip()!='READY':raise RuntimeError(child.stderr.read())
        child.kill();child.wait(timeout=10);w=Workspace(w.root)
        assert w.active_path()==original and file_sha256(original)==digest
        reopened=Controller(w.root);assert reopened.snapshot()['state']['S']==30 and reopened.snapshot()['virtual']['target']=='100';reopened.close(False)
checks.append('six independent-process terminations recover untouched source')
(ROOT/'统一整改跨批与中断测试.json').write_text(json.dumps({'status':'passed','checks':checks,'limits':['synthetic records','process termination, not physical power loss']},ensure_ascii=False,indent=2),encoding='utf-8')
print('unified boundaries passed',len(checks))
