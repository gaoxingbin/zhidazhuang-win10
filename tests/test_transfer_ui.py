"""Exercise the actual transfer buttons using isolated synthetic profiles."""
from pathlib import Path
from unittest.mock import patch
import json,sys,tempfile,time
from decimal import Decimal
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT),str(ROOT/'core')]
from app_controller import Controller
from backup_core import file_sha256
from complete_transfer import complete_fingerprint
from desktop_app import Desktop
import tkinter as tk
with tempfile.TemporaryDirectory() as temporary:
    home=Path(temporary);old=Controller(home/'old');old.record('P',25);old.append_virtual(75);old.save_preview(123,'闲')
    source=old.ledger.path;archive=Path(old.backup_now()['path']);old.close(False);old.workspace.audit.close();expected=complete_fingerprint(source);digest=file_sha256(source)
    root=tk.Tk();app=Desktop(root,home/'new');errors=[];messages=[]
    app.messagebox.showerror=lambda title,message,**kwargs:errors.append(message)
    app.messagebox.showinfo=lambda title,message,**kwargs:messages.append(message)
    def pump():
        end=time.monotonic()+120
        while app.busy or app.controller is None:
            root.update();time.sleep(.01)
            if time.monotonic()>end:raise RuntimeError('UI operation timeout')
        root.update()
        assert not errors,errors
    pump();root.geometry('1600x900');root.update()
    assert app.core_current.winfo_rootx()<app.asset_panel.winfo_rootx()<app.core_history.winfo_rootx()
    assert app.bet_controls.master is app.asset_panel.master
    assert app.bet_controls.grid_info()['columnspan']==3  # Original B/P control placement retained.
    assert app.bet_controls.winfo_rooty()>=app.asset_panel.winfo_rooty()+app.asset_panel.winfo_height()
    with patch('complete_transfer.legacy_source',return_value=home/'old'/'active.json'),patch('tkinter.messagebox.askyesno',return_value=True):app.import_complete();pump()
    assert app.view['state']['S']==1 and Decimal(app.view['funds'])==Decimal('1975.00') and app.view['virtual']['target']=='75'
    assert app.bet.get()=='123' and app.direction.get()=='闲'
    assert file_sha256(source)==digest
    # Calls are submitted on the single controller thread.
    app.submit(lambda:complete_fingerprint(app.controller.ledger.path),lambda result:messages.append(result),'verify');pump()
    assert messages[-1]==expected
    with patch('tkinter.filedialog.askdirectory',return_value=str(home/'export')):app.backup();pump()
    assert list((home/'export').glob('*.zip'))
    app.close()
    deadline=time.monotonic()+120
    while not getattr(app,'ui_closed',False):
        root.update();time.sleep(.01)
        assert time.monotonic()<deadline
    app.executor.shutdown(wait=True)
    app.controller.workspace.audit.close()
    import gc
    gc.collect()
(ROOT/'delivery_reports'/'v0511-transfer-ui.json').write_text(json.dumps({'status':'passed','checks':['current-assets-history positions','record buttons below center assets','real import handler','all table fingerprint equality','money and virtual target','preview preferences','export handler','source unchanged'],'scope':sys.platform+' native Tk with synthetic data only'},ensure_ascii=False,indent=2),encoding='utf-8')
print('complete transfer UI passed')
