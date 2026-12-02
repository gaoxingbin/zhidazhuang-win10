import sys,tempfile,time
from pathlib import Path
sys.path[:0]=[sys.argv[1],sys.argv[1]+'/core']
import tkinter as tk
from desktop_app import Desktop
import desktop_layout
for w,h in [(1600,900),(1920,1080)]:
  with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
    root=tk.Tk();app=object.__new__(Desktop);desktop_layout.build(app,root,Path(td)/'data')
    root.maxsize(4000,3000);root.geometry(f'{w}x{h}+0+0')
    def settle():
        d=time.monotonic()+90
        while app.busy or app.controller is None or not hasattr(app,'view'):root.update();time.sleep(.02)
        for _ in range(40):root.update();time.sleep(.02)
    settle()
    def m(tag):
        cells=list(app.summary_cells.values())
        top=min(c.winfo_rooty() for c in cells);bot=max(c.winfo_rooty()+c.winfo_height() for c in cells)
        print(w,h,tag,'grey_top',top,'grey_height',bot-top,'tree_top',app.tree.winfo_rooty(),'tree_h',app.tree.winfo_height(),'box_h',app.modification_ui.discipline.winfo_height() if app.modification_ui.discipline.winfo_ismapped() else 0,'lines_needed',app.modification_ui.discipline.count('1.0','end','displaylines'),'box_w',app.modification_ui.discipline.winfo_width(),flush=True)
    m('closed')
    app.modification_ui.toggle_discipline();settle();m('open')
    app.modification_ui.toggle_discipline();settle();m('closed-again')
    app.close();d=time.monotonic()+30
    while not getattr(app,'ui_closed',False) and time.monotonic()<d:root.update();time.sleep(.02)
    try:root.destroy()
    except Exception:pass
