"""Windows native layout, selection, business handlers and screenshot evidence."""
from pathlib import Path
from unittest.mock import patch
from decimal import Decimal
import json,sys,tempfile,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'core'))
import tkinter as tk
from tkinter import ttk,font
from desktop_app import Desktop
from chart_render import draw
from native_capture import capture
out=ROOT/'统一整改界面证据';out.mkdir(exist_ok=True)
root=tk.Tk();app=Desktop(root,tempfile.mkdtemp(prefix='zdb-unified-ui-'));errors=[];app.messagebox.showerror=lambda title,message,**kw:errors.append(str(message))
def pump():
    deadline=time.monotonic()+180
    while app.busy or not app.controller or not hasattr(app,'view'):
        root.update();time.sleep(.01)
        if time.monotonic()>deadline:raise RuntimeError('native operation timed out')
    root.update()
    if errors:raise AssertionError(errors)
pump();checks=[]
def seed():
    for n in range(30):app.controller.record('P' if n%5==4 else 'B',10,manual=n==20)
    app.controller.append_virtual(60);app.controller.append_virtual(50);app.controller.append_virtual(100)
    return app.controller.snapshot(),app.controller.batch_rows()
app.submit(seed,lambda result:(app.render(result[0]),app.render_rows(result[1])),'seed');pump()
assert len(app.tree.get_children())==30
assert font.Font(root,font=app.tree.tag_configure('B')['font']).actual('size')==14
assert font.Font(root,font=app.tree.tag_configure('P')['font']).actual('weight')=='bold'
checks.append('actual B/P14 bold tags and native table')
for width,height in ((1366,768),(1600,900),(1920,1080)):
    root.geometry(str(width)+'x'+str(height));root.update();app.panes.sashpos(0,int(app.panes.winfo_height()/3));root.update()
    assert app.tree.winfo_height()>app.panes.winfo_height()*.55
    assert app.tree.winfo_width()>600 and app.panes.sashpos(0)<root.winfo_height()*.4
    capture(root,out/('主界面_'+str(width)+'x'+str(height)+'.png'))
checks.append('three native resolutions and adjustable 1/3+2/3 split')
root.geometry('1600x900');root.update()
items=app.tree.get_children();app.tree.selection_set((items[0],items[3],items[8]));assert len(app.tree.selection())==3
app.select_all();assert len(app.tree.selection())==30
app.tree.selection_set(items[12])
def fill_editor():
    windows=[w for w in root.winfo_children() if isinstance(w,tk.Toplevel) and w.title().startswith('修改第')]
    if not windows:root.after(30,fill_editor);return
    w=windows[0]
    for child in w.winfo_children():
        if isinstance(child,ttk.Entry) and not isinstance(child,ttk.Combobox):child.delete(0,'end');child.insert(0,'0')
    for child in w.winfo_children():
        if isinstance(child,ttk.Button) and child.cget('text')=='备份并更正':child.invoke();return
root.after(30,fill_editor)
with patch('desktop_history_ui.review_table',return_value=True):app.edit_selected();pump()
assert app.view['state']['S']==30 and app.row_by_id[items[12]]['bet']==0 and app.view['virtual']['target']=='210'
checks.append('selected-row editor changes stake to0 without removing count')
app.tree.selection_set(app.tree.get_children()[12])
with patch('desktop_history_ui.review_table',return_value=True):app.delete_selected();pump()
assert app.view['state']['S']==29 and len(app.tree.get_children())==29 and app.view['virtual']['target']=='210'
checks.append('selected deletion and confirmed virtual-history replay on actual UI')
app.bet.set('100');root.update();win=app.win_preview.get();app.bet.set('200');root.update();assert app.win_preview.get()!=win
app.direction.set('闲');root.update();assert app.loss_preview.get().startswith('假如输')
assert app.view['state']['S']==29
checks.append('two-line live previews react without recording a hand')
app.rounds();pump()
windows=[w for w in root.winfo_children() if isinstance(w,tk.Toplevel) and w.title()=='历史回合'];assert windows
capture(windows[0],out/'历史回合表.png')
app.virtual_history();pump()
windows=[w for w in root.winfo_children() if isinstance(w,tk.Toplevel) and w.title()=='虚拟利润逐笔追加历史'];assert windows
capture(windows[0],out/'逐笔虚拟追加表.png')
canvas=tk.Canvas(root,width=800,height=400);canvas.place(x=50,y=300,width=800,height=400);root.update()
draw(canvas,[(1,'2198.40'),(2,'2200')],'总资金','2000')
assert canvas.find_withtag('initial') and canvas.find_withtag('zero')
draw(canvas,[(1,'2198.40')],'总资金','3000');texts=[canvas.itemcget(i,'text') for i in canvas.find_all() if canvas.type(i)=='text'];assert any('3000.00' in s for s in texts)
draw(canvas,[(1,'-10'),(2,'20')],'盈亏');assert canvas.find_withtag('zero')
checks.append('native zero line and dynamic initial-capital baseline')
canvas.destroy()
app.executor.submit(app.controller.close,False).result();app.executor.shutdown();root.destroy()
(ROOT/'统一整改原生界面测试.json').write_text(json.dumps({'status':'passed','checks':checks,'screenshots':[str(p.name) for p in out.glob('*.png')],'environment':sys.platform,'windows10_client':False},ensure_ascii=False,indent=2),encoding='utf-8')
print('unified native UI passed',len(checks))
