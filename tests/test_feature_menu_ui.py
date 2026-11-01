"""Native functional checks of the unified menu, not just button existence."""
from pathlib import Path
from decimal import Decimal as D
from unittest.mock import patch
import argparse,json,sys,tempfile,time,traceback
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT),str(ROOT/'core')]


def run(direction):
    import edition
    edition.DIRECTION=direction
    edition.NAME='只打闲81858-B' if direction=='P' else '只打庄81858-18'
    import tkinter as tk
    from desktop_app import Desktop
    from feature_menu import FEATURES
    root=tk.Tk();app=Desktop(root,tempfile.mkdtemp(prefix='81858-menu-ui-'))
    errors=[];checks=[];deadline=time.monotonic()+180
    app.messagebox.showerror=lambda title,message,**kw:errors.append(str(message))
    root.report_callback_exception=lambda kind,value,tb:errors.append(''.join(traceback.format_exception(kind,value,tb)))
    def wait(condition=lambda:not app.busy):
        while True:
            root.update()
            if errors:raise AssertionError(errors)
            if condition():return
            if time.monotonic()>deadline:raise TimeoutError('menu UI deadline')
            time.sleep(.003)
    def child(title):return next(w for w in root.winfo_children() if w.winfo_class()=='Toplevel' and w.title()==title)
    def buttons(window):return [w for w in window.winfo_children() if w.winfo_class()=='TButton']
    try:
        wait(lambda:app.controller is not None and hasattr(app,'view') and not app.busy)
        assert root.title()==edition.NAME
        ui=app.modification_ui;ui.draw_banner()
        texts=[ui.banner.itemcget(i,'text') for i in ui.banner.find_all() if ui.banner.type(i)=='text']
        assert texts==['只打闲81858' if direction=='P' else '只打庄81858','定盘令']
        checks.append('edition title and unchanged brand above discipline')
        menu=app.feature_menu;menu.show();root.update_idletasks()
        assert app.tools_popup.title()=='更多功能'
        assert len(app.menu_entries)==34 and len(menu.buttons)==34
        assert [key for _,key,_ in app.menu_entries][:7]==['goal','distribution','virtual','zero','reset','next_round','tie']
        for n,(_,key,label) in enumerate(FEATURES,1):assert menu.buttons[key].cget('text')==str(n)+'. '+label
        assert all('修改一' not in b.cget('text') for b in menu.buttons.values())
        menu.buttons['next_round'].invoke();assert app.manual.get()
        menu.buttons['next_round'].invoke();assert not app.manual.get()
        checks.append('single numbered deduplicated menu; virtual group and next-round order')
        menu.buttons['virtual'].invoke();wait()
        manager=app.virtual_manager;tree=manager.manager_tree
        assert manager.title()=='虚拟追加管理'
        app.virtual_history();wait();assert app.virtual_manager is manager
        before=D(app.view['funds'])
        with patch('tkinter.simpledialog.askstring',return_value='100'):manager.manager_buttons['add'].invoke()
        wait(lambda:not app.busy and D(app.view['virtual']['manual_target'])==100 and len(tree.get_children())==1)
        rid=tree.get_children()[0];tree.selection_set(rid)
        with patch('tkinter.simpledialog.askstring',return_value='120'),patch.object(app.messagebox,'askyesno',return_value=True):manager.manager_buttons['edit'].invoke()
        wait(lambda:not app.busy and D(app.view['virtual']['manual_target'])==120 and D(str(tree.item(rid)['values'][4]))==120)
        tree.selection_set(rid)
        with patch.object(app.messagebox,'askyesno',return_value=True):manager.manager_buttons['revoke'].invoke()
        wait(lambda:not app.busy and D(app.view['virtual']['manual_target'])==0 and not tree.get_children())
        with patch('tkinter.simpledialog.askstring',return_value='80'):manager.manager_buttons['add'].invoke()
        wait(lambda:not app.busy and D(app.view['virtual']['manual_target'])==80)
        with patch.object(app.messagebox,'askyesno',return_value=True):menu.buttons['zero'].invoke()
        wait(lambda:not app.busy and D(app.view['virtual']['manual_target'])==0 and not tree.get_children())
        assert D(app.view['funds'])==before
        checks.append('manager add/edit/revoke and separate zero refresh; real funds unchanged')
        with patch('tkinter.simpledialog.askstring',return_value='80'):manager.manager_buttons['add'].invoke()
        wait(lambda:not app.busy and D(app.view['virtual']['manual_target'])==80 and len(tree.get_children())==1)
        with patch.object(app.messagebox,'askyesno',return_value=True):menu.buttons['reset'].invoke()
        wait(lambda:not app.busy and D(app.view['virtual']['manual_target'])==0)
        assert D(app.view['funds'])==before and tree.get_children()
        checks.append('original virtual-only reset retains real account and virtual history')
        menu.buttons['goal'].invoke();window=child('预盈设置')
        entries=[w for w in window.winfo_children() if w.winfo_class()=='TEntry']
        for entry,value in zip(entries,['2000','3000']):entry.delete(0,'end');entry.insert(0,value)
        buttons(window)[0].invoke();wait(lambda:not app.busy and not window.winfo_exists())
        assert app.view['modification']['settings']['current.goal']=='2000'
        assert app.view['modification']['settings']['history.goal']=='3000'
        menu.buttons['tiers'].invoke();window=child('四档注码区间')
        entries=[w for w in window.winfo_children() if w.winfo_class()=='TEntry']
        values=['15','85','200','250','20','100','300','400']
        for entry,value in zip(entries,values):entry.delete(0,'end');entry.insert(0,value)
        buttons(window)[0].invoke();wait(lambda:not app.busy and not window.winfo_exists())
        assert app.view['tiers']['current']==values[:4] and app.view['tiers']['history']==values[4:]
        assert D(app.view['funds'])==before
        checks.append('menu goal and independent tiers dialogs save and recalculate')
        for key in ('distribution','average','dynamic','interval','capital','returns','wage'):
            menu.buttons[key].invoke();root.update_idletasks();assert ui.details.winfo_exists()
            ui.side.set('历史累计');root.update_idletasks();assert ui.selected_side()=='history'
            assert '下风20口：本档新增 3000' in ui.text.get('1.0','end')
            ui.side.set('当前回合')
        checks.append('all new-statistics entries reach shared data panel; localized side selector')
        ui.details.destroy();ui.details=None
        menu.buttons['preview'].invoke();preview=child('下一口输赢预览');assert D(app.view['funds'])==before
        preview.destroy();manager.destroy()
        for symbol in 'BBBP':
            app.bet.set('15');app.record(symbol);wait()
        expected=before+(D(30) if direction=='P' else D('27.75'))
        assert D(app.view['funds'])==expected and app.view['state']['S']==4
        checks.append('recording still works after closing manager/dialogs; B/P settlement retained')
        menu.buttons['statistics'].invoke();assert app.history_popup.state()!='withdrawn'
        menu.buttons['clock'].invoke();assert ui.clock_open
        menu.show();assert menu.values['goal'].get()=='当前 2000；历史 3000'
        assert '更多功能'==app.tools_popup.title()
        checks.append('history and clock entries open; menu values refresh live')
        def close():app.controller.close(False);app.controller.workspace.audit.close()
        app.executor.submit(close).result()
        return {'status':'passed','direction':direction,'name':edition.NAME,'menu_entries':len(FEATURES),'checks':checks,'physical_windows10':'not_verified'}
    finally:
        app.executor.shutdown(wait=True);root.destroy()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--direction',choices=['B','P'],required=True);args=parser.parse_args()
    try:result=run(args.direction)
    except BaseException:result={'status':'failed','direction':args.direction,'error':traceback.format_exc()}
    output=ROOT/'delivery_reports'/('feature-menu-'+args.direction+'-ui.json');output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False))
    if result['status']!='passed':raise SystemExit(1)
