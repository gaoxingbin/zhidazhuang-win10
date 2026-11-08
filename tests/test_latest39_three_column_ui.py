"""81858-39 Tk smoke test: three-by-three dashboard and current-round asset popup."""
from pathlib import Path
import sys, tempfile, time
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'core')]
import tkinter as tk
from desktop_app import Desktop
from display_rounding import whole

with tempfile.TemporaryDirectory(prefix='81858-39-native-') as folder:
    root=tk.Tk()
    app=Desktop(root,Path(folder)/'banker38')
    errors=[]
    app.messagebox.showerror=lambda title,message,**kwargs:errors.append((title,message))
    try:
        limit=time.monotonic()+90
        while app.busy or app.controller is None or not hasattr(app,'view'):
            root.update()
            time.sleep(.02)
            assert time.monotonic()<limit,'startup timeout'
        root.geometry('1500x900+0+0')
        for _ in range(15):
            root.update();time.sleep(.02)
        assert not errors,errors
        assert root.title()=='只打庄81858-39'
        # Three actual columns, with two vertical line widgets between them.
        a=app.current_panel;b=app.preview_panel;c=app.assets_panel
        l=app.summary_divider;r=app.summary_divider_right
        assert all(w.winfo_ismapped() for w in (a,b,c,l,r))
        assert a.winfo_rootx()<l.winfo_rootx()<b.winfo_rootx()<r.winfo_rootx()<c.winfo_rootx()
        assert l.winfo_height()>45 and r.winfo_height()>45
        assert all(app.sides['current'][key].get() for key in ('count','bp','diff','rate','average','interval','profit'))
        assert all(app.preview_totals[k].get() for k in ('win','loss'))
        assert app.modification_ui.banner.winfo_ismapped()
        assert app.modification_ui.dragon_icon.width()>0
        assert app.modification_ui.tiger_icon.width()>0
        assert app.modification_ui.reference_plaque.width()>0
        # The dynamic-mode switch remains the original two-choice UI.
        panel=app.modification_ui.dynamic_panel
        assert panel.frame.winfo_ismapped()
        assert panel.frame.grid_info()['row']==1
        assert panel.frame.grid_info()['column']==2
        assert panel.count_arrow.winfo_ismapped() and panel.amount_arrow.winfo_ismapped()
        assert app.dynamic_mode_label.get() in ('注码动态：','资金动态：')
        # The original asset rows and buttons remain available under 当前回合.
        assert app.current_assets_button.winfo_ismapped()
        assert app.current_assets_window.state()=='withdrawn'
        assert len(app.asset_rows)==8
        assert not app.asset_rows[0][2].winfo_ismapped()
        assert not app.finish_money_button.winfo_ismapped()
        assert not app.quick_virtual_button.winfo_ismapped()
        app.current_assets_button.invoke()
        root.update()
        assert app.current_assets_window.state()!='withdrawn'
        assert all(row[2].winfo_ismapped() for row in app.asset_rows)
        assert app.finish_money_button.winfo_ismapped()
        assert app.quick_virtual_button.winfo_ismapped()
        assert app.borrowed_note_entry.winfo_ismapped()
        assert '注' in app.max_available_text.get() or app.max_available_text.get().startswith('未记录')
        app.current_assets_button.invoke()
        root.update()
        assert app.current_assets_window.state()=='withdrawn'
        assert not app.asset_rows[0][2].winfo_ismapped()
        assert app.downwind_window.state()=='withdrawn'
        # 加权平均负 fold exposes editable stake tiers AND preserved peak history.
        app.modification_ui.toggle_average_history()
        root.update()
        assert app.modification_ui.average_window.winfo_ismapped()
        assert len(app.tiers['current'])==4
        app.modification_ui.toggle_average_history()
        assert not app.modification_ui.average_window or not app.modification_ui.average_window.winfo_exists()
        # Existing core keeps the new downwind observations independent of funds.
        from core.modification_one import Summary
        from decimal import Decimal
        sample=Summary()
        for hand in ('P','P','B','P'):
            sample.record(hand,Decimal('-15') if hand=='P' else Decimal('14.25'))
        assert sample.view()['money_hands']==4
        assert sample.view()['money_max_downwind']==-2
        opposite=Summary()
        for hand in ('B','B','P','B'):
            opposite.record(hand,Decimal('14.25') if hand=='B' else Decimal('-15'))
        assert opposite.view()['money_max_downwind']==0
        assert opposite.view()['money_max_upwind']==2
        assert sample.view()['money_hands']==opposite.view()['money_hands']
        # Virtual addition is always visible, using the original accounting total.
        old=app.view['funds']
        def append_and_snapshot():
            app.controller.append_virtual('125')
            return app.controller.snapshot()
        assert app.submit(append_and_snapshot,app.render,'正在验证虚拟追加……')
        deadline=time.monotonic()+45
        while app.busy:
            root.update()
            time.sleep(.02)
            assert time.monotonic()<deadline,'virtual addition verification timeout'
        root.update()
        assert app.view['funds']==old
        assert app.virtual_added_text.get()==whole(app.view['virtual']['combined_added'])
        assert app.virtual_added_text.get()!='—'
        assert app.downwind_hands_text.get().startswith('本回合已打口数：')
        # The more-functions area still owns the editable four-tier entries.
        assert len(app.tiers['current'])==4
        assert app.more_extra.winfo_exists()
        assert '四档注码区间与保存' in [label for _,_,label in __import__('feature_menu_latest').FEATURES]
        # On a large desktop window give the B/P table most of the vertical room.
        for _ in range(10):root.update();time.sleep(.02)
        fraction=app.panes.sashpos(0)/max(1,app.panes.winfo_height())
        assert .16<=fraction<=.38,f'header size unexpected: {fraction:.3f}'
        assert app.tree.winfo_ismapped()
        assert app.record_vertical_scrollbar.winfo_ismapped()
        try:
            from native_capture import capture
            dest=ROOT/'delivery_reports'/'81858-39-three-column-native.png'
            capture(root,dest)
            print('WINDOWS_SCREENSHOT='+str(dest))
        except Exception as error:
            print('SCREENSHOT_UNAVAILABLE='+str(error))
        print('81858_39_THREE_COLUMN_NATIVE_PASSED',round(fraction,3))
    finally:
        # The SQLite controller was created on the executor thread.
        # Close it through Desktop.close(), never on Tk's main thread.
        if root.winfo_exists() and not getattr(app,'ui_closed',False):
            deadline=time.monotonic()+45
            while app.busy and time.monotonic()<deadline:
                root.update();time.sleep(.02)
            app.close()
            while not getattr(app,'ui_closed',False) and time.monotonic()<deadline:
                root.update();time.sleep(.02)
        if not getattr(app,'ui_closed',False):
            app.executor.shutdown(wait=True)
            if root.winfo_exists():root.destroy()
        # Windows cannot delete an open audit log. Controller.close() closes
        # the ledger, whereas Workspace.audit has its own file descriptor.
        if app.controller and hasattr(app.controller,'workspace'):
            app.controller.workspace.audit.close()
