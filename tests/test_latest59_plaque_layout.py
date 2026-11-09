"""Native regression against 55: larger centered art/titles, unchanged numbers."""
from pathlib import Path
from types import ModuleType
import os, subprocess, sys, tempfile, time

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'core')]
import tkinter as tk
from desktop_app import Desktop
import desktop_layout

if os.environ.get('LAYOUT55_BASELINE'):
    previous_source=Path(os.environ['LAYOUT55_BASELINE']).read_text(encoding='utf-8')
else:
    previous_source=subprocess.check_output(
        ['git','show','eceaa06fec1cf247dfcabe1aae6e53df124894aa:desktop_layout.py'],
        cwd=ROOT).decode('utf-8')
previous=ModuleType('layout55_baseline')
exec(compile(previous_source,'layout55_baseline','exec'),previous.__dict__)
measurements={}

def center(widget):return widget.winfo_rootx()+widget.winfo_width()/2
def visible(root,widget):
    assert widget.winfo_ismapped()
    x=widget.winfo_rootx()+widget.winfo_width()//2
    y=widget.winfo_rooty()+widget.winfo_height()//2
    assert root.winfo_containing(x,y)==widget,('Covered control',widget)
def inside(parent,cell):
    for child in parent.winfo_children():
        if child.winfo_ismapped():
            assert child.winfo_rootx()+child.winfo_width()<=cell.winfo_rootx()+cell.winfo_width()+1,('Heading/number clipped',child)
            inside(child,cell)

for name,layout in [('56',previous),('59',desktop_layout)]:
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
        root=tk.Tk();app=object.__new__(Desktop);layout.build(app,root,Path(td)/'data')
        root.maxsize(4000,3000)
        def settle():
            deadline=time.monotonic()+90
            while app.busy or app.controller is None or not hasattr(app,'view'):
                root.update();time.sleep(.02);assert time.monotonic()<deadline
            for _ in range(20):root.update();time.sleep(.02)
        try:
            settle()
            def seed():
                c=app.controller
                c.append_virtual('5400')
                from edition import DIRECTION
                for stake in ['75']*87+['312']:c.record('P' if DIRECTION=='B' else 'B',stake)
                return c.snapshot()
            app.submit(seed,app.render,'测试界面');settle();app.bet.set('400');settle()
            for width,height in [(340,713),(540,854),(640,1025),(1540,854)]:
                root.geometry(f'{width}x{height}+0+0');settle()
                for expanded in (False,True):
                    if app.dashboard_expanded!=expanded:app.dashboard_zoom_button.invoke();settle()
                    key=(width,height,expanded)
                    digits=tuple(int(app.ui_fonts[k].cget('size')) for k in ('core_value','preview_value','stats'))
                    if name=='56':
                        measurements[key]=(digits,int(app.ui_fonts['dashboard_title'].cget('size')))
                        continue
                    old_digits,old_heading=measurements[key]
                    assert digits==old_digits,('Red font changed by visual-only 59 upgrade',key,digits,old_digits)
                    assert int(app.ui_fonts['dashboard_title'].cget('size'))==old_heading
                    banner=app.modification_ui.banner
                    assert abs(center(app.record_group)-center(banner))<=1,('Record group off center',key)
                    assert app.record_group.winfo_rooty()>=banner.winfo_rooty()+banner.winfo_height()-1
                    for button in (*app.record_buttons,app.dashboard_finish_button,app.dashboard_zoom_button):visible(root,button)
                    for cell in app.summary_cells.values():
                        assert cell.winfo_rooty()+cell.winfo_height()<=app.tree.winfo_rooty(),('Bottom row cut',key)
                        inside(cell,cell)
                    plaque=banner.bbox('plaque');dragon=banner.bbox('dragon');tiger=banner.bbox('tiger')
                    assert abs((plaque[0]+plaque[2])/2-banner.winfo_width()/2)<=1
                    assert dragon[2]<plaque[0] and tiger[0]>plaque[2]
                    assert abs((plaque[0]-dragon[2])-(tiger[0]-plaque[2]))<=1, ('Unequal plaque gaps',key)
                    assert dragon[2]-dragon[0]==tiger[2]-tiger[0], ('Unequal animal widths',key)
                    assert dragon[1]==tiger[1] and dragon[3]==tiger[3], ('Unequal animal heights',key)
                    assert dragon[0]>=0 and tiger[2]<=banner.winfo_width()
                    assert plaque[1]>=0 and plaque[3]<=banner.winfo_height()
                    assert not banner.find_withtag('gold-arrow')
                    title=banner.bbox('edition-title')
                    assert title and title[2]-title[0] <= (plaque[2]-plaque[0])*.55
                    assert title[3] <= plaque[1]+5
                    assert len(banner.find_withtag('cloud'))>=4
                    if width>=500:
                        assert plaque[2]-plaque[0]>app.modification_ui.reference_plaque.width()/2
                        assert plaque[3]-plaque[1]>app.modification_ui.reference_plaque.height()/2
                        assert dragon[2]-dragon[0]>=48
                    if width==540 and height==854 and sys.platform=='win32':
                        from native_capture import capture
                        capture(root,ROOT/'delivery_reports'/('81858-59-banner-expanded.png' if expanded else '81858-59-banner-centered.png'))
                    print('LAYOUT59',key,'digits',digits,'heading',app.ui_fonts['dashboard_title'].cget('size'),'art',plaque,flush=True)
            before=app.view['state'];funds=app.view['funds']
            banner=app.modification_ui.banner
            banner.event_generate('<Button-1>',x=banner.winfo_width()//2,y=banner.winfo_height()//2);settle()
            assert app.modification_ui.discipline_open and app.modification_ui.discipline.winfo_ismapped()
            banner.event_generate('<Button-1>',x=banner.winfo_width()//2,y=banner.winfo_height()//2);settle()
            assert not app.modification_ui.discipline_open
            assert app.view['state']==before and app.view['funds']==funds
            print('LATEST59_CENTERED_BANNER_TITLES_AND_NUMERIC_FONT_REGRESSION_PASSED',name,flush=True)
        finally:
            app.close();deadline=time.monotonic()+60
            while not getattr(app,'ui_closed',False) and time.monotonic()<deadline:root.update();time.sleep(.02)
            if app.controller:app.controller.workspace.audit.close()
