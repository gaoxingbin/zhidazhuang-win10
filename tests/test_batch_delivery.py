"""Synthetic 2500/5000 boundary, native table and crash-recovery checks."""
from pathlib import Path
from decimal import Decimal
from unittest.mock import patch
import json,sys,tempfile,subprocess,threading,queue,os
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'core'))
from app_controller import Controller
from desktop_app import Desktop
from version_policy import APP_NAME,EXCEL_STANDARD,RELEASE_RECORD_LIMIT
from automatic_batches import AutomaticLedger

if len(sys.argv)>1 and sys.argv[1]=='crash':
    c=Controller(sys.argv[2])
    def interrupt(*args,**kwargs):
        print('READY',flush=True);sys.stdin.buffer.read(1)
        raise AssertionError('parent should terminate child')
    with patch('backup_core.publish_new',side_effect=interrupt):
        c.record('B',100,request_id='boundary-5000')
    raise AssertionError('child not interrupted')

directory=Path(tempfile.mkdtemp(prefix='zdb-batch-delivery-'))
c=Controller(directory/'profile');checks=[]
def passed(name):
    checks.append(name)
    (ROOT/'批次切换最终验收.json').write_text(json.dumps({'status':'running','checks':checks},ensure_ascii=False,indent=2),encoding='utf-8')
def valid(n):
    s=c.snapshot()
    p=n//97
    assert s['state']['S']==n and s['state']['K']==n-2*p and s['state']['R']==1
    assert Decimal(s['funds'])==Decimal(30000)+(n//1000)*95
    assert s['virtual']['target']=='200' and s['virtual']['round']==1
    assert s['tiers']['current'][0]=='45' and s['tiers']['history'][0]=='77'
    return s
def record(n):return c.record('P' if n%97==0 else 'B',100 if n%1000==0 else '')
c.set_initial(30000);c.set_tiers([45,100,200,300],[77,100,200,300])
c.append_virtual(123);c.append_virtual(77)
for n in range(1,2500):record(n)
before=valid(2499)
with patch('automatic_batches.backup',side_effect=OSError('injected archive write failure')):
    record(2500)
s=valid(2500)
assert s['backup_blocked'] and s['input_batch']==1 and len(c.batch_rows()['rows'])==2500
try:c.record('B','')
except ValueError:pass
else:raise AssertionError('record accepted before archive verified')
passed('2500 archive write failure keeps committed history, full page and blocks new input')
with patch.object(AutomaticLedger,'verify_existing',side_effect=ValueError('injected restore verification failure')):
    assert c.retry_backup()['status']=='failed'
assert c.snapshot()['backup_blocked'] and len(c.batch_rows()['rows'])==2500
passed('archive exists but verification failure does not open an empty page')
c.close(False);c=Controller(directory/'profile')
valid(2500);assert not c.blocked and c.batch_rows()['batch']==2 and c.batch_rows()['rows']==[]
assert len(c.batch_rows(1)['rows'])==2500
passed('restart verifies pending archive, opens blank batch2 and retains batch1')
record(2501);valid(2501)
assert c.batch_rows()['rows'][0]['count']==2501
passed('2501 first row carries real funds, history difference, virtual target and independent tiers')
for n in range(2502,5000):record(n)
valid(4999);c.close(False)
child=subprocess.Popen([sys.executable,__file__,'crash',str(directory/'profile')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
q=queue.Queue();threading.Thread(target=lambda:q.put(child.stdout.readline()),daemon=True).start()
try:
    ready=q.get(timeout=120)
    if ready.strip()!='READY':raise AssertionError('child failed before intended interruption: '+ready+child.stderr.read())
finally:
    child.kill();child.wait(timeout=30)
c=Controller(directory/'profile');valid(5000)
assert not c.blocked and c.batch_rows()['batch']==3 and c.batch_rows()['rows']==[]
assert len(c.batch_rows(1)['rows'])==2500 and len(c.batch_rows(2)['rows'])==2500
passed('forced termination after 5000 commit before archive publication recovers and verifies on restart')
record(5001);valid(5001)
assert c.batch_rows()['rows'][0]['count']==5001
assert c.ledger.store.db.execute('SELECT COUNT(*) FROM events WHERE valid=1').fetchone()[0]==5001
passed('5001 first row and all 5001 history records remain continuous')
# Exercise the actual native Tk table renderer, using generated data only.
import tkinter as tk
from tkinter import ttk
root=tk.Tk();root.withdraw()
view=Desktop.__new__(Desktop);view.batch=tk.StringVar(root);view.tree=ttk.Treeview(root,columns=list(range(10)),show='headings')
view.render_rows(c.batch_rows(1));assert len(view.tree.get_children())==2500
view.render_rows({'batch':2,'rows':[]});assert view.batch.get()=='2' and not view.tree.get_children()
view.render_rows(c.batch_rows());assert view.batch.get()=='3' and len(view.tree.get_children())==1
assert int(view.tree.item(view.tree.get_children()[0],'values')[0])==5001
root.destroy()
passed('native Tk table clears only displayed rows and shows correct first global hand')
assert APP_NAME=='只打庄300万口' and EXCEL_STANDARD=='只打庄主版' and RELEASE_RECORD_LIMIT==3000000
iss=(ROOT/'build/installer.iss').read_text(encoding='utf-8')
# 81858-1 must be independently installable without reusing the original
# 81858 v0.522 AppId or directory. These are candidate metadata checks only.
assert 'AppName=只打庄81858-1（加权平均独立版）' in iss
assert 'DefaultGroupName=只打庄81858-1 加权平均独立版' in iss
assert 'B8F18581-8185-4858-9302-202610248161' in iss
assert 'BAFC8B7E-8185-4858-9302-202610238160' not in iss
assert '42817BDF-AF3D-479F-8D30-346020260522' not in iss and 'F08CFB58-B4A3-4D5F-AD6E-CAB277221031' not in iss and 'DB67190E-8224-57A1-A64B-F8305D60D522' not in iss and 'EBBF9809-C5E0-4C80-9279-6AF597F68DB2' not in iss and '26955EEB-F656-4A46-B161-91FB1B6547D0' not in iss
assert 'ZhiDaZhuang81858-1-Weighted-v0522' in iss
assert 'ZhiDaZhuang81858-v0522' not in iss
passed('81858-1 installer identity isolated from original 81858; original engine/3m capacity unchanged')
c.close(False)
(ROOT/'批次切换最终验收.json').write_text(json.dumps({'status':'passed','checks':checks,'scope':'Windows native Tk and synthetic 5001 hands; not Windows10 client acceptance','directory':str(directory)},ensure_ascii=False,indent=2),encoding='utf-8')
print('batch delivery checks passed',len(checks))

