"""Windows native layout, selection, business handlers and screenshot evidence."""
from pathlib import Path
from unittest.mock import patch
from decimal import Decimal
import json,sys,tempfile,time,faulthandler
faulthandler.dump_traceback_later(120,repeat=True)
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
app.messagebox.showinfo=lambda title,message,**kw:errors.append('Unexpected informational dialog: '+str(message))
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
class Progress(list):
    def append(self,value):
        print('PASS:',value,flush=True);super().append(value)
pump();checks=Progress()
root.maxsize(2400,1600);layouts=[]
def seed():
    for n in range(30):app.controller.record('P' if n%5==4 else 'B',10,manual=n==20)
    app.controller.append_virtual(60);app.controller.append_virtual(50);app.controller.append_virtual(100)
    return app.controller.snapshot(),app.controller.batch_rows()
app.submit(seed,lambda result:(app.render(result[0]),app.render_rows(result[1])),'seed');pump()
assert tuple(app.tree['displaycolumns'])==('count','result','bet','profit','round','end')
assert len(app.tree['columns'])==10
assert len(app.tree.get_children())==30
assert font.Font(root,font=app.tree.tag_configure('B')['font']).actual('size')==14
assert font.Font(root,font=app.tree.tag_configure('P')['font']).actual('weight')=='bold'
assert font.Font(root,font=ttk.Style(root).lookup('PreviewLabel.TLabel','font')).actual('weight')=='normal'
assert font.Font(root,font=ttk.Style(root).lookup('PreviewValue.TLabel','font')).actual('size')==10
assert font.Font(root,font=ttk.Style(root).lookup('CoreValue.TLabel','font')).actual('weight')=='bold'
checks.append('actual B/P14 bold tags and native table')
# Exact small-window geometry where user reported only 4 visible records.
small_height=min(700,root.winfo_screenheight()-85)
root.geometry(f'390x{small_height}+0+0')
root.update();root.update_idletasks();root.update()
ph=app.panes.winfo_height();sash=app.panes.sashpos(0)
row_px=app.tree.winfo_height()
visible_rows=max(0,(row_px-30)//28)
print('COMPACT_TABLE_PROOF',{'window':[root.winfo_width(),root.winfo_height()],
   'pane_height':ph,'upper':sash,'lower':ph-sash,'lower_ratio':round((ph-sash)/ph,3),
   'tree_height':row_px,'visible_rows':visible_rows},flush=True)
assert ph-sash>=int(ph*.50),'lower pane must remain the majority of height while preserving fixed assets'
assert visible_rows>=8,'small-screen table must show at least eight rows'
assert app.record_buttons[0].winfo_ismapped() and app.record_buttons[1].winfo_ismapped()
checks.append('390px compact width: lower area remains larger than the fixed upper area, 8+ records and B/P buttons')
# User acceptance: every line of the seven-line assets card must be above the
# horizontal divider at a realistic narrow Windows program width.
root.geometry('520x768+0+0');root.update()
deadline=time.monotonic()+0.25
while time.monotonic()<deadline:root.update();time.sleep(.01)
def descendants(widget):
    for child in widget.winfo_children():
        yield child
        yield from descendants(child)
assets_label=next(w for w in descendants(root) if isinstance(w,ttk.Label)
                  and str(w.cget('textvariable'))==str(app.fund_text))
bottom=app.top_scroll.winfo_rooty()+app.top_scroll.winfo_height()
assert assets_label.winfo_height()>=assets_label.winfo_reqheight()-2, 'seven asset lines were compressed'
assert assets_label.winfo_rooty()+assets_label.winfo_height()<=bottom+2, 'seven asset lines require scrolling'
checks.append('520x768 actual compact program width: all account lines remain fixed in view')
hist_button=next(w for w in descendants(root) if isinstance(w,ttk.Button) and str(w.cget('text')).startswith('展开历史'))
assert app.history_popup.state()=='withdrawn'
hist_button.invoke();root.update()
assert app.history_popup.state()=='normal' and str(hist_button.cget('text')).startswith('收起历史'), 'history button failed to open'
hist_button.invoke();root.update()
assert app.history_popup.state()=='withdrawn', 'history button failed to close'
more_button=next(w for w in descendants(root) if isinstance(w,ttk.Button) and str(w.cget('text')).startswith('更多功能'))
more_button.invoke();root.update()
assert app.tools_popup.state()=='normal' and len(app.tools_popup.winfo_children())>0, 'auxiliary functions failed to open'
more_button.invoke();root.update()
assert app.tools_popup.state()=='withdrawn', 'auxiliary functions failed to close'
checks.append('history and additional functions both open and close on click')



for width,height in ((1366,768),(1600,900),(1920,1080)):
    root.geometry(str(width)+'x'+str(height));root.update();app.panes.sashpos(0,max(225,int(app.panes.winfo_height()/3)));root.update()
    assert (root.winfo_width(),root.winfo_height())==(width,height),'requested geometry was clamped by window manager'
    layouts.append({'requested':[width,height],'actual':[root.winfo_width(),root.winfo_height()],'screen':[root.winfo_screenwidth(),root.winfo_screenheight()],'visible_row_capacity':max(0,(app.tree.winfo_height()-30)//28)})
    print('NATIVE_GEOMETRY',{'requested':(width,height),'window':(root.winfo_width(),root.winfo_height()),'panes':app.panes.winfo_height(),'sash':app.panes.sashpos(0),'table':app.tree.winfo_height(),'scroll':app.top_scroll.winfo_height()},flush=True)
    assert app.tree.winfo_height()>app.panes.winfo_height()*.55
    assert app.tree.winfo_width()>600 and app.panes.sashpos(0)<root.winfo_height()*.43
    app.top_scroll.yview_moveto(0);root.update()
    def in_upper_view(button):
        return button.winfo_rooty()>=app.top_scroll.winfo_rooty() and button.winfo_rooty()+button.winfo_height()<=app.top_scroll.winfo_rooty()+app.top_scroll.winfo_height()
    assert all(in_upper_view(button) for button in app.record_buttons),'main B/P record buttons must be visible without scrolling'
    # Compact v0.5.2 keeps all auxiliary actions behind a visible popup,
    # not permanently occupying the upper fixed reference area.
    assert hasattr(app,'tools_popup') and hasattr(app,'history_popup')
    assert app.tools_popup.state()=='withdrawn'
    menu=[w for w in app.root.winfo_children() if isinstance(w,tk.Toplevel) and w is app.tools_popup]
    assert len(menu)==1
    app.top_scroll.yview_moveto(0);root.update()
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
editor_values={'stake':'0','result':None}
def fill_editor():
    windows=[w for w in root.winfo_children() if isinstance(w,tk.Toplevel) and w.title().startswith('修改第')]
    if not windows:root.after(30,fill_editor);return
    w=windows[0]
    for child in w.winfo_children():
        if isinstance(child,ttk.Entry) and not isinstance(child,ttk.Combobox):child.delete(0,'end');child.insert(0,editor_values['stake'])
        if isinstance(child,ttk.Combobox) and editor_values['result'] is not None:child.set(editor_values['result'])
    for child in w.winfo_children():
        if isinstance(child,ttk.Button) and child.cget('text')=='备份并更正':child.invoke();return
root.after(30,fill_editor)
with patch('desktop_history_ui.review_table',return_value=True):app.edit_selected();pump()
assert app.view['state']['S']==30 and app.row_by_id[items[12]]['bet']==0 and app.view['virtual']['target']=='210'
checks.append('selected-row editor changes stake to0 without removing count')
app.tree.selection_set(items[12]);editor_values.update(stake='12.34',result='P');root.after(30,fill_editor)
with patch('desktop_history_ui.review_table',return_value=True):app.edit_selected();pump()
assert app.row_by_id[items[12]]['result']=='P' and app.row_by_id[items[12]]['bet']==12.34 and Decimal(app.view['funds'])==Decimal('2146.16') and app.view['virtual']['target']=='210'
checks.append('selected13th B/P and stake change updates actual money while keeping virtual targets')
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
assert app.win_preview.get().startswith('假如赢：') and app.loss_preview.get().startswith('假如输：')
assert '做盘' not in app.win_preview.get() and '做盘' not in app.loss_preview.get()
assert '　平均：' in app.win_preview.get() and '　平均：' in app.loss_preview.get()
assert app.win_history_preview.get().startswith('历史盈亏：') and '历史平均：' in app.win_history_preview.get()
assert app.loss_history_preview.get().startswith('历史盈亏：') and '历史平均：' in app.loss_history_preview.get()
# Check exact sign and totals from a round deficit including virtual additions:
# the displayed what-if total and its average must change together with stake.
preview_state=app.view['strategy_state']
from dynamic_controls import preview as calc_preview
p=calc_preview(preview_state,Decimal(app.bet.get()),app.direction.get())
expected_win=Decimal(str(preview_state['I']))+Decimal(str(p['B9']))
expected_loss=Decimal(str(preview_state['I']))-Decimal(app.bet.get())
assert app.win_preview.get()=='假如赢：'+format(expected_win,'.2f')+'　平均：'+str(p['B5'])
assert app.loss_preview.get()=='假如输：'+format(expected_loss,'.2f')+'　平均：'+str(p['B6'])
assert app.bet_controls.master is app.core_reference
assert all(button.master is app.bet_controls for button in app.record_buttons)
checks.append('independent tier display, history average and history preview averages remain available')

app.tree.selection_set(app.tree.get_children()[:10])
with patch('desktop_history_ui.review_table',return_value=True) as confirm:app.delete_selected();pump();assert len(confirm.call_args_list[0].args[3])==10
assert app.view['state']['S']==19
ids=app.tree.get_children();app.tree.selection_set([ids[0],ids[2],ids[4]])
with patch('desktop_history_ui.review_table',return_value=True):app.delete_selected();pump()
assert app.view['state']['S']==16
with patch('tkinter.simpledialog.askinteger',return_value=10),patch('desktop_history_ui.review_table',return_value=True):app.undo_recent();pump()
assert app.view['state']['S']==6
def extend_zero_hands():
    for _ in range(120):app.controller.record('B',0)
    return app.controller.snapshot(),app.controller.batch_rows()
app.submit(extend_zero_hands,lambda result:(app.render(result[0]),app.render_rows(result[1])),'seed undo20/100');pump()
for number,expected_count in [(20,106),(100,6)]:
    with patch('tkinter.simpledialog.askinteger',return_value=number),patch('desktop_history_ui.review_table',return_value=True):app.undo_recent();pump()
    assert app.view['state']['S']==expected_count
assert Decimal(app.view['funds'])==2018
checks.append('actual contiguous10, discontiguous3 deletion and undo10/20/100 rebuild counts and retain correct cash')
app.history_pending=True;app.close();assert root.winfo_exists();app.history_pending=False;app.render(app.view)
checks.append('main-window close is held during virtual ownership review')

app.rounds();pump()
windows=[w for w in root.winfo_children() if isinstance(w,tk.Toplevel) and w.title()=='历史回合'];assert windows
safe_capture(windows[0],out/'历史回合表.png')
app.virtual_history();pump()
windows=[w for w in root.winfo_children() if isinstance(w,tk.Toplevel) and w.title()=='虚拟利润逐笔追加历史'];assert windows
safe_capture(windows[0],out/'逐笔虚拟追加表.png')
app.overview();pump()
summary=next(w for w in root.winfo_children() if isinstance(w,tk.Toplevel) and w.title()=='长期总览与回合盈亏总览')
summary_tree=next(w for w in summary.winfo_children() if isinstance(w,ttk.Treeview))
assert len(summary_tree.get_children())==21 and Decimal(summary_tree.item('funds','values')[1])==Decimal(app.view['funds'])
assert int(summary_tree.item('zero_returns','values')[1])==app.view['state']['M']
safe_capture(summary,out/'长期总览表.png')
checks.append('original auxiliary overview displays real capital, cash, zero returns and round totals')
app.graph();pump()
graph_window=next(w for w in root.winfo_children() if isinstance(w,tk.Toplevel) and w.title()=='已记录数据走势图')
actual_canvas=next(w for w in graph_window.winfo_children() if isinstance(w,tk.Canvas))
graph_bar=next(w for w in graph_window.winfo_children() if isinstance(w,ttk.Frame))
selector=next(w for w in graph_bar.winfo_children() if isinstance(w,ttk.Combobox))
show=next(w for w in graph_bar.winfo_children() if isinstance(w,ttk.Button))
selector.set('最近30局·历史累计盈亏（双线）');show.invoke();pump()
assert actual_canvas.find_withtag('series_0') and actual_canvas.find_withtag('series_1') and actual_canvas.find_withtag('zero')
safe_capture(graph_window,out/'最近30局双线盈亏图.png')
checks.append('actual original recent30 chart draws separate round-profit and cumulative-profit series')
selector.set('总资金');show.invoke();pump()

for capital in (3000,1500):
    old_funds=Decimal(app.view['funds']);old_initial=Decimal(app.view['virtual']['initial']);old_profit=app.view['state']['L']
    with patch('tkinter.simpledialog.askstring',return_value=str(capital)):app.initial()
    pump();deadline=time.monotonic()+30
    while not any(str(capital)+'.00' in actual_canvas.itemcget(i,'text') for i in actual_canvas.find_withtag('initial') if actual_canvas.type(i)=='text'):
        root.update();time.sleep(.02)
        if time.monotonic()>deadline:raise AssertionError('actual chart baseline did not update')
    assert app.view['state']['L']==old_profit and Decimal(app.view['funds'])==old_funds+capital-old_initial
checks.append('actual initial-capital dialog updates an already-open funds chart without adding betting profit')
safe_capture(graph_window,out/'总资金图_初始1500.png')
canvas=tk.Canvas(root,width=800,height=400);canvas.place(x=50,y=300,width=800,height=400);root.update()
draw(canvas,[(1,'2198.40'),(2,'2200')],'总资金','2000')
assert canvas.find_withtag('initial') and canvas.find_withtag('zero')
draw(canvas,[(1,'2198.40')],'总资金','3000');texts=[canvas.itemcget(i,'text') for i in canvas.find_all() if canvas.type(i)=='text'];assert any('3000.00' in s for s in texts)
draw(canvas,[(1,'-10'),(2,'20')],'盈亏');assert canvas.find_withtag('zero')
checks.append('native zero line and dynamic initial-capital baseline')
canvas.destroy()
app.manual.set(True);before_manual=dict(app.view['state']);before_funds=app.view['funds']
app.record('T');pump()
assert app.manual.get() and app.view['state']==before_manual and app.view['funds']==before_funds
app.record('B');pump()
assert not app.manual.get() and app.view['state']['S']==before_manual['S']+1 and app.view['state']['R']==before_manual['R']+1
checks.append('tie preserves next-B/P manual-restart selection; following valid hand consumes it and changes round')
def seed_closed_rounds():
    while app.controller.snapshot()['state']['F']!=0:app.controller.record('P' if app.controller.snapshot()['state']['F']>0 else 'B',0)
    # A settled session begins with the player ahead, then returns to zero.
    # B then P does not necessarily settle, and made the old fixture intermittent.
    for _ in range(40):app.controller.record('P',100);app.controller.record('B',100)
    return app.controller.snapshot(),app.controller.batch_rows()
# A pending graph repaint must not silently drop the synthetic seed.
deadline=time.monotonic()+30
while app.busy and time.monotonic()<deadline:
    root.update();time.sleep(.01)
assert not app.busy,'graph repaint did not finish before fixture seeding'
assert app.submit(seed_closed_rounds,lambda result:(app.render(result[0]),app.render_rows(result[1])),'seed40 closed rounds for chart visual'),'fixture seeding was not scheduled'
pump()
selector.set('最近30局·历史累计盈亏（双线）');show.invoke();pump()
chart_verify=app.executor.submit(lambda:(len(app.controller.chart('recent_settled_profit')),len(app.controller.chart('recent_settled_total')),app.controller.overview()['settled_rounds'],app.controller.snapshot()['state']['F'],app.controller.snapshot()['state']['R'])).result(timeout=30)
print('CHART_LAST30',{'last_title':getattr(graph_window,'last_title',None),'render_lengths':[len(p) for p in graph_window.last_points] if isinstance(getattr(graph_window,'last_points',None),tuple) else None,'direct':chart_verify},flush=True)
assert chart_verify[0:2]==(30,30),'backend must return exactly thirty distinct settled rounds; got '+repr(chart_verify)+' / last chart '+repr(getattr(graph_window,'last_title',None))
chart_deadline=time.monotonic()+12
while (getattr(graph_window,'last_title',None)!=selector.get() or not isinstance(getattr(graph_window,'last_points',None),tuple) or len(graph_window.last_points[0])!=30 or len(graph_window.last_points[1])!=30) and time.monotonic()<chart_deadline:
    root.update();time.sleep(.03)
assert len(graph_window.last_points[0])==30 and len(graph_window.last_points[1])==30,'native chart must finish rendering 30 points after backend update'
assert all(any(actual_canvas.type(i)=='line' and len(actual_canvas.coords(i))==60 for i in actual_canvas.find_withtag('series_'+str(n))) for n in (0,1))
safe_capture(graph_window,out/'最近30局双线盈亏图_40回合.png')
checks.append('forty real synthetic closures produce30 chronological points on each actual native chart line')
app.executor.submit(app.controller.close,False).result();app.executor.shutdown();root.destroy()
(ROOT/'统一整改原生界面测试.json').write_text(json.dumps({'status':'passed','checks':checks,'layouts':layouts,'display_configuration':display_configuration,'capture_results':capture_results,'screenshots':[r['file'] for r in capture_results if r['status']=='captured'],'environment':sys.platform,'windows10_client':False},ensure_ascii=False,indent=2),encoding='utf-8')
print('unified native UI passed',len(checks))

