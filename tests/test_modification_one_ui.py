"""Native Tk acceptance. Run on Windows; no passing report without a display."""
from pathlib import Path
import json,sys,tempfile,time,traceback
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
   result['checks']=['native window name','centered visible header bounds','unmodified raw B/P results','direction-specific settlement','manual clock saves and continues','details panel','vertical per-round recovery metrics and sorting','editable discipline']
   finish('passed');return
  stage[0]+=1;root.after(50,drive)
 except Exception:return finish('failed',traceback.format_exc())
root.after(50,drive);root.mainloop()
