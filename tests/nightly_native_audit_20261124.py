"""Isolated native UI audit of a pinned released 81858 edition."""
import sys,json,tempfile,time
from pathlib import Path
from decimal import Decimal
from unittest.mock import Mock
rootdir=Path.cwd()
sys.path[:0]=[str(rootdir),str(rootdir/'core')]
import tkinter as tk
from desktop_app import Desktop
from result_symbols import actual_result
from edition import NAME,DIRECTION

output=Path(sys.argv[1]);output.parent.mkdir(parents=True,exist_ok=True)
root=tk.Tk();folder=tempfile.TemporaryDirectory(prefix='81858-nightly-synthetic-',ignore_cleanup_errors=True)
app=Desktop(root,folder.name);app.six_model_ui.disable_autofill_for_legacy_smoke=True
errors=[];app.messagebox.showerror=lambda title,message,**kw:errors.append(str(message))
stage=[0];deadline=time.monotonic()+180;result={'status':'failed','edition':NAME,'checks':[]};done=[False]
def finish(ok,error=None):
    if done[0]:return
    done[0]=True;result['status']='passed' if ok else 'failed'
    if error:result['error']=str(error)
    output.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    app.ui_closed=True;app.executor.shutdown(wait=False);root.destroy()
def check():
    if done[0]:return
    try:
        if time.monotonic()>deadline:raise AssertionError('native audit timeout')
        if app.busy or not app.controller or not hasattr(app,'view'):
            root.after(50,check);return
        if stage[0]==0:
            assert app.view['state']['S']==0
            app.bet.set('wrong');app.record_buttons[0].invoke()
        elif stage[0]==1:
            assert errors,'invalid input must report an error'
            assert app.view['state']['S']==0
            assert not app.busy and all(str(w.cget('state'))=='normal' for w in app.record_buttons)
            result['checks'].append('invalid amount releases busy state and B/P buttons')
            errors.clear();app.bet.set('0');app.record_buttons[0].invoke();app.record_buttons[0].invoke()
        elif stage[0]==2:
            assert not errors,errors
            assert app.view['state']['S']==1
            assert all(str(w.cget('state'))=='normal' for w in app.record_buttons)
            result['checks'].append('zero stake accepted; rapid double click records once')
            app.bet.set('0.1');app.record_buttons[1].invoke()
        elif stage[0]==3:
            assert not errors,errors
            assert app.view['state']['S']==2
            assert Decimal(str(app.view['funds']))==Decimal('1999.9')
            rows=list(app.row_by_id.values())
            assert Decimal(str(rows[-1]['bet']))==Decimal('0.1')
            displayed=app.tree.item(app.tree.get_children()[-1],'values')
            assert Decimal(str(displayed[2]))==Decimal('0.1')
            assert Decimal(str(displayed[3]))==Decimal('-0.1')
            result['checks'].append('0.1 remains exact in ledger, display and real funds')
            app.refresh()
        elif stage[0]==4:
            assert not errors,errors
            assert app.view['state']['S']==2
            root.withdraw();root.update_idletasks();root.deiconify();app.refresh()
        elif stage[0]==5:
            assert app.view['state']['S']==2
            assert all(str(w.cget('state'))=='normal' for w in app.record_buttons)
            result['checks'].append('refresh and window hide/restore preserve count and usable buttons')
            def duplicate():
                c=app.controller;raw=actual_result('P',DIRECTION)
                v1=c.record(raw,'0.1',request_id='nightly-repeat-synthetic')
                v2=c.record(raw,'0.1',request_id='nightly-repeat-synthetic')
                assert v1['state']['S']==v2['state']['S']==3
                assert v1['funds']==v2['funds']
                return v2,c.batch_rows()
            app.submit(duplicate,lambda data:(app.render(data[0]),app.render_rows(data[1])),'Audit duplicate receipt')
        elif stage[0]==6:
            assert not errors,errors
            assert app.view['state']['S']==3
            result['checks'].append('same request ID does not double count or double settle')
            app.submit(lambda:app.controller.close(False),lambda _:finish(True),'Close synthetic audit')
            return
        stage[0]+=1;root.after(70,check)
    except Exception as error:finish(False,repr(error))
root.after(50,check);root.mainloop()
print(json.dumps(result,ensure_ascii=False))
sys.exit(0 if result['status']=='passed' else 1)
