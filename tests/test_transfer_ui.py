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
    assert tuple(app.tree['displaycolumns'])==('count','result','bet','profit','round','end')
    assert app.history_popup.state()=='withdrawn'
    assert app.tools_popup.state()=='withdrawn'
    app.tools_popup.deiconify();root.update()
    import_buttons=[w for w in app.tools_popup.winfo_children()[0].winfo_children() if hasattr(w,'cget') and w.winfo_class()=='TButton' and w.cget('text')=='自动导入旧版']
    assert len(import_buttons)==1
    with patch('complete_transfer.legacy_source',return_value=home/'old'/'active.json'),patch('tkinter.messagebox.askyesno',return_value=True):import_buttons[0].invoke();pump()
    assert app.view['state']['S']==1 and Decimal(app.view['funds'])==Decimal('1975.00') and app.view['virtual']['target']=='75'
    assert app.bet.get()=='123' and app.direction.get()=='闲'
    assert file_sha256(source)==digest
    # Calls are submitted on the single controller thread.
    app.submit(lambda:complete_fingerprint(app.controller.ledger.path),lambda result:messages.append(result),'verify');pump()
    actual=messages[-1]
    # The dated-turnover extension may add only its own independent objects.
    allowed={'turnover_periods','turnover_stamps','turnover_one_active','turnover_stamp_insert','sqlite_autoindex_turnover_periods_1','sqlite_autoindex_turnover_stamps_1'}
    filtered={k:v for k,v in actual.items() if k not in ('turnover_periods','turnover_stamps')}
    filtered['_database_objects']=[row for row in actual['_database_objects'] if row[1] not in allowed]
    assert filtered==expected,'Original imported tables/settings changed'
    assert actual['turnover_stamps']['rows']==0  # Legacy dates remain unknown, not fabricated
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
(ROOT/'delivery_reports'/'v0522-transfer-ui.json').write_text(json.dumps({'status':'passed','checks':['compact original columns and history popup','import button in existing More Functions popup','real import handler','all table fingerprint equality','money and virtual target','preview preferences','export handler','source unchanged'],'scope':sys.platform+' native Tk with synthetic data only'},ensure_ascii=False,indent=2),encoding='utf-8')
print('complete transfer UI passed')
