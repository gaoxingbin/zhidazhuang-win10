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
from native_display_fixture import configure
display_configuration=configure();capture_results=[]
out=ROOT/'统一整改界面证据';out.mkdir(exist_ok=True)
root=tk.Tk();app=Desktop(root,tempfile.mkdtemp(prefix='zdb-unified-ui-'));errors=[];app.messagebox.showerror=lambda title,message,**kw:errors.append(str(message))
def safe_capture(window,path):
    root.update();x,y=window.winfo_rootx(),window.winfo_rooty()
    fits=x>=0 and y>=0 and x+window.winfo_width()<=window.winfo_screenwidth() and y+window.winfo_height()<=window.winfo_screenheight()
    capture_results.append({'file':path.name,'status':'captured' if fits else 'not_run','reason':None if fits else 'window extends beyond physical CI display; no clipped screenshot retained'})
    if fits:capture(window,path)
def pump():
    deadline=time.monotonic()+180
    while app.busy or not app.controller or not hasattr(app,'view'):
        root.update();time.sleep(.01)
        if time.monotonic()>deadline:raise RuntimeError('native operation timed out')
    root.update()
    if errors:raise AssertionError(errors)
pump();checks=[]
root.maxsize(2400,1600);layouts=[]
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
    assert (root.winfo_width(),root.winfo_height())==(width,height),'requested geometry was clamped by window manager'
    layouts.append({'requested':[width,height],'actual':[root.winfo_width(),root.winfo_height()],'screen':[root.winfo_screenwidth(),root.winfo_screenheight()],'visible_row_capacity':max(0,(app.tree.winfo_height()-30)//28)})
    assert app.tree.winfo_height()>app.panes.winfo_height()*.55
    assert app.tree.winfo_width()>600 and app.panes.sashpos(0)<root.winfo_height()*.4
    app.top_scroll.yview_moveto(0);root.update()
    for button in app.record_buttons+app.tool_buttons:
        assert button.winfo_rooty()>=app.top_scroll.winfo_rooty() and button.winfo_rooty()+button.winfo_height()<=app.top_scroll.winfo_rooty()+app.top_scroll.winfo_height(),'record button hidden behind upper-panel scrolling'
    safe_capture(root,out/('主界面_'+str(width)+'x'+str(height)+'.png'))
checks.append('three actual native window geometries and adjustable split; virtual geometry is not physical monitor acceptance')
root.geometry('1600x900');root.update()
items=app.tree.get_children()
def click(index,control=False):
    app.tree.see(items[index]);root.update()
    box=app.tree.bbox(items[index])
    assert box,'row must be visible for actual mouse selection'
    x,y,w,h=box
    app.tree.event_generate('<ButtonPress-1>',x=x+20,y=y+h//2,state=4 if control else 0)
    app.tree.event_generate('<ButtonRelease-1>',x=x+20,y=y+h//2,state=4 if control else 0);root.update()
click(0);click(3,True);click(8,True);assert set(app.tree.selection())=={items[0],items[3],items[8]}
app.tree.see(items[0]);root.update()
box0=app.tree.bbox(items[0]);box9=app.tree.bbox(items[9])
app.tree.event_generate('<ButtonPress-1>',x=box0[0]+20,y=box0[1]+box0[3]//2)
app.tree.event_generate('<B1-Motion>',x=box9[0]+20,y=box9[1]+box9[3]//2)
app.tree.event_generate('<ButtonRelease-1>',x=box9[0]+20,y=box9[1]+box9[3]//2);root.update()
assert set(app.tree.selection())==set(items[:10])
checks.append('actual Ctrl-click discontiguous and drag ten consecutive rows')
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
with patch('tkinter.simpledialog.askinteger',return_value=13),patch('tkinter.simpledialog.askstring',side_effect=['B','5']),patch('tkinter.messagebox.askyesno',return_value=True),patch('desktop_history_ui.review_table',return_value=True):
    app.correct_history();pump()
assert app.view['state']['S']==30 and app.row_by_id[items[12]]['bet']==5 and app.view['virtual']['target']=='210'
checks.append('legacy by-number entry also supports virtual history using the same staged workflow')
app.tree.selection_set(app.tree.get_children()[12])
with patch('desktop_history_ui.review_table',return_value=True):app.delete_selected();pump()
assert app.view['state']['S']==29 and len(app.tree.get_children())==29 and app.view['virtual']['target']=='210'
checks.append('selected deletion and confirmed virtual-history replay on actual UI')
app.bet.set('100');root.update();win=app.win_preview.get();app.bet.set('200');root.update();assert app.win_preview.get()!=win
app.direction.set('闲');root.update();assert app.loss_preview.get().startswith('假如输')
assert app.view['state']['S']==29
checks.append('two-line live previews react without recording a hand')
before_history=app.tier_text['history'].get();app.tiers['current'][0].set('55');root.update()
assert app.tier_text['current'].get().startswith('55－') and app.tier_text['history'].get()==before_history
assert app.sides['history']['average'].get()==str(app.view['display']['history']['average'])
assert '历史平均' in app.win_preview.get() and '历史平均' in app.loss_preview.get()
checks.append('independent tier display, history average and history preview averages remain available')

app.rounds();pump()
windows=[w for w in root.winfo_children() if isinstance(w,tk.Toplevel) and w.title()=='历史回合'];assert windows
safe_capture(windows[0],out/'历史回合表.png')
app.virtual_history();pump()
windows=[w for w in root.winfo_children() if isinstance(w,tk.Toplevel) and w.title()=='虚拟利润逐笔追加历史'];assert windows
safe_capture(windows[0],out/'逐笔虚拟追加表.png')
canvas=tk.Canvas(root,width=800,height=400);canvas.place(x=50,y=300,width=800,height=400);root.update()
draw(canvas,[(1,'2198.40'),(2,'2200')],'总资金','2000')
assert canvas.find_withtag('initial') and canvas.find_withtag('zero')
draw(canvas,[(1,'2198.40')],'总资金','3000');texts=[canvas.itemcget(i,'text') for i in canvas.find_all() if canvas.type(i)=='text'];assert any('3000.00' in s for s in texts)
draw(canvas,[(1,'-10'),(2,'20')],'盈亏');assert canvas.find_withtag('zero')
checks.append('native zero line and dynamic initial-capital baseline')
canvas.destroy()
app.executor.submit(app.controller.close,False).result();app.executor.shutdown();root.destroy()
(ROOT/'统一整改原生界面测试.json').write_text(json.dumps({'status':'passed','checks':checks,'layouts':layouts,'display_configuration':display_configuration,'capture_results':capture_results,'screenshots':[str(p.name) for p in out.glob('*.png')],'environment':sys.platform,'windows10_client':False},ensure_ascii=False,indent=2),encoding='utf-8')
print('unified native UI passed',len(checks))

