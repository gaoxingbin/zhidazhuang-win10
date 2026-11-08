"""Native Tk: six visible quotes, folded 13 money tiers and live refresh."""
import sys,tempfile,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT),str(ROOT/'core')]
import tkinter as tk
from desktop_app import Desktop

with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as directory:
 root=tk.Tk();app=Desktop(root,directory)
 deadline=time.monotonic()+30
 while app.controller is None or app.busy:
  root.update();time.sleep(.02)
  assert time.monotonic()<deadline
 def worker(fn):
  future=app.executor.submit(fn)
  while not future.done():root.update();time.sleep(.01)
  return future.result()
 ui=app.stake_dynamic_ui
 assert len(ui.values)==6 and ui.window is None
 def prepare():
  app.controller.modification.set_b9(False,'15')
  for _ in range(23):app.controller.record('P','15')
  return app.controller.snapshot()
 app.render(worker(prepare));root.update()
 assert all('%' in v.get() and '待20口' not in v.get() for v in ui.values)
 entered=app.bet.get();ui.button.invoke();root.update()
 assert ui.window.winfo_exists() and len(ui.code_tree.get_children())==6
 assert len(ui.money_tree.get_children())==13
 assert [ui.tabs.tab(x,'text') for x in ui.tabs.tabs()]==['注码动态（6档）','金额动态（13档）']
 ui.tabs.select(1);root.update();assert ui.money_tree.winfo_ismapped()
 view=worker(lambda:app.controller.record('B','15'));app.render(view);root.update()
 row=view['modification']['current']['stake_dynamic'][1]
 assert row['boundary']==5 and row['remaining']==17
 assert ui.code_tree.item(ui.code_tree.get_children()[1],'values')[2]=='17'
 assert app.bet.get()==entered
 ui.tabs.select(0);root.update();assert ui.code_tree.winfo_ismapped()
 ui.button.invoke();root.update();assert ui.window is None
 def close():app.controller.close(False);app.controller.workspace.audit.close()
 worker(close)
 app.executor.shutdown(wait=True);root.destroy()
print('PASS: native six-tier display, triangle, both tabs, retained 13 tiers, live updates and unchanged wager input')
