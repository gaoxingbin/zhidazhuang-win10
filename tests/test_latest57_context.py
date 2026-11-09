"""57: selected B/P right-click retains 56 data and safely exposes edit/delete."""
import sys,time,tempfile
from pathlib import Path
from types import SimpleNamespace
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'core')]
import tkinter as tk
from desktop_app import Desktop
from edition import DIRECTION

with tempfile.TemporaryDirectory(prefix='81858-context57-') as tmp:
    root=tk.Tk();root.geometry('1250x950+0+0')
    app=Desktop(root,Path(tmp)/'data')
    def ready():
        deadline=time.monotonic()+90
        while app.busy or not hasattr(app,'view') or app.controller is None:
            root.update();time.sleep(.02)
            assert time.monotonic()<deadline,'timeout'
        for _ in range(5):root.update()
    try:
        ready()
        for bet in ('15','0.1','0.1'):
            app.bet.set(bet);app.record('P')
            ready()
        rows=app.tree.get_children()
        assert len(rows)==3,rows
        before=(app.view['state']['S'],app.view['funds'],app.view['state']['L'])
        old_goal=app.expected_profit.get()
        assert len(app.row_by_id)==3
        tree=app.tree
        tree.selection_set(rows[:2])
        tree.see(rows[0]);root.update_idletasks()
        def right(iid):
            bbox=tree.bbox(iid)
            assert bbox,('row not visible',iid)
            event=SimpleNamespace(y=bbox[1]+bbox[3]//2,x_root=tree.winfo_rootx()+bbox[0]+20,y_root=tree.winfo_rooty()+bbox[1]+8)
            menu=app.build_selected_context_menu(event)
            root.update_idletasks()
            assert menu is not None
            labels=[str(menu.entrycget(i,'label')) for i in range(menu.index('end')+1) if menu.type(i)=='command']
            return menu,labels
        menu,labels=right(rows[0])
        assert '复制区间统计' in labels
        assert any('区间统计' in x for x in labels)
        assert any('修改所选记录' in x for x in labels)
        assert any('删除所选记录（2口）'==x for x in labels),labels
        edit=[i for i in range(menu.index('end')+1) if menu.type(i)=='command' and '修改所选记录' in str(menu.entrycget(i,'label'))][0]
        assert menu.entrycget(edit,'state')=='disabled'
        assert set(tree.selection())==set(rows[:2])
        # Right-click another real row replaces stale selection with that hand.
        menu,labels=right(rows[2])
        assert tree.selection()==(rows[2],),(tree.selection(),rows[2])
        edit=[i for i in range(menu.index('end')+1) if menu.type(i)=='command' and '修改所选记录' in str(menu.entrycget(i,'label'))][0]
        assert menu.entrycget(edit,'state')=='normal'
        assert any('删除所选记录（1口）'==x for x in labels)
        # Menu display is read-only; actual editing requires the existing
        # separate edit confirmation + full database backup.
        after=(app.view['state']['S'],app.view['funds'],app.view['state']['L'])
        assert before==after,(before,after)
        # Small left nudge does not change the amount or form input.
        assert app.expected_profit_panel.winfo_exists()
        assert app.expected_profit.get()==old_goal
        # Title sits directly above the original red/gold plaque.
        banner=app.modification_ui.banner
        assert banner.find_withtag('edition-title')
        assert banner.find_withtag('cloud')
        title=banner.bbox('edition-title');plaque=banner.bbox('plaque')
        assert title[3]<=plaque[1]+4,(title,plaque)
        assert title[2]-title[0]<=(plaque[2]-plaque[0])*.55,(title,plaque)
        assert banner.itemcget(banner.find_withtag('edition-title')[0],'text')==('只打庄81858' if DIRECTION=='B' else '只打闲81858')
        print('LATEST57_RIGHT_CLICK_AND_ART_DATA_UNCHANGED_PASSED',DIRECTION,flush=True)
    finally:
        if app.controller and not getattr(app,'ui_closed',False):
            deadline=time.monotonic()+50
            while app.busy and time.monotonic()<deadline:root.update();time.sleep(.02)
            app.close()
            while not getattr(app,'ui_closed',False) and time.monotonic()<deadline:root.update();time.sleep(.02)
        try:
            if app.controller:app.controller.workspace.audit.close()
        except Exception:pass
