"""Automatic first-start transfer, locked source retry, and original 0.1 rows."""
from pathlib import Path
from decimal import Decimal as D
import sys,tempfile,time,json
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT),str(ROOT/'core')]
from desktop_app import boot,Desktop
from edition import PROFILE,DIRECTION
from startup_transfer import find_previous
from file_guard import WriterLock
from display_rounding import whole,ledger_amount
import tkinter as tk

assert whole('0.1')=='0' and ledger_amount('0.1')=='0.1'
assert ledger_amount('-0.10')=='-0.1' and ledger_amount('0')=='0'
assert ledger_amount('75.5')=='76'
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
    parent=Path(td);prefix=PROFILE.rsplit('-',1)[0]
    old=parent/(prefix+'-51');empty=parent/(prefix+'-52');target=parent/PROFILE
    c=boot(old,auto_import=False)
    bad='P' if DIRECTION=='B' else 'B'
    c.modification.set_reserve_budget('45000');c.append_virtual('100')
    for _ in range(3):c.record(bad,'0.1')
    expected=c.snapshot();database=c.ledger.path;c.close(False);c.workspace.audit.close()
    e=boot(empty,auto_import=False);e.close(False);e.workspace.audit.close()
    assert Path(find_previous(target)['source']).parent==old
    # A running old version must not be copied unsafely or silently skipped.
    with WriterLock(database):
        try:boot(target,auto_import=True)
        except RuntimeError as error:assert '关闭旧版' in str(error)
        else:raise AssertionError('Active source must stop startup migration')
    assert json.loads((target/'startup-import.json').read_text())['status']=='pending'
    c=boot(target,auto_import=True)
    now=c.snapshot();assert now['state']==expected['state'] and now['funds']==expected['funds']
    assert now['virtual']==expected['virtual']
    assert now['modification']['current']['reserve']==expected['modification']['current']['reserve']
    assert c.startup_import_result['count']==3
    c.record(bad,'0.1');c.close(False);c.workspace.audit.close()
    # Later activity in an old version cannot overwrite a continued new ledger.
    c=boot(old,auto_import=False)
    for _ in range(2):c.record(bad,'0.1')
    c.close(False);c.workspace.audit.close()
    c=boot(target,auto_import=True);assert c.snapshot()['state']['S']==4
    c.close(False);c.workspace.audit.close()
    root=tk.Tk();app=Desktop(root,target)
    try:
        deadline=time.monotonic()+90
        while app.busy or app.controller is None or not hasattr(app,'row_by_id'):
            root.update();time.sleep(.02);assert time.monotonic()<deadline
        for _ in range(10):root.update();time.sleep(.02)
        for row_id in app.row_by_id:
            values=app.tree.item(row_id,'values')
            assert values[2]=='0.1' and values[3]=='-0.1',values
        print('LATEST55_AUTO_CONTINUATION_AND_01_NATIVE_DISPLAY_PASSED',DIRECTION)
    finally:
        app.close();deadline=time.monotonic()+60
        while not getattr(app,'ui_closed',False) and time.monotonic()<deadline:root.update();time.sleep(.02)
        if app.controller:app.controller.workspace.audit.close()

