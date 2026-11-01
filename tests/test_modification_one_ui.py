"""Native Tk acceptance. Run on Windows; no passing report without a display."""
from pathlib import Path
import json,sys,tempfile,time,traceback
from types import SimpleNamespace
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT),str(ROOT/'core')]
import tkinter as tk
from desktop_app import Desktop
from edition import DIRECTION,NAME
from decimal import Decimal
root=tk.Tk();app=Desktop(root,tempfile.mkdtemp());errors=[];stage=[0];deadline=time.monotonic()+120
app.messagebox.showerror=lambda title,message:errors.append(str(message))
result={'status':'running','platform':sys.platform,'checks':[]}
def finish(status,error=None):
 result.update(status=status,error=error);print(json.dumps(result,ensure_ascii=False));app.executor.shutdown(wait=False);root.destroy()
 if status!='passed':raise SystemExit(1)
def drive():
 if errors:return finish('failed','; '.join(errors))
 if time.monotonic()>deadline:return finish('failed','deadline')
 if app.busy or not app.controller or not hasattr(app,'view'):root.after(50,drive);return
 try:
  ui=app.modification_ui
  if stage[0]==0:
   assert root.title()==NAME
   # Exact visible canvas boxes, not nominal widget widths.
   ui.draw_banner();x=ui.banner.winfo_width()/2
   for item in ui.banner.find_all():
    left,_,right,_=ui.banner.bbox(item);assert abs((left+right)/2-x)<=.5
   app.bet.set('100');app.record('P' if DIRECTION=='B' else 'B')
  elif stage[0]==1:
   assert Decimal(app.view['funds'])==1900;assert app.view['state']['E']==('P' if DIRECTION=='B' else 'B')
   ui.toggle_clock();ui.clock_rate.set('100');ui.end_clock()
  elif stage[0]==2:
   assert ui.data['clock'][1]['count']==1
   assert ui.data['clock'][0]['count']==0
   app.record(DIRECTION)
  elif stage[0]==3:
   assert Decimal(app.view['funds'])==(Decimal(1995) if DIRECTION=='B' else Decimal(2000))
   assert ui.data['clock'][0]['count']==1
   # All 25 modification sections live in the original scrollable More Functions window.
   assert len(ui.all25.cards)==25 and len(ui.all25.info)==25
   assert [str(i).zfill(2)+'.' in ui.all25.cards[i-1].cget('text') for i in range(1,26)]==[True]*25
   assert app.tools_popup.title().startswith('更多功能')
   assert app.more_canvas.winfo_exists()
   assert '第1回合' in ui.all25.recovery.get('1.0','end-1c')
   assert '最大下风峰值' in ui.all25.recovery.get('1.0','end-1c')
   assert '峰值到回归100%' in ui.all25.recovery.get('1.0','end-1c')
   assert '1.3' in ui.all25.info[2].get() and '2.5' in ui.all25.info[2].get()
   assert ui.all25.info[19].get() and ui.all25.info[20].get()
   ui.open_details();assert ui.details.winfo_exists();ui.open_recovery();assert ui.recovery_window.winfo_exists()
   assert len(ui.recovery_tree.get_children())==1 and ui.data['recovery']['rows'][0]['peak']==1
   assert ui.recovery_tree['columns'] in (('value',),'value')
   parent=ui.recovery_tree.get_children()[0]
   details=ui.recovery_tree.get_children(parent)
   assert len(details)==12, 'each recovery metric needs its own vertical row'
   assert all(len(ui.recovery_tree.item(x,'values'))==1 for x in details)
   labels=[ui.recovery_tree.item(x,'text') for x in details]
   assert labels[0]=='回合状态' and labels[1]=='最大下风峰值'
   assert any('累计回归50%' in label for label in labels)
   assert any('累计回归100%' in label for label in labels)
   ui.recovery_order.set('small');ui.refresh_recovery();assert len(ui.recovery_tree.get_children())==1
   ui.recovery_rate.set('110');ui.refresh_recovery()
   assert len(ui.recovery_tree.get_children(ui.recovery_tree.get_children()[0]))==12
   ui.toggle_discipline();root.update_idletasks()
   assert ui.discipline.winfo_ismapped()
   # Explicit native display test for the user's ten losing hands scenario:
   # no old unadjusted average or dynamic stakes may overwrite the model.
   from modification_one import Summary
   down=Summary(direction=DIRECTION,goal=Decimal(2000))
   for _ in range(10):down.record('P' if DIRECTION=='B' else 'B',Decimal(-50))
   fake=dict(ui.data)
   fake['current']=down.view()
   fake['settings']=dict(ui.data['settings'],**{'current.goal':'2000'})
   ui.goal.set('2000')
   ui.render(fake)
   assert app.sides['current']['average'].get()=='56',app.sides['current']['average'].get()
   assert app.sides['current']['interval'].get()=='73 / 78 / 84',app.sides['current']['interval'].get()
   assert '真实净盈亏：-500' in ui.all25.info[2].get()
   assert '手动虚拟做盘追加：0' in ui.all25.info[2].get()
   assert '预盈分档自动追加：60' in ui.all25.info[2].get()
   down.virtual(50)
   fake['current']=down.view()
   ui.render(fake)
   assert app.sides['current']['average'].get()=='61',app.sides['current']['average'].get()
   assert app.sides['current']['interval'].get()=='79 / 85 / 92',app.sides['current']['interval'].get()
   assert '手动虚拟做盘追加：50' in ui.all25.info[2].get()
   assert '预盈分档自动追加：60' in ui.all25.info[2].get()
   assert '待回收合计：610' in ui.all25.info[2].get()
   # Synthetic view rows exercise selection/scroll only; they are not ledger records.
   tree=app.tree
   base=tuple(tree.get_children())
   for n in range(105):
    tree.insert('','end',iid='drag-test-'+str(n),values=(n+100,'P',10,-10,1,'','','','',''))
   tree.update_scroll_padding();tree.yview_moveto(0);root.update_idletasks()
   first=base[0]
   xywh=tree.bbox(first)
   assert xywh, 'first B/P row must be in view'
   down=SimpleNamespace(x=35,y=xywh[1]+max(2,xywh[3]//2),state=0)
   # Preserve an earlier blue multi-selection while extending the drag.
   tree.selection_set((first,'drag-test-0'))
   app.record_drag_handlers['press'](down)
   assert app.record_drag_state['anchor']==first
   before=tree.yview()[0]
   app.record_drag_handlers['drag'](SimpleNamespace(y=tree.winfo_height()+100))
   for tick in range(12):
    timer=app.record_drag_state['timer']
    if timer is not None:
     tree.after_cancel(timer);app.record_drag_state['timer']=None
    app.record_drag_handlers['tick']()
   assert tree.yview()[0]>before, 'holding drag below viewport must scroll downward'
   assert len(tree.selection())>20, 'off-screen B/P rows must join multi-selection'
   assert 'drag-test-0' in tree.selection(), 'a preselected blue row must remain selected'
   assert all(not str(i).startswith(tree.padding_prefix) for i in tree.selection())
   app.record_drag_handlers['release']()
   assert app.record_drag_state['timer'] is None
   result['checks']=['native window name','centered visible header bounds','unmodified raw B/P results','direction-specific settlement','manual clock saves and continues','all 25 always-visible sections in one scrollable original-tools window','details panel','vertical per-round recovery metrics and sorting','editable discipline','10 P losses + manual50 + automatic60 average61','13 dynamic stakes use current average','B/P edge-drag automatic vertical scrolling','off-screen range selection excludes visual padding','release cancels scrolling']
   finish('passed');return
  stage[0]+=1;root.after(50,drive)
 except Exception:return finish('failed',traceback.format_exc())
root.after(50,drive);root.mainloop()
