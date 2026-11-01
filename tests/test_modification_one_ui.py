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
   # Real plaque has centered title/triangle and symmetric left/right
   # images. Never test dragon/tiger as centered, they flank the plaque.
   ui.draw_banner();x=ui.banner.winfo_width()/2
   assert ui.banner.find_withtag('plaque'),'red plaque must actually be painted'
   assert ui.banner.find_withtag('dragon') and ui.banner.find_withtag('tiger')
   assert ui.dragon_icon.width()>30 and ui.tiger_icon.width()>30
   assert ui.banner.find_withtag('centered')
   # The tiny top toggle is golden whether open or closed.
   arrow=ui.banner.find_withtag('gold-arrow')
   assert len(arrow)==1,'single centered golden toggle triangle'
   assert ui.banner.itemcget(arrow[0],'fill').lower()=='#f4c24c'
   # Asset geometry diagnostics for short Windows screens.
   # Eight asset lines must be within the existing upper card; do not
   # change the B/P sash or button positions just to unclip the final row.
   root.update_idletasks()
   assert len(app.asset_rows)==8,'eight retained asset figures'
   last_caption=app.asset_rows[-1][2]
   last_value=app.asset_rows[-1][3]
   assert last_caption.winfo_ismapped() and last_value.winfo_ismapped()
   assert max(last_caption.winfo_rooty()+last_caption.winfo_height(),
              last_value.winfo_rooty()+last_value.winfo_height()) <= (app.panes.winfo_rooty()+app.panes.sashpos(0)),('last asset row must not be clipped by B/P pane', last_caption.winfo_rooty(), last_caption.winfo_height(), last_value.winfo_rooty(), last_value.winfo_height(), app.panes.winfo_rooty(), app.panes.sashpos(0), ui.banner.winfo_height(), root.geometry(), root.winfo_screenheight())
   for item in ui.banner.find_withtag('centered'):
    left,_,right,_=ui.banner.bbox(item)
    assert abs((left+right)/2-x)<=1,(item,(left+right)/2,x)
   # The actual visible signboard MUST have non-rectangular curved
   # shoulders. Checking only its red color previously allowed a plain box.
   assert ui.banner.find_withtag('plaque-outline'),'gilded curved silhouette'
   assert ui.banner.type(ui.banner.find_withtag('plaque-outline')[0])=='polygon','not a rectangle'
   assert ui.banner.type(ui.banner.find_withtag('plaque')[0])=='polygon','lacquer surface must be curved'
   assert str(ui.banner.itemcget(ui.banner.find_withtag('plaque')[0],'smooth')).lower() in ('1','true'),'rounded shoulders'
   # Both motifs must be completely outside the red/gold plaque, not inside.
   plaque_bbox=ui.banner.bbox(ui.banner.find_withtag('plaque-outline')[0])
   dragon_bbox=ui.banner.bbox(ui.banner.find_withtag('dragon')[0])
   tiger_bbox=ui.banner.bbox(ui.banner.find_withtag('tiger')[0])
   assert dragon_bbox[2]<plaque_bbox[0]-4,('dragon overlaps plaque',dragon_bbox,plaque_bbox)
   assert tiger_bbox[0]>plaque_bbox[2]+4,('tiger overlaps plaque',tiger_bbox,plaque_bbox)
   assert ui.banner.find_withtag('gold-scroll'),'cloud scrolls at the plaque ends'
   assert len(ui.banner.find_withtag('gold-scroll'))>=12,'scalloped cloud ears need multiple curls on both sides'
   assert ui.banner.itemcget(ui.banner.find_withtag('plaque')[0],'fill').lower()=='#890c13','deep wine-red edges'
   assert ui.banner.find_withtag('cloud-ear'),'full billowing cloud silhouette exists'
   assert len(ui.banner.find_withtag('cloud-ear'))==2,'exactly one cloud ear each side'
   assert len(ui.banner.find_withtag('cloud-curl'))==6,'three golden curled waves on each side'
   left=ui.banner.bbox(*ui.banner.find_withtag('scroll-left'))
   right=ui.banner.bbox(*ui.banner.find_withtag('scroll-right'))
   middle=ui.banner.winfo_width()/2
   assert left and right
   assert abs(left[1]-right[1])<=2 and abs(left[3]-right[3])<=2,(left,right)
   assert abs((left[0]+right[2])/2-middle)<=2,(left,right,middle)
   assert abs((left[2]+right[0])/2-middle)<=2,(left,right,middle)
   # The approved reference has a gold-red illuminated center and dark sides.
   if ui._banner_glow is not None:
    glow=ui._banner_glow
    w0,h0=glow.width(),glow.height()
    center=glow.get(w0//2,h0//2)
    left_edge=glow.get(0,h0//2)
    right_edge=glow.get(w0-1,h0//2)
    assert center[0]>left_edge[0]+40 and center[1]>left_edge[1]+35,(center,left_edge)
    assert left_edge==right_edge,(left_edge,right_edge)
    assert ui.banner.find_withtag('lacquer-glow'),'glowing lacquer pixels painted to Tk canvas'
   assert ui.banner.find_withtag('gold-heading'),'upper 81858 heading must be GOLD'
   assert ui.banner.itemcget(ui.banner.find_withtag('gold-heading')[0],'fill').lower()=='#e9ac24'
   assert ui.banner.find_withtag('gold-frame'),'gilded inner curved border'
   assert ui.banner.find_withtag('gold-text'),'calligraphic text visibly painted'
   assert ui.banner.itemcget(ui.banner.find_withtag('gold-text')[0],'fill').lower()=='#ffe990','approved luminous golden-yellow 行书 text'
   assert ui.plaque_font_family,'Windows Chinese calligraphy fallback'
   assert str(app.asset_rows[4][2].cget('foreground'))=='#164cc3','auto blue'
   assert str(app.asset_rows[4][3].cget('foreground'))=='#164cc3','auto amount blue'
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
   # Restore the normally collapsed rules before strict fixed dashboard checks.
   ui.toggle_discipline();root.update_idletasks()
   assert not ui.discipline.winfo_ismapped()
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
   # Verify the new always-visible asset-side block using the user's 62 P
   # scenario, without modifying real test account records.
   old_view=app.view
   summary=Summary(direction=DIRECTION,goal=Decimal(1000))
   for bet in [Decimal('.10'),Decimal(3286),Decimal(25)]+[Decimal('.10')]*59:
    summary.record('P' if DIRECTION=='B' else 'B',-bet)
   summary_view=summary.view()
   fake_virtual=dict(old_view['virtual'],
                     initial='8000',auto_goal='1000',auto_added=summary_view['auto_target'],
                     manual_added=summary_view['manual_target'],
                     combined_added=str(summary.auto_target+summary.manual_target),
                     combined_profit=str(summary.real_for_average-summary.auto_target-summary.manual_target),
                     combined_assets=str(Decimal(8000)+summary.real_for_average-summary.auto_target-summary.manual_target),
                     auto_stage_rows=[dict(x,completed=x['deficit'] in summary.reached) for x in summary_view['distribution']])
   mod=dict(old_view['modification'],current=summary_view)
   mod['settings']=dict(mod['settings'],**{'current.goal':'1000'})
   preview_view=dict(old_view,modification=mod,virtual=fake_virtual,funds='4683.00')
   app.render(preview_view)
   assert '自动累计追加：1100元'==app.auto_goal_total.get()
   assert '手动追加：0元'==app.auto_goal_manual.get()
   assert len(app.asset_rows)==8,'auto/manual embedded and effective count moved to More Functions'
   assert app.asset_rows[3][0].get().startswith(('虚拟追加','本回合虚拟追加'))
   assert app.asset_rows[4][0].get().startswith('自动累计追加')
   assert app.asset_rows[5][0].get().startswith('手动追加')
   assert app.asset_rows[4][1].get()=='1100'
   assert app.asset_rows[5][1].get()=='0'
   assert app.top_scroll is None,'top dashboard must not require scroll'
   assert not hasattr(app,'auto_goal_steps') # no verbose breakdown
   assert not hasattr(app,'auto_goal_assets') # no redundant asset
   assert '本回合虚拟追加：1100' in app.fund_text.get()
   assert '虚拟做盘资产：3583' in app.fund_text.get()
   assert '做盘虚拟盈亏：-4417' in app.fund_text.get()
   assert app.sides['current']['average'].get()=='71'
   assert app.sides['current']['interval'].get()=='93 / 100 / 107'
   # Manually entered amounts are a separate single line; the original
   # seven fund entries show the combined virtual amount only once.
   fake_virtual['manual_added']='200'
   fake_virtual['combined_added']='1300'
   fake_virtual['combined_assets']='3383'
   fake_virtual['combined_profit']='-4617'
   preview_view=dict(preview_view,virtual=fake_virtual)
   app.render(preview_view)
   assert '自动累计追加：1100元'==app.auto_goal_total.get()
   assert '手动追加：200元'==app.auto_goal_manual.get()
   assert app.asset_rows[4][1].get()=='1100'
   assert app.asset_rows[5][1].get()=='200'
   assert '本回合虚拟追加：1300' in app.fund_text.get()
   assert '虚拟做盘资产：3383' in app.fund_text.get()
   assert '做盘虚拟盈亏：-4617' in app.fund_text.get()
   app.render(old_view)
   root.update_idletasks()
   if app.panes.winfo_height()>200:
    pane_height=app.panes.winfo_height()
    golden=round(pane_height*.382)
    allowed_top=round(pane_height*.40)
    target=min(allowed_top,max(golden,app.dashboard.winfo_reqheight()))
    assert abs(app.panes.sashpos(0)-target)<=3,(app.panes.sashpos(0),target,golden)
    assert app.panes.sashpos(0)<=allowed_top+2,'grey upper panel exceeds 40% ceiling'
    if app.dashboard.winfo_reqheight()<=golden:
     assert abs(app.panes.sashpos(0)/pane_height-.382)<.006,'golden ratio should be default'
    assert app.panes.winfo_width()<=round(root.winfo_screenwidth()/3)+8
    assert ui.banner.winfo_height()>=33 and ui.banner.winfo_ismapped()
    assert ui.banner.find_withtag('dragon') and ui.banner.find_withtag('tiger')
    assert ui.banner.find_withtag('plaque'),'signboard should not be mock-only'
    assert '有效口数' in app.effective_count_text.get()
    assert not any('有效口数' in line for line in app.fund_text.get().splitlines())
    assert app.more_extra.winfo_exists()
    # Current, accounts, buttons and last asset entry must remain fully
    # visible without any upper-panel scrolling at this native Windows size.
    bottom_y=app.record_tools_bar.winfo_rooty()
    dimensions={str(w):{'y':w.winfo_rooty(),'bottom':w.winfo_rooty()+w.winfo_height(),
                         'height':w.winfo_height(),'required':w.winfo_reqheight(),
                         'x':w.winfo_rootx(),'width':w.winfo_width(),
                         'manager':w.winfo_manager(),
                         'grid':{key:str(val) for key,val in w.grid_info().items()} if w.winfo_manager()=='grid' else {}}
                for w in (root,app.panes,app.dashboard,app.core_reference,app.bet_controls,
                          app.summary_panels,app.current_panel,app.assets_panel,
                          app.asset_rows[0][2],app.asset_rows[7][2],
                          ui.banner,app.record_tools_bar)}
    print('LAYOUT_GEOMETRY '+json.dumps({'bottom_y':bottom_y,'screen':(root.winfo_screenwidth(),root.winfo_screenheight()),'widgets':dimensions},ensure_ascii=False),flush=True)
    for widget in (app.current_panel,app.assets_panel,app.asset_rows[7][2],
                   app.bet_controls,ui.banner):
     assert widget.winfo_rooty()+widget.winfo_height()<=bottom_y+2,(widget,widget.winfo_rooty(),bottom_y)
    assert app.assets_panel.winfo_rootx()+app.assets_panel.winfo_width()<=root.winfo_rootx()+root.winfo_width()+2,'assets extend past the right edge'
    # Stakes are editable only inside More Functions, not as duplicated main tiers.
    assert len(ui.all25.cards)==25
    assert not app.current_panel.grid_slaves(row=4) # no duplicate label below weighted row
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
   result['checks']=['native window name','real non-rectangular scalloped gold-red plaque with cloud-scroll ends and gold 81858 heading','unmodified raw B/P results','direction-specific settlement','manual clock saves and continues','all 25 always-visible sections in one scrollable original-tools window','details panel','vertical per-round recovery metrics and sorting','editable discipline','10 P losses + manual50 + automatic60 average61','13 dynamic stakes use current average','fixed unscrollable one-third-width dashboard with centered compact banner','effective hands and manual correction controls only in More Functions','blue auto/manual totals adjacent to combined assets','stake tiers editable only in More Functions','62-hand linked auto/manual totals visible once','B/P table retains at least 60 percent of pane','B/P edge-drag automatic vertical scrolling','off-screen range selection excludes visual padding','release cancels scrolling']
   finish('passed');return
  stage[0]+=1;root.after(50,drive)
 except Exception:return finish('failed',traceback.format_exc())
root.after(50,drive);root.mainloop()
