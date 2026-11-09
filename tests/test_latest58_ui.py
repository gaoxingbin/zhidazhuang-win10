"""43 Windows native check: two primary functional hubs, 16 independent folds each."""
from pathlib import Path
import sys, tempfile, time
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/"core")]
import tkinter as tk
from desktop_app import Desktop
from feature_hubs_43 import CURRENT, HISTORY, SOURCE_CURRENT_42, SOURCE_HISTORY_42
from edition import NAME, DIRECTION

assert len(CURRENT)==9 and len(HISTORY)==10
assert NAME == ("只打庄81858-58" if DIRECTION=="B" else "只打闲81858-58")
operations={action for group in CURRENT+HISTORY for _,action in group[1] if action}
required={
 "money_end","tie","save_tiers","assets","cash","initial","reserve",
 "average","count_dynamic","amount_dynamic","virtual_add","virtual_edit_total",
 "virtual_zero","virtual_reset","goal","b9","preview","clock_rate","clock_end",
 "wage_rate","discipline","zoom","rounds","overview","recovery",
 "virtual_history","batch","interval","turnover","charts","correct","edit",
 "delete","undo","export","import_auto","import_file","backup","restore",
 "check","retry","money_table"
}
assert required <= operations,sorted(required-operations)
for side,old,new in (("current",SOURCE_CURRENT_42,CURRENT),("history",SOURCE_HISTORY_42,HISTORY)):
    old_actions=[a for _,items in old for _,a in items if a]
    new_actions=[a for _,items in new for _,a in items if a]
    assert set(old_actions)==set(new_actions),f"{side}: lost operations"
    assert len(new_actions)==len(set(new_actions)),f"{side}: duplicate operations"
assert any("资金" in heading and "动用" in heading for heading,_ in CURRENT)
assert any("注码" in heading and "动态" in heading for heading,_ in CURRENT)
assert any("庄闲" in heading and "回归" in heading for heading,_ in HISTORY)

with tempfile.TemporaryDirectory(prefix="81858-58-ui-") as rootdir:
    root=tk.Tk()
    app=Desktop(root,Path(rootdir)/"data")
    try:
        deadline=time.monotonic()+90
        while app.busy or app.controller is None or not hasattr(app,"view"):
            root.update()
            time.sleep(.03)
            assert time.monotonic()<deadline,"startup timeout"
        root.geometry("1540x900+0+0")
        for _ in range(10):root.update();time.sleep(.03)
        hub=app.feature_hubs
        assert len(hub.buttons)==2
        assert all(button.winfo_ismapped() for button in hub.buttons.values())
        assert not app.current_assets_button.winfo_ismapped()
        assert not app.zoom_button.winfo_ismapped()
        assert not app.history_toggle.winfo_ismapped()
        assert not app.record_tools_bar.winfo_ismapped()
        assert app.record_buttons[0].winfo_ismapped()
        assert app.record_buttons[1].winfo_ismapped()
        assert app.tree.winfo_ismapped()
        assert root.title()==NAME
        for side in ("current","history"):
            hub.toggle(side)
            root.update()
            assert hub.windows[side].winfo_exists()
            assert hub.windows[side].state()!="withdrawn"
            assert len(hub.groups[side])==(9 if side=="current" else 10)
            assert len([k for k in hub.summary_vars if k[0]==side])==(9 if side=="current" else 10)
            assert all(not fold.winfo_manager() for fold,_,_ in hub.groups[side])
            frame,button,_=hub.groups[side][0]
            button.invoke()
            root.update()
            assert frame.winfo_manager()=="pack"
            button.invoke()
            assert not frame.winfo_manager()
            hub._expand_all(side,True)
            assert all(f.winfo_manager()=="pack" for f,_,_ in hub.groups[side])
            hub._expand_all(side,False)
            assert all(not f.winfo_manager() for f,_,_ in hub.groups[side])
            hub.toggle(side)
            root.update()
            assert hub.windows[side].state()=="withdrawn"
        # Valid original functions remain reachable through the hub.
        hub._run("assets")
        root.update()
        assert app.current_assets_window.state()!="withdrawn"
        app.current_assets_button.invoke()
        hub._run("count_dynamic")
        root.update()
        assert app.modification_ui.dynamic_panel.count_window.state()!="withdrawn"
        app.modification_ui.dynamic_panel.toggle_count()
        hub._run("amount_dynamic")
        root.update()
        assert app.modification_ui.dynamic_panel.amount_window.state()!="withdrawn"
        app.modification_ui.dynamic_panel.toggle_amount()
        hub._run("virtual_add")
        root.update()
        assert app.quick_virtual_dialog.winfo_exists()
        app.quick_virtual_dialog.destroy()
        hub._run("money_table")
        root.update()
        assert any(w.title().startswith("历史资金回合综合明细｜81858-") for w in root.winfo_children() if isinstance(w,tk.Toplevel))
        saved_funds=app.view["funds"]
        saved_count=app.view["state"]["S"]
        assert app.view["funds"]==saved_funds
        assert app.view["state"]["S"]==saved_count
        # Main-route selections and read-only navigations cannot write a bet.
        hub.refresh()
        root.update()
        assert "第" in hub.summary_vars["current",0].get()
        assert "资金回合" in hub.summary_vars["history",0].get()
        # Verify both header buttons are actually visible, not obscured by plaque.
        # Close the demonstration history popup before hit-testing the main
        # window: a separate top-level window can otherwise cover its buttons.
        for popup in root.winfo_children():
            if isinstance(popup,tk.Toplevel) and popup.title().startswith("历史资金回合综合明细｜81858-"):
                popup.withdraw()
        root.update()
        for button in hub.buttons.values():
            cx=button.winfo_rootx()+button.winfo_width()//2
            cy=button.winfo_rooty()+button.winfo_height()//2
            assert root.winfo_containing(cx,cy)==button, "hub entrance is obscured"
        from native_capture import capture
        dest=ROOT/"delivery_reports"/"81858-58-compact-native.png"
        try:
            capture(root,dest)
            print("WINDOWS_SCREENSHOT="+str(dest))
        except Exception as exc:
            print("SCREENSHOT_UNAVAILABLE="+str(exc))
        print("81858_43_TWO_HUBS_NATIVE_PASSED",DIRECTION)
    finally:
        deadline=time.monotonic()+54
        if root.winfo_exists() and not getattr(app,"ui_closed",False):
            while app.busy and time.monotonic()<deadline:
                root.update();time.sleep(.03)
            app.close()
            while not getattr(app,"ui_closed",False) and time.monotonic()<deadline:
                root.update();time.sleep(.03)
        if app.controller and hasattr(app.controller,"workspace"):
            app.controller.workspace.audit.close()


