"""Actual Tk buttons, old-row display, both correction paths, overview and restore."""
from pathlib import Path
import json,sys,tempfile,time,traceback
from decimal import Decimal as D
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT),str(ROOT/'core')]
import edition
edition.DIRECTION='P';edition.NAME='只打闲81858-18'
import tkinter as tk
from desktop_app import Desktop,replace_history_controller
root=tk.Tk();app=Desktop(root,tempfile.mkdtemp());errors=[];stage=0;deadline=time.monotonic()+180
app.messagebox.showerror=lambda title,message,**kwargs:errors.append(str(message))
def shown():return [str(app.tree.item(i,'values')[1]) for i in app.tree.get_children()]
def check(funds,results):
    assert D(app.view['funds'])==D(funds),(stage,app.view['funds'])
    assert shown()==list(results),(stage,shown())
def finish(status,error=None):
    report=dict(status=status,platform=sys.platform,error=error,checks=['old Player row displayed as B','actual B/P buttons','full Player payouts','displayed row colors','Player preview direction','overview labels and counts','selected-row correction','global-count correction','selected deletion','backup restore and reopen'])
    destination=ROOT/'delivery_reports/result-notation-native.json';destination.parent.mkdir(exist_ok=True)
    destination.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(report,ensure_ascii=False))
    app.executor.shutdown(wait=True);root.destroy()
    if status!='passed':raise SystemExit(1)
def drive():
    global stage
    if errors:return finish('failed','; '.join(errors))
    if time.monotonic()>deadline:return finish('failed','deadline')
    if app.busy or not app.controller or not hasattr(app,'view') or app.history_pending:root.after(30,drive);return
    try:
        if stage==0:
            assert app.direction.get()=='闲'
            assert [b.cget('text') for b in app.record_buttons]==['闲赢 B','庄输 P']
            def old():return app.controller.record('P',15),app.controller.batch_rows()
            app.submit(old,lambda data:(app.render(data[0]),app.render_rows(data[1])),'legacy test')
        elif stage==1:
            check(2015,'B');app.bet.set('15');app.record_buttons[1].invoke()
        elif stage==2:
            check(2000,'BP');assert app.view['state']['E']=='B'
            app.record_buttons[0].invoke()
        elif stage==3:
            check(2015,'BPB');assert app.view['state']['E']=='P'
            for iid,code in zip(app.tree.get_children(),'BPB'):assert app.tree.item(iid,'tags')==(code,)
            from desktop_history_ui import summary_window
            summary_window(app)
        elif stage==4:
            window=app.summary_windows[-1][0]
            tree=next(w for w in window.winfo_children() if w.winfo_class()=='Treeview')
            assert tree.item('banker','values')==('历史庄P口数','1')
            assert tree.item('player','values')==('历史闲B口数','2')
            assert tree.item('player_rate','values')[1]=='66.67%'
            window.destroy();app.tree.selection_set(app.tree.get_children()[1])
            def fill_edit():
                w=next(w for w in root.winfo_children() if w.winfo_class()=='Toplevel' and w.title().startswith('修改第'))
                combo=next(c for c in w.winfo_children() if c.winfo_class()=='TCombobox')
                assert combo.get()=='P';combo.set('B')
                entry=next(c for c in w.winfo_children() if c.winfo_class()=='TEntry');entry.delete(0,'end');entry.insert(0,'20')
                next(c for c in w.winfo_children() if c.winfo_class()=='TButton' and c.cget('text')=='备份并更正').invoke()
            root.after(50,fill_edit);app.edit_selected()
        elif stage==5:
            check(2050,'BBB')
            with patch('tkinter.simpledialog.askinteger',return_value=1),patch('tkinter.simpledialog.askstring',side_effect=['P','10']),patch.object(app.messagebox,'askyesno',return_value=True):app.correct_history()
        elif stage==6:
            check(2025,'PBB');app.tree.selection_set(app.tree.get_children()[1])
            with patch('desktop_history_ui.review_table',return_value=True):app.delete_selected()
        elif stage==7:
            check(2005,'PB')
            def archive():
                assert app.controller.self_check(True)['status']=='passed'
                return app.controller.backup_now()['path']
            def restore(path):
                old=app.controller
                app.submit(lambda:replace_history_controller(old,lambda:old.workspace.restore_backup(path)),app.replaced,'restore test')
            app.submit(archive,restore,'backup test')
        elif stage==8:
            check(2005,'PB');finish('passed');return
        stage+=1;root.after(30,drive)
    except Exception:finish('failed',traceback.format_exc())
root.after(30,drive);root.mainloop()
