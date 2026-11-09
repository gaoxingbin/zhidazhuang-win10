"""Exercise the docked startup layout and the visible manual-addition path."""
from pathlib import Path
from decimal import Decimal
import sys, tempfile, time
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'core')]
import tkinter as tk
from desktop_app import Desktop

with tempfile.TemporaryDirectory(prefix='81858-55-linkage-') as directory:
    root=tk.Tk();app=Desktop(root,Path(directory)/'data')
    # Exercise tall user windows even on the hosted runner's 768px display.
    root.maxsize(4000,3000)
    def settle():
        deadline=time.monotonic()+90
        while app.busy or app.controller is None or not hasattr(app,'view'):
            root.update();time.sleep(.02)
            assert time.monotonic()<deadline,'Operation timed out'
        for _ in range(12):root.update();time.sleep(.02)
        while getattr(app,'dashboard_font_fitting',False):
            root.update();time.sleep(.02)
            assert time.monotonic()<deadline,'Font fitting timed out'
    def visible(widget):
        assert widget.winfo_ismapped()
        x=widget.winfo_rootx();y=widget.winfo_rooty()
        assert x>=root.winfo_rootx() and x+widget.winfo_width()<=root.winfo_rootx()+root.winfo_width()+2,(widget.cget('text'),root.winfo_width(),x-root.winfo_rootx(),widget.winfo_width())
        assert root.winfo_containing(x+widget.winfo_width()//2,y+widget.winfo_height()//2)==widget
    try:
        settle()
        assert all(app.ui_fonts[key].cget('weight')=='bold' for key in ('base','core_value','preview_value','stats','preview_label','core_label','record_button'))
        assert abs(root.winfo_width()-max(340,round(root.winfo_screenwidth()/3)))<=2
        for width,height in ((340,713),(540,713),(340,854),(540,854),(640,854),(640,1025),(754,1025),(1540,854),(540,854)):
            root.geometry(f'{width}x{height}+0+0');settle()
            assert app.dashboard_layout=='nine-cells'
            assert len(app.summary_cells)==9
            assert abs(app.panes.sashpos(0)/app.panes.winfo_height()-.25)<.01
            print('DEFAULT_FONT',width,height,app.dashboard_font_increase,app.dashboard_font_diagnostics,flush=True)
            for cell in app.summary_cells.values():
                assert cell.winfo_rooty()+cell.winfo_height()<=app.tree.winfo_rooty(),(width,cell.winfo_y(),cell.winfo_height(),cell.winfo_rooty()+cell.winfo_height()-app.tree.winfo_rooty())
            for widget in [*app.dashboard_virtual_actions.values(),*app.feature_hubs.buttons.values(),*app.record_buttons,app.borrowed_note_entry]:visible(widget)
            visible(app.dashboard_zoom_button)
            visible(app.dashboard_finish_button)
            for target in (.40,.25):
                app.dashboard_zoom_button.invoke();settle()
                assert abs(app.panes.sashpos(0)/app.panes.winfo_height()-target)<.01
                for cell in app.summary_cells.values():
                    assert cell.winfo_rooty()+cell.winfo_height()<=app.tree.winfo_rooty()
                    def inside(parent):
                        for child in parent.winfo_children():
                            if child.winfo_ismapped():
                                assert child.winfo_rootx()+child.winfo_width()<=cell.winfo_rootx()+cell.winfo_width()+1,(width,height,target,child.winfo_class())
                                inside(child)
                    inside(cell)
                visible(app.dashboard_zoom_button)
                print('FONT_FIT',width,height,target,app.dashboard_font_increase)
                if width>=640 and height>=1000:assert app.dashboard_font_increase>=2
        # The dashboard exposes the original c=1 ordinary-round switch.
        app.record('P');settle()
        saved_count=app.view['state']['S'];saved_funds=app.view['funds']
        app.dashboard_finish_button.invoke();settle()
        assert app.manual.get() and app.dashboard_finish_text.get()=='结束：1'
        assert app.view['state']['S']==saved_count and app.view['funds']==saved_funds
        app.dashboard_finish_button.invoke();settle()
        assert not app.manual.get() and app.dashboard_finish_text.get()=='结束：0'
        app.dashboard_finish_button.invoke();app.record('P');settle()
        assert app.view['state']['Y']=='手动提前结算' and app.view['state']['R']==2
        assert not app.manual.get() and app.dashboard_finish_text.get()=='结束：0'
        app.borrowed_note_value.set('540');app.save_borrowed_note();settle()
        from borrowed_note import read_note
        assert read_note(Path(directory)/'data')=='540'
        captured=[]
        app.messagebox.showinfo=lambda title,text,**kwargs:captured.append(text)
        app.asset_source_button.invoke()
        assert '累计存取款净额' in captured[-1]
        # Add through the actual grey-area shortcut and its confirmation button.
        funds=app.view['funds'];state=app.view['state']
        before=Decimal(str(app.view['virtual']['combined_added']))
        app.dashboard_virtual_actions['＋追加'].invoke();root.update()
        app.quick_virtual_amount.set('100')
        def find_button(parent,text):
            for child in parent.winfo_children():
                if child.winfo_class()=='TButton' and child.cget('text')==text:return child
                found=find_button(child,text)
                if found:return found
        find_button(app.quick_virtual_dialog,'确认追加').invoke();settle()
        assert Decimal(str(app.virtual_added_text.get()))==before+100
        assert Decimal(str(app.view['virtual']['combined_added']))==before+100
        assert app.view['funds']==funds and app.view['state']==state
        # Clear through the same visible shortcut, preserving the automatic part.
        app.messagebox.askyesno=lambda *args,**kwargs:True
        app.dashboard_virtual_menu.invoke('归零');settle()
        assert Decimal(str(app.view['virtual']['manual_added']))==0
        assert Decimal(app.virtual_added_text.get())==Decimal(str(app.view['virtual']['auto_added']))
        assert app.view['funds']==funds and app.view['state']==state
        print('LATEST55_STARTUP_LAYOUT_AND_GREY_AREA_LINKAGE_PASSED')
    finally:
        settle();app.close()
        deadline=time.monotonic()+60
        while not getattr(app,'ui_closed',False) and time.monotonic()<deadline:
            root.update();time.sleep(.02)
        if app.controller:app.controller.workspace.audit.close()

