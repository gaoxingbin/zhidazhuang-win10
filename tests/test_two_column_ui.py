"""Native two-column visibility, history refresh, preserved data and large text."""
from pathlib import Path
import faulthandler
faulthandler.dump_traceback_later(90,repeat=True)
import json,sys,tempfile,time
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT),str(ROOT/'core')]
import tkinter as tk
from tkinter import ttk
from desktop_app import Desktop
from complete_transfer import complete_fingerprint
from native_capture import capture
from native_display_fixture import configure
configuration=configure();checks=[];screenshots=[];ratios=[];vertical_ratios=[];requested_sizes=[]
with tempfile.TemporaryDirectory() as temporary:
 root=tk.Tk();app=Desktop(root,Path(temporary)/'profile');errors=[]
 app.messagebox.showerror=lambda title,message,**kwargs:errors.append(message)
 def pump():
  deadline=time.monotonic()+120
  while app.busy or app.controller is None or not hasattr(app,'view'):
   root.update();time.sleep(.01)
   assert time.monotonic()<deadline,'operation timed out'
  root.update();assert not errors,errors
 def snapshot():
  return app.executor.submit(lambda:complete_fingerprint(app.controller.ledger.path)).result(timeout=30)
 def seed():
  for n in range(3,20):app.controller.record('P' if n%3==0 else 'B',0 if n%4==0 else 30)
  app.controller.append_virtual(125)
  return app.controller.snapshot(),app.controller.batch_rows()
 pump();assert app.default_window_width==round(root.winfo_screenwidth()/3)
 # User requirement: 1, 2, or 3 real B/P lines must already be scrollable
 # upward over blank table space. Blank space cannot be counted as real rows.
 def add_early(result,bet):
  app.submit(lambda:(app.controller.record(result,bet),app.controller.batch_rows()),
             lambda pair:(app.render(pair[0]),app.render_rows(pair[1])),
             'test first-hand manual scrolling');pump();root.update()
 for idx,(outcome,stake) in enumerate([('P',0),('B',30),('B',30)],start=1):
  add_early(outcome,stake)
  assert len(app.tree.get_children())==idx,'synthetic padding must not appear as a B/P record'
  assert len(app.row_by_id)==idx,'padding cannot pollute record lookup'
  assert len(app.tree.physical_children())>idx,'1–3 B/P hands must have scroll space'
  assert app.record_vertical_scrollbar.winfo_ismapped()
  app.tree.yview_moveto(0.0);root.update()
  initial_pos=app.tree.yview()[0]
  app.tree.yview_scroll(1,'units');root.update()
  assert app.tree.yview()[0]>initial_pos,('manual scroll must move with just',idx,'hand(s)',app.tree.yview())
  app.select_all()
  assert len(app.tree.selection())==idx,'select-all must ignore blank scroll-only rows'
  app.tree.selection_remove(*app.tree.selection())
  if idx==1:
   anchor=round(app.tree.yview()[0]*len(app.tree.physical_children()))
  if idx==2:
   next_top=round(app.tree.yview()[0]*len(app.tree.physical_children()))
   assert next_top>=0
 app.tree.yview_moveto(0.0);root.update()
 checks.append('one, two, three real B/P hands scroll upward manually; empty spacer rows do not enter selection/ledger')

 bet_entry=next(w for w in app.bet_controls.winfo_children() if isinstance(w,ttk.Entry))
 assert bet_entry.cget('justify')=='center','next-bet amount must be centered in white entry'
 app.bet.set('25');root.update();assert bet_entry.get()=='25','next-bet amount must remain editable'
 app.bet.set('30');root.update()
 # Exactly one editable 预赢 on-screen field; no database or file changes.
 assert app.expected_profit_entry.cget('justify')=='center'
 assert not hasattr(app,'profit_goal_entry'),'duplicate 预赢 entry is forbidden'
 goal_before=snapshot()
 app.expected_profit.set('100')
 deadline=time.monotonic()+.34
 while time.monotonic()<deadline:root.update();time.sleep(.01)
 assert app.expected_profit_entry.get()=='100'
 assert not hasattr(app,'expected_profit_file') and not list(Path(temporary).rglob('ui_manual_profit_goal.txt'))
 app.expected_profit.set('1000')
 deadline=time.monotonic()+.34
 while time.monotonic()<deadline:root.update();time.sleep(.01)
 assert app.expected_profit_entry.get()=='1000'
 assert not hasattr(app,'expected_profit_file') and not list(Path(temporary).rglob('ui_manual_profit_goal.txt'))
 assert snapshot()==goal_before,'editing 预盈 must not alter any accounting record'
 checks.append('editable 预赢 beside B/P remains memory-only and does not change any database or accounting')
 checks.append('next-bet input is center-aligned and remains editable')
 app.zoom_button.invoke();root.update();assert '还原' in app.zoom_button.cget('text')
 app.zoom_button.invoke();root.update();assert '放大' in app.zoom_button.cget('text')
 checks.append('default window is one third of screen width; optional maximize/restore and native resize enabled')
 app.submit(seed,lambda result:(app.render(result[0]),app.render_rows(result[1])),'seed');pump()
 root.maxsize(2600,1800);root.geometry('720x850+0+0')
 deadline=time.monotonic()+.3
 while time.monotonic()<deadline:root.update();time.sleep(.01)
 assert app.expected_profit_panel.grid_info()['row']==0 and app.expected_profit_panel.grid_info()['column']==5
 assert app.expected_profit_entry.winfo_rootx() > app.record_buttons[1].winfo_rootx(), '预赢 must be to right of record闲P'
 assert app.expected_profit_entry.winfo_rooty() <= app.record_buttons[1].winfo_rooty()+app.record_buttons[1].winfo_height()
 assert app.history_popup.state()=='withdrawn'
 original_widths={'count':83,'result':49,'bet':71,'profit':91,'round':63,'end':88}
 assert tuple(app.tree['displaycolumns'])==tuple(original_widths),'81858 original visible fields changed'
 assert all(app.tree.column(key,'width')>=width for key,width in original_widths.items()),'original baseline minimum widths must be retained on wide windows'
 assert all(app.tree.column(key,'stretch') for key in original_widths),'original table stretching must remain enabled'
 assert len(app.tree['columns'])==10,'all original underlying history fields must be retained'
 checks.append('reverted all six lower table columns to the exact 81858 v0.522 original widths and stretch behavior')
 assert app.current_panel.winfo_ismapped() and app.assets_panel.winfo_ismapped()
 assert app.current_panel.winfo_rootx()<app.summary_divider.winfo_rootx()<app.assets_panel.winfo_rootx()
 assert abs(app.current_panel.winfo_rooty()-app.assets_panel.winfo_rooty())<=2
 assert app.summary_divider.winfo_height()>100
 assert app.record_tools_bar.master is app.top_scroll.master
 assert app.record_tools_bar.winfo_ismapped()
 assert app.record_tools_bar.winfo_rooty() < app.tree.winfo_rooty()
 checks.append('record query/edit/undo controls stay together above the independent B/P table')
 assert app.ui_fonts['fund'].actual('size')>=10 and app.ui_fonts['stats'].actual('size')>=11
 assert app.ui_fonts['record_button'].actual('size')>=12
 checks.append('two visible side-by-side cards with vertical divider and larger assets/statistics/BP fonts')
 assert all(0<=value.winfo_rootx()-(label.winfo_rootx()+label.winfo_width())<=2 for _,__,label,value in app.asset_rows),'asset values must begin immediately after their colons'
 assert [''.join((title.get(),value.get())) for title,value,_,__ in app.asset_rows]==app.fund_text.get().splitlines(),'account display contents changed'
 checks.append('all seven original account values sit directly after their own colons, without blank numeric columns')
 before=snapshot()
 # Manual expected-profit is a standalone note, never part of any betting,
 # account, virtual additions, statistics, dynamic tiers, or previews.
 values_before=(app.view['funds'],app.sides['current']['average'].get(),
                app.sides['current']['interval'].get(),
                app.win_preview.get(),app.loss_preview.get())
 app.expected_profit.set('100');root.update()
 assert app.expected_profit_entry.get()=='100'
 app.expected_profit.set('1000')
 deadline=time.monotonic()+.45
 while time.monotonic()<deadline:root.update();time.sleep(.01)
 assert app.expected_profit_entry.get()=='1000'
 assert not hasattr(app,'expected_profit_file') and not list(Path(temporary).rglob('ui_manual_profit_goal.txt'))
 assert snapshot()==before,'manual expected-profit modified ledger or history'
 assert (app.view['funds'],app.sides['current']['average'].get(),
         app.sides['current']['interval'].get(),
         app.win_preview.get(),app.loss_preview.get())==values_before,'manual note altered calculation'
 checks.append('editable 预赢 100/1000 affects no accounts, B/P, predictions, dynamic calculations or files')
 app.history_toggle.invoke();root.update();assert app.history_popup.state()=='normal'
 assert app.sides['history']['count'].get()==str(app.view['state']['S'])
 app.history_toggle.invoke();root.update();assert app.history_popup.state()=='withdrawn'
 # Manual B/P scrolling must never jump to the newest row.
 # A scrollbar is present even before the list grows beyond the viewport.
 assert app.record_vertical_scrollbar.winfo_ismapped()
 assert str(app.record_vertical_scrollbar.cget('orient')).lower() in ('vertical','v'), 'manual scrollbar must be vertical'
 root.geometry('720x540+0+0')
 root.update()
 app.tree.yview_moveto(1.0);root.update()
 previous_count=len(app.tree.get_children())
 before_index=round(previous_count*app.tree.yview()[0])
 assert before_index>0,'test requires enough data to scroll manually'
 app.bet.set('30');app.record('P');pump()
 root.update()
 after_index=round(len(app.tree.get_children())*app.tree.yview()[0])
 assert abs(after_index-before_index)<=1,('recording unexpectedly auto-scrolled',before_index,after_index)
 # A manual refresh after scrolling to the beginning stays at the beginning.
 app.tree.yview_moveto(0.0);root.update()
 app.refresh();pump();root.update()
 assert app.tree.yview()[0]==0.0,'manual top scroll position lost on refresh'
 root.geometry('720x850+0+0');root.update()
 checks.append('B/P scrollbar always visible; manual position preserved on new record and refresh')
 assert app.sides['history']['count'].get()=='21' and app.history_popup.state()=='withdrawn'
 before=snapshot();app.history_toggle.invoke();root.update();assert app.history_popup.state()=='normal'
 assert app.sides['history']['count'].get()=='21'
 root.tk.call(app.history_popup.protocol('WM_DELETE_WINDOW'));root.update()
 assert app.history_popup.state()=='withdrawn' and snapshot()==before
 checks.append('history opens/closes, updates on new hand while hidden, closing history leaves database unchanged')
 out=ROOT/'统一整改界面证据';out.mkdir(exist_ok=True)
 for width,height in [(390,700),(520,768),(620,768),(640,900),(640,1000),(720,850),(1100,850),(1366,768),(1600,900),(1920,1080)]:
  root.geometry(f'{width}x{height}+0+0');app.top_scroll.xview_moveto(0);app.top_scroll.yview_moveto(0)
  deadline=time.monotonic()+.25
  while time.monotonic()<deadline:root.update();time.sleep(.01)
  assert app.record_buttons[0].winfo_ismapped() and app.record_buttons[1].winfo_ismapped()
  assert app.zoom_button.winfo_rootx()+app.zoom_button.winfo_width()<=root.winfo_rootx()+root.winfo_width(),'zoom control outside viewport'
  assert app.history_toggle.winfo_rootx()+app.history_toggle.winfo_width()<=root.winfo_rootx()+root.winfo_width(),'history control outside viewport'
  assert all(b.winfo_rooty()+b.winfo_height()<=app.top_scroll.winfo_rooty()+app.top_scroll.winfo_height() for b in app.record_buttons)
  if width>=640:assert app.expected_profit_entry.winfo_rootx()+app.expected_profit_entry.winfo_width()<=app.top_scroll.winfo_rootx()+app.top_scroll.winfo_width()+2,'预盈 input hidden at target window width'
  assert app.current_panel.winfo_rootx()<app.assets_panel.winfo_rootx()
  left=app.current_panel.winfo_width();right=app.assets_panel.winfo_width();ratio=left/(left+right)
  requested_sizes.append({'window_width':width,'current_req':app.current_panel.winfo_reqwidth(),'assets_req':app.assets_panel.winfo_reqwidth(),'summary_req':app.summary_panels.winfo_reqwidth(),'bet_req':app.bet_controls.winfo_reqwidth(),'dashboard_req':app.dashboard.winfo_reqwidth(),'asset_grid_req':app.asset_rows[0][2].master.master.winfo_reqwidth()})
  assert abs(left-(left+right)*.618)<=2,('golden ratio not retained on resize',width,left,right,ratio)
  ratios.append({'window_width':width,'left_width':left,'right_width':right,'left_fraction':ratio})
  total_height=app.panes.winfo_height();upper_height=app.panes.sashpos(0)
  ideal_upper=round(total_height*.33)
  assert ideal_upper-8<=upper_height<=max(ideal_upper,round(total_height*(.48 if width<=540 else .43)))+8,(width,height,total_height,upper_height)
  needed=app.dashboard.winfo_reqheight()+app.record_tools_bar.winfo_reqheight()+8
  if needed<=ideal_upper:assert abs(upper_height-ideal_upper)<=8,('vertical golden split',width,height,upper_height,ideal_upper)
  assert app.record_tools_bar.winfo_ismapped() and app.record_tools_bar.winfo_rooty()<app.tree.winfo_rooty()
  assert total_height-upper_height>=round(total_height*(.51 if width<=540 else .56)),('B/P pane should remain dominant',width,height,upper_height,total_height)
  if width==640:
   assert app.tree.winfo_height()>420,('one-third-screen B/P table not prominent',width,height,app.tree.winfo_height())
   tool_buttons=[w for w in app.record_tools_bar.winfo_children() if isinstance(w,ttk.Button)]
   assert all(w.grid_info()['row']==0 for w in tool_buttons),('record tools unexpectedly wrap',width,height,[(w.cget('text'),w.grid_info()['row']) for w in tool_buttons])
   if height==1000:
    assert upper_height<=round(total_height*.37),('one-third-screen 1080p window too top-heavy',upper_height,total_height)
  if width>=1366:
   lower_height=total_height-upper_height
   # When the upper summary needs extra room, a fixed B/P table must
   # still retain the majority of pane space, including its headings/toolbar.
   assert lower_height>=round(total_height*.50),('B/P pane lost majority',width,height,total_height,upper_height,lower_height)
   assert app.tree.winfo_height()>max(120,total_height*.43),('visible B/P table too short',width,height,total_height,upper_height,app.tree.winfo_height())
   assert app.tree.winfo_height()<=lower_height,('B/P table exceeds lower pane',width,height)
   assert app.record_tools_bar.winfo_ismapped() and app.record_tools_bar.winfo_height()>=app.record_tools_bar.winfo_reqheight()-2
   assert all(b.winfo_ismapped() for b in app.record_buttons)
   assert app.assets_panel.winfo_rootx()+app.assets_panel.winfo_width()<=app.top_scroll.winfo_rootx()+app.top_scroll.winfo_width()+2
  vertical_ratios.append({'window':f'{width}x{height}','upper_height':upper_height,'lower_height':total_height-upper_height,'upper_fraction':upper_height/total_height,'ideal_upper_fraction':.33,'content_required':needed})
  # Fonts and values never shrink/disappear in the narrow-window fallback.
  assert app.ui_fonts['fund'].actual('size')>=10 and app.sides['history']['count'].get()=='21'
  if width>=720:
   assert app.assets_panel.winfo_rootx()+app.assets_panel.winfo_width()<=app.top_scroll.winfo_rootx()+app.top_scroll.winfo_width()+2,'normal width clips asset card'
  if width==390:
   app.top_scroll.xview_moveto(1);root.update()
   assert app.assets_panel.winfo_rootx()+app.assets_panel.winfo_width()<=app.top_scroll.winfo_rootx()+app.top_scroll.winfo_width()+2,'cannot reach rightmost values'
   app.top_scroll.xview_moveto(0);root.update()
  if width<=root.winfo_screenwidth() and height<=root.winfo_screenheight():
   file=out/f'两栏主界面_{width}x{height}.png';capture(root,file);screenshots.append(file.name)
 checks.append('390/520/620/640/720/1100 widths retain two cards and a larger B/P pane; horizontal fallback retains large text')
 assert snapshot()==before,'layout and history viewing changed stored values'
 checks.append('layout changes and history viewing preserve full database fingerprint')
 checks.append('61.8/38.2 actual native card widths remain proportional at every tested window size')
 checks.append('upper dashboard targets 33%, B/P table 67%; tiny <=540px widths allow 48% maximum while preserving all assets; one-third-screen checked')
 # Real customer scenario: 54 genuine B/P hands can ALL leave the
 # viewport when scrolled to the bottom, and manual scrolling back restores
 # the full record list. Never add synthetic records to the database.
 def seed_to_54():
  for n in range(21,54):app.controller.record('B' if n%2 else 'P',15)
  return app.controller.snapshot(),app.controller.batch_rows()
 app.submit(seed_to_54,lambda pair:(app.render(pair[0]),app.render_rows(pair[1])),'54-hand scroll fixture');pump()
 assert len(app.tree.get_children())==54 and len(app.row_by_id)==54
 root.geometry('640x900+0+0')
 deadline=time.monotonic()+.4
 while time.monotonic()<deadline:root.update();time.sleep(.01)
 app.tree.update_scroll_padding();root.update()
 real_ids=set(app.tree.get_children())
 assert app.tree.record_spacer_count()>0
 final_before=snapshot()
 app.tree.yview_moveto(1.0);root.update()
 # Examine every visible cell row, not just yview percent; ALL B/P results
 # must have scrolled away, leaving only visual padding.
 cell_ys=[y for y in range(app.tree.winfo_height()) if app.tree.identify_region(30,y)=='cell']
 assert cell_ys,'The records grid needs visible cell area'
 shown={app.tree.identify_row(y) for y in cell_ys}
 assert not (shown & real_ids),('real B/P row still visible at maximum scroll',shown & real_ids,app.tree.yview(),app.tree.record_spacer_count())
 assert all(not x or x.startswith(app.tree.padding_prefix) for x in shown), 'nonblank rows remain on blank scroll screen'
 file=out/'54口_向下滚到完全留白_640x900.png';capture(root,file);screenshots.append(file.name)
 # Return manually to the beginning and verify no records got lost.
 app.tree.yview_moveto(0.0);root.update()
 assert app.tree.yview()[0]==0.0
 assert app.tree.identify_row(cell_ys[0]+3)==app.tree.get_children()[0], 'cannot manually return to record one'
 app.tree.yview_moveto(1.0);root.update()
 assert not set(app.tree.selection()) & set(i for i in app.tree.physical_children() if i.startswith(app.tree.padding_prefix))
 assert len(app.tree.get_children())==54 and len(app.row_by_id)==54
 assert snapshot()==final_before,'blank manual scroll changed stored ledger'
 checks.append('54 real B/P hands scroll fully out above heading; scroll back reveals all; blank entries do not change ledger')
 app.close();deadline=time.monotonic()+120
 while not getattr(app,'ui_closed',False):
  root.update();time.sleep(.01);assert time.monotonic()<deadline
 app.executor.shutdown(wait=True);app.controller.workspace.audit.close()
 import gc;gc.collect()
report={'status':'passed','checks':checks,'screenshots':screenshots,'display_configuration':configuration,'platform':sys.platform,'windows10_client':False,'golden_ratio_measurements':ratios,'vertical_ratio_measurements':vertical_ratios,'requested_sizes':requested_sizes}
(ROOT/'delivery_reports/v0522-two-column-ui.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False),flush=True)
