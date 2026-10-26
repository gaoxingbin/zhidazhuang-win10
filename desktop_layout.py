"""Two-column compact dashboard; all data and accounting use the original controller."""
from concurrent.futures import ThreadPoolExecutor
from version_policy import APP_NAME,APP_VERSION,EXCEL_STANDARD

def build(app,root,directory):
    import tkinter as tk
    from tkinter import ttk,messagebox,filedialog
    from tkinter import font as tkfont
    app.tk=tk;app.ttk=ttk;app.messagebox=messagebox;app.filedialog=filedialog;app.root=root
    app.executor=ThreadPoolExecutor(max_workers=1);app.controller=None;app.busy=False;app.suppress_live=False
    app.action_widgets=[];app.edit_widgets=[];app.history_pending=False
    root.title('只打庄81858-1（开发版） — '+APP_NAME+' v'+APP_VERSION)
    sw=root.winfo_screenwidth();sh=root.winfo_screenheight()
    width=max(1,round(sw/3));height=min(sh,max(500,sh-80))
    root.geometry(f'{width}x{height}+{max(0,sw-width-8)}+20');root.minsize(min(340,width),min(500,height));root.resizable(True,True)
    sizes={'base':10,'stats':11,'fund':11,'fund_compact':10,'rows':10,'head':10,'core_title':12,
           'core_label':11,'core_value':11,'preview_label':10,'preview_value':10,'record_button':12}
    bold={'stats','fund','fund_compact','head','core_title','core_label','core_value','record_button'}
    app.ui_fonts={key:tkfont.Font(root,family='Microsoft YaHei',size=size,weight='bold' if key in bold else 'normal') for key,size in sizes.items()}
    style=ttk.Style(root);style.theme_use('clam')
    for kind in ('TLabel','TButton','TCheckbutton','TEntry','TCombobox'):style.configure(kind,font=app.ui_fonts['base'])
    style.configure('TLabelframe.Label',font=app.ui_fonts['core_title'])
    style.configure('Records.Treeview',font=app.ui_fonts['rows'],rowheight=23)
    style.configure('Treeview.Heading',font=app.ui_fonts['head'])
    style.configure('RecordTools.TButton',font=('Microsoft YaHei',8),padding=(1,1))
    for name,key in [('CoreLabel.TLabel','core_label'),('CoreValue.TLabel','core_value'),('PreviewLabel.TLabel','preview_label'),('PreviewValue.TLabel','preview_value')]:
        style.configure(name,font=app.ui_fonts[key],foreground='#b71932' if name=='CoreValue.TLabel' else '#222222')
    app.notice=tk.StringVar(value='正在检查和打开数据库……')
    ttk.Label(root,textvariable=app.notice,foreground='#744219',anchor='w').pack(fill='x',padx=6,pady=(1,0))
    panes=ttk.Panedwindow(root,orient='vertical');panes.pack(fill='both',expand=True);app.panes=panes
    upper=ttk.Frame(panes);lower=ttk.Frame(panes);panes.add(upper,weight=33);panes.add(lower,weight=67)
    # The upper controls target 33%, and the bottom B/P records target 67%.
    # The existing two-column cards retain their independent 61.8/38.2 split.
    scroll=tk.Canvas(upper,highlightthickness=0,height=100);scroll.grid(row=0,column=0,sticky='nsew');app.top_scroll=scroll
    upper.columnconfigure(0,weight=1);upper.rowconfigure(0,weight=1)
    v=ttk.Scrollbar(upper,orient='vertical',command=scroll.yview);v.grid(row=0,column=1,sticky='ns')
    horizontal=ttk.Scrollbar(upper,orient='horizontal',command=scroll.xview)
    scroll.configure(yscrollcommand=v.set,xscrollcommand=horizontal.set)
    top=ttk.Frame(scroll,padding=(2,0));item=scroll.create_window((0,0),window=top,anchor='nw');app.dashboard=top
    top.columnconfigure(0,weight=1)
    compact_asset_labels=[False]
    # At narrow widths abbreviate captions, never values; original captions
    # return on enlargement. These aliases change display text only.
    asset_aliases={'本回合账户资产':'本回合资产','初始账户资产':'初始资产',
                   '虚拟做盘资产':'虚拟资产','本回合虚拟追加':'虚拟追加',
                   '账户回合实盈亏':'账户实盈亏','做盘虚拟盈亏':'做盘盈亏'}
    # Golden-ratio cards, aligned values and a neutral divider make the
    # frequently used current-round figures easy to scan.
    # A narrow window can scroll horizontally instead of truncating numbers or
    # shrinking the requested larger fonts. The dashboard always stays two columns.
    def size_content(event=None):
        minimum=top.winfo_reqwidth();available=scroll.winfo_width()
        short=available<600
        if compact_asset_labels[0]!=short:
            compact_asset_labels[0]=short
            if hasattr(app,'align_assets'):app.align_assets()
        scroll.itemconfigure(item,width=max(minimum,available))
        scroll.configure(scrollregion=scroll.bbox('all'))
        if minimum>available:horizontal.grid(row=1,column=0,sticky='ew')
        else:horizontal.grid_remove();scroll.xview_moveto(0)
    top.bind('<Configure>',size_content);scroll.bind('<Configure>',size_content)
    core=ttk.Frame(top);core.grid(row=0,column=0,sticky='ew');core.columnconfigure(0,weight=1)
    app.core_reference=core
    header_tools=ttk.Frame(root,padding=(4,0));header_tools.pack(before=panes,fill='x')
    ttk.Label(header_tools,text='本回合',font=app.ui_fonts['core_title']).pack(side='left',padx=3)
    app.default_window_width=width
    normal_geometry=[None]
    def toggle_zoom():
        if root.state()=='zoomed' or normal_geometry[0] is not None:
            root.state('normal')
            if normal_geometry[0] is not None:root.geometry(normal_geometry[0])
            normal_geometry[0]=None;zoom_button.configure(text='放大 ↗')
        else:
            normal_geometry[0]=root.geometry()
            try:root.state('zoomed')
            except tk.TclError:root.geometry(f'{sw}x{max(500,sh-70)}+0+0')
            zoom_button.configure(text='还原 ↙')
    zoom_button=ttk.Button(header_tools,text='放大 ↗',command=toggle_zoom)
    zoom_button.pack(side='right',padx=2);app.zoom_button=zoom_button

    app.bet=tk.StringVar(value='30');app.direction=tk.StringVar(value='庄');app.manual=tk.BooleanVar(value=False)
    bet_controls=ttk.Frame(core);bet_controls.grid(row=1,column=0,sticky='ew',pady=(0,1));app.bet_controls=bet_controls
    ttk.Label(bet_controls,text='下一注：',style='CoreLabel.TLabel').grid(row=0,column=0,sticky='w')
    entry=ttk.Entry(bet_controls,textvariable=app.bet,width=7,justify='center');entry.grid(row=0,column=1,padx=2);app.edit_widgets.append((entry,'normal'))
    entry=ttk.Combobox(bet_controls,textvariable=app.direction,values=('庄','闲'),state='readonly',width=3);entry.grid(row=0,column=2,padx=2);app.edit_widgets.append((entry,'readonly'))
    app.record_buttons=[]
    for column,text,result,color in [(3,'记录庄 B','B','#c92336'),(4,'记录闲 P','P','#1558bb')]:
        button=tk.Button(bet_controls,text=text,fg=color,font=app.ui_fonts['record_button'],padx=6,pady=1,command=lambda r=result:app.record(r))
        button.grid(row=0,column=column,padx=2,sticky='ew');app.record_buttons.append(button)
    # The derivative's sole net-goal input drives the reconstructed plan.
    # Store it as configuration; edits never rewrite real ledger events.
    app.expected_profit=tk.StringVar(value='')
    goal_panel=ttk.Frame(bet_controls);app.expected_profit_panel=goal_panel
    ttk.Label(goal_panel,text='预盈：',style='CoreLabel.TLabel').pack(side='left')
    goal_entry=ttk.Entry(goal_panel,textvariable=app.expected_profit,width=7,justify='center')
    goal_entry.pack(side='left');app.expected_profit_entry=goal_entry
    app.edit_widgets.append((goal_entry,'normal'))
    app.progression_goal=app.expected_profit;app.rebuilt_plan_active=True;app.goal_dirty=False;app.goal_loading=False
    app.follow_target=tk.BooleanVar(value=False)
    # Always on the RIGHT of the "记录闲 P" action, never below it.
    # On an especially narrow screen the existing top horizontal scroll
    # lets the user reach this field without changing other controls.
    goal_panel.grid(row=0,column=5,sticky='w',padx=(3,0))
    from virtual_profit_allocation import attach_allocation_panel
    allocation_panel=attach_allocation_panel(app,bet_controls,tk,ttk)
    allocation_panel.grid(row=1,column=5,sticky='nw',padx=(3,0))
    app.target_summary=tk.StringVar(value='预盈换算：请输入目标')
    target_window=tk.Toplevel(root)
    target_window.withdraw()
    target_window.title('只打庄81858-1 20口换算试算')
    target_window.geometry('780x560')
    target_window.minsize(640,430)
    target_body=ttk.Frame(target_window,padding=12)
    target_body.pack(fill='both',expand=True)
    ttk.Label(target_body,text='预盈比例换算（不改变真实账户）').pack(anchor='w')
    ttk.Label(target_body,text='新增在该口输后生效：先分摊已经发生的差口，再补一次5%佣金；实际输赢仍按原版逐口结算。',wraplength=530).pack(anchor='w')
    target_details=tk.StringVar(value='请输入预盈金额')
    ttk.Label(target_body,textvariable=target_details,justify='left',wraplength=430).pack(anchor='w',pady=10)
    target_row_status=tk.StringVar(value='以下20行仅为编号占位；未核验金额不会伪装成正式下注计划。')
    ttk.Label(target_body,textvariable=target_row_status,wraplength=530).pack(anchor='w')
    target_table_frame=ttk.Frame(target_body)
    target_rows=ttk.Treeview(target_table_frame,columns=('hand','stake','win_net','virtual','cumulative','loss','weighted','minimum'),show='headings',height=8)
    for key,title,width in [('hand','口数',55),('stake','实际下注',90),('win_net','庄赢扣佣净赢',110),('virtual','本口输后新增',110),('cumulative','累计虚拟目标',110),('loss','全输累计真亏',110),('weighted','下口净回收均额',120),('minimum','下一口参考',110)]:
        target_rows.heading(key,text=title)
        target_rows.column(key,width=width,anchor='center')
    target_table_frame.pack(fill='both',expand=True,pady=6)
    target_scroll=ttk.Scrollbar(target_table_frame,orient='vertical',command=target_rows.yview)
    target_rows.configure(yscrollcommand=target_scroll.set)
    target_rows.pack(side='left',fill='both',expand=True)
    target_scroll.pack(side='right',fill='y')
    target_xscroll=ttk.Scrollbar(target_table_frame,orient='horizontal',command=target_rows.xview)
    target_rows.configure(xscrollcommand=target_xscroll.set)
    target_xscroll.pack(side='bottom',fill='x')
    for hand in range(1,21):
        target_rows.insert('', 'end',iid='target-hand-'+str(hand),values=(hand,'—','—','—','—','—','—','—'))

    trial_view_active=[False]
    def show_trial_reference_rows():
        """Show historical arithmetic trial only, never mark source approved."""
        trial_view_active[0]=True
        from twenty_hand_target import TRIAL_REFERENCE_STAKES, trial_reference_audit, money
        from decimal import Decimal
        audit=trial_reference_audit()
        if not audit['matches_spoken_total']:
            raise ValueError('20口试算合计未通过核对')
        from twenty_hand_target import scale_reference
        # Apply the same minimum-positive-stake gate as the main preview.
        # Even a read-only trial must not display a rounded $0.00 wager.
        factor=scale_reference(app.expected_profit.get())['ratio']
        cumulative=Decimal('0')
        for hand,base in enumerate(TRIAL_REFERENCE_STAKES,1):
            stake=money(money(base)*factor)
            cumulative=money(cumulative+stake)
            from twenty_hand_table import trial_table_values
            target_rows.item('target-hand-'+str(hand),
                             values=trial_table_values(hand, stake, cumulative))
        target_row_status.set('20口历史试算（未经来源批准）：基准全输累计458.15；当前假设全输累计 '+str(cumulative)+'；不是实际账户亏损，不可作为自动下注指令。')
        # The live advisory hand follows the CURRENT round, not global S.
        # This label remains on the main screen when detail window is hidden.
        from twenty_hand_target import next_reference_hand
        round_count=app.view.get('state',{}).get('G',0) if hasattr(app,'view') else 0
        next_hand=next_reference_hand(round_count)
        if next_hand is None:
            app.target_next_stake.set('20口试算范围已结束（待核验）')
        else:
            next_stake=money(money(TRIAL_REFERENCE_STAKES[next_hand-1])*factor)
            app.target_next_stake.set('第'+str(next_hand)+'口试算：'+str(next_stake)
                +'（待核验，不是下注指令）')

    def clear_target_rows():
        target_row_status.set('20口基准未核验；仅显示占位，不提供下注指令。')
        if hasattr(app,'target_next_stake'):
            app.target_next_stake.set('下一口参考金额：待核验')
        for hand in range(1,21):
            target_rows.item('target-hand-'+str(hand),values=(hand,'—','—','—','—','—','—','—'))
    def set_verified_target_rows(reference_stakes,virtual_increments,*,source_approved=False):
        """Populate only after all twenty source amounts pass audit."""
        from twenty_hand_target import verified_scaled_rows
        try:
            rows=verified_scaled_rows(reference_stakes,virtual_increments,app.expected_profit.get(),source_approved=source_approved)
        except (ValueError,ArithmeticError):
            app.target_verified_source=None
            clear_target_rows()
            raise
        trial_view_active[0]=False
        target_row_status.set('20口金额已通过人工来源批准和数值校验；仍为只读参考，不会自动下注。')
        app.target_verified_source=(tuple(reference_stakes),tuple(virtual_increments),source_approved)
        # Only expose an advisory figure; do not write app.bet or actual ledger.
        # G is the current-round hand count; S is the all-history count.
        # Resetting a round must not continue the previous round's index.
        from twenty_hand_target import next_reference_hand
        round_count=app.view.get('state',{}).get('G',0) if hasattr(app,'view') else 0
        next_hand=next_reference_hand(round_count)
        app.target_next_stake.set('第'+str(next_hand)+'口参考下注：'+str(rows[next_hand-1].actual_stake) if next_hand is not None else '已超出前20口试算范围')
        from twenty_hand_table import verified_table_values
        for item in rows:
            target_rows.item('target-hand-'+str(item.hand),
                             values=verified_table_values(item, app.expected_profit.get()))
        return rows
    app.set_verified_target_rows=set_verified_target_rows
    app.target_verified_source=None
    app.target_next_stake=tk.StringVar(value='下一口参考金额：待核验')
    # Visible even while the 20-hand detail window stays collapsed.
    ttk.Label(goal_panel,textvariable=app.target_next_stake).pack(side='left',padx=2)
    ttk.Label(target_body,textvariable=app.target_next_stake,wraplength=430).pack(anchor='w')
    def refresh_trial_reference_rows():
        if trial_view_active[0]:
            show_trial_reference_rows()
    app.refresh_trial_reference_rows=refresh_trial_reference_rows
    app.target_actual_round=tk.StringVar(value='当前回合真实盈亏：尚无记录')
    ttk.Label(target_body,textvariable=app.target_actual_round,wraplength=530).pack(anchor='w')
    def update_actual_round_target(view):
        """Show current round and historical REAL ledger separately; no writes."""
        if getattr(app,'rebuilt_plan_active',False) and getattr(app,'_rebuilt_live',None):
            live=app._rebuilt_live
            app.target_actual_round.set('历史真实净盈亏：'+str(view['state']['L'])
                +'；当前差口 '+str(live['deficit'])+'；累计计划目标 '+str(live['planned_target'])
                +'；每口净回收 '+str(live['net_average'])+'；实际参考 '+str(live['stake'])+'。'+live['status'])
            return
        from twenty_hand_target import money, minimum_recovery_stake, cumulative_real_loss, scale_reference, capped_recovery_scenario
        try:
            settled=money(view['state']['I'])
            historical=money(view['state']['L'])
            loss=cumulative_real_loss(view['state'])
            app.target_actual_round.set('当前回合真实盈亏：'+str(settled)+'；历史真实净盈亏：'+str(historical)+'；历史累计真实净亏损：'+str(loss))
            if app.expected_profit.get().strip():
                # Match the main preview gate: reject targets whose scaled first wager rounds to zero.
                scale_reference(app.expected_profit.get())
                recovery=minimum_recovery_stake(loss,app.expected_profit.get())
                cap_result=capped_recovery_scenario(loss,app.expected_profit.get())
                if cap_result['meets_target_at_cap']:
                    app.target_actual_round.set(app.target_actual_round.get()
                        +'；假设未来20口庄赢的最低回收注：'+str(recovery)
                        +'；本目标参考上限：'+str(cap_result['reference_cap']))
                else:
                    app.target_actual_round.set(app.target_actual_round.get()
                        +'；理论最低回收注：'+str(recovery)
                        +'；本目标参考上限：'+str(cap_result['reference_cap'])
                        +'；目标暂时无法达到（不能超上限加码）')
        except (KeyError,TypeError,ValueError,ArithmeticError):
            app.target_actual_round.set('当前回合真实盈亏：暂不可试算（检查预盈输入）')
    app.update_actual_round_target=update_actual_round_target

    def refresh_rebuilt_plan(view=None):
        from core.target_progression import build_plan, live_advice
        from decimal import Decimal
        from twenty_hand_target import money
        app._rebuilt_live=None
        try:
            text=app.expected_profit.get().strip()
            if not text:
                clear_target_rows();target_summary_text='预盈留空：沿用原版计算'
                app.target_summary.set(target_summary_text);target_details.set(target_summary_text)
                target_row_status.set('填写预盈后，自动生成新分摊明细。')
                return
            result=build_plan(text)
            if not app.goal_loading:
                for variable,value in zip(app.tiers['current'],result['tiers']):variable.set(str(value))
            for row in result['rows']:
                n=row['hand']
                next_stake=result['rows'][n]['stake'] if n<20 else result['recovery']
                weighted=money((row['loss_total']+row['virtual_total'])/Decimal(n))
                target_rows.item('target-hand-'+str(n),values=(n,str(row['stake']),str(row['win_net']),
                    str(row['added']),str(row['virtual_total']),str(row['loss_total']),str(weighted),str(next_stake)))
            target_row_status.set('下风＝本回合闲减庄；5/10/15/20关口每回合各追加一次；手工追加另计。')
            target_details.set('指定路径：前20口全输累计 '+str(result['loss_total'])
                +'；目标 '+str(result['target'])+'；随后20口每口 '+str(result['recovery'])
                +' 全庄赢，扣佣净利 '+str(result['cap_net_if_all_win'])+'；与目标差额 '+str(result['difference_from_target'])+'。'+result['status']+'。混合输赢按真实账目重算。')
            app.target_summary.set('起注 '+str(result['start'])+' / 上限 '+str(result['baseline_recovery'])+('；目标无法达到' if not result['target_reachable_at_cap'] else ''))
            actual=view if view is not None else getattr(app,'view',None)
            if actual is not None:
                state=actual['state'];v=actual['virtual']
                real=Decimal(v['real_round_profit'])
                anchor=Decimal(str(state['L']))-real
                manual=v.get('manual_target',v['target'])
                advice=live_advice(state,text,actual.get('target_peak',max(0,-int(state['F']))),manual,
                                   real)
                app._rebuilt_live=advice
                app.target_next_stake.set(advice['mode']+'：'+str(advice['stake'])+'元；'+advice['status'])
                if hasattr(app,'follow_target') and app.follow_target.get():
                    app.bet.set(str(advice['stake']));app.direction.set('庄')
            else:app.target_next_stake.set('下一口参考：'+str(result['start'])+'元')
        except (ValueError,ArithmeticError,KeyError) as error:
            clear_target_rows();app.target_summary.set('预盈输入不可用')
            target_details.set(str(error));target_row_status.set('请检查目标金额；实际记录保持不变。')
    app.render_rebuilt_plan=refresh_rebuilt_plan

    def update_target_preview(*_):
        if getattr(app,'rebuilt_plan_active',False):
            refresh_rebuilt_plan()
            if not app.goal_loading:
                app.goal_dirty=True
                if hasattr(app,'queue_progression_goal'):app.queue_progression_goal()
            return
        from decimal import Decimal
        from twenty_hand_target import (
            scale_reference, money, minimum_recovery_stake, recovery_profit_audit,
            capped_recovery_scenario, unverified_trial_loss)
        try:
            info=scale_reference(app.expected_profit.get())
            # A proportional, hypothetical 20-loss scenario, NOT recorded losses.
            # Match the actual twenty cent-rounded rows in the trial table.
            # This historical trial is NOT approved for any real wager.
            scenario_loss=unverified_trial_loss(info['target'])
            recovery=minimum_recovery_stake(scenario_loss,info['target'])
            audit=recovery_profit_audit(scenario_loss,info['target'],recovery)
            target_details.set('目标：'+str(info['target'])+'；比例起注：'+str(info['minimum_stake'])
                +'；基准回收：'+str(info['reference_recovery_stake'])
                +'；假设20口累计亏损：'+str(scenario_loss)
                +'；回收金额(向上取整)：'+str(recovery)
                +'；假设随后20口庄赢的净利：'+str(audit['net_after_wins'])
                +'。此为数学试算，20口逐笔基准尚未核验。')
            cap_status=capped_recovery_scenario(scenario_loss,info['target'])
            if not cap_status['meets_target_at_cap']:
                target_details.set(target_details.get()+'；最高参考下注 '+str(cap_status['reference_cap'])
                    +'；目标暂时无法达到（不可加注突破上限）。')
                app.target_summary.set('起注 '+str(info['minimum_stake'])+' / 上限 '
                    +str(cap_status['reference_cap'])+'；目标暂时无法达到（未核验）')
            else:
                app.target_summary.set('参考起注 '+str(info['minimum_stake'])+' / 回收 '
                    +str(recovery)+' / 上限 '+str(cap_status['reference_cap'])+'（未核验）')
            if app.target_verified_source is not None:
                source_stakes,source_virtual,approved=app.target_verified_source
                set_verified_target_rows(source_stakes,source_virtual,source_approved=approved)
            elif trial_view_active[0]:
                show_trial_reference_rows()
            if hasattr(app,'view'):
                update_actual_round_target(app.view)
        except (ValueError,ArithmeticError) as error:
            # Invalid input revokes the cached approval; do not silently reuse it
            # after a later target edit or ledger reload.
            app.target_verified_source=None
            trial_view_active[0]=False
            clear_target_rows()
            if hasattr(app,'view'):
                update_actual_round_target(app.view)
            target_details.set('预盈换算不可用：'+str(error))
            app.target_summary.set('预盈换算：输入无效或基准未核验')
    app.expected_profit.trace_add('write',update_target_preview)
    update_target_preview()
    def hide_target():
        target_window.withdraw()
    def toggle_target():
        if target_window.state()=='withdrawn':
            target_window.deiconify()
            target_window.lift()
        else:
            hide_target()
    target_window.protocol('WM_DELETE_WINDOW',hide_target)
    def open_trial_reference_rows():
        # An unapproved trial must never coexist with a cached approved
        # next-hand stake. This only clears advisory UI state, not ledger data.
        app.target_verified_source=None
        app.target_next_stake.set('下一口参考金额：待核验（试算不可作为下注指令）')
        try:
            show_trial_reference_rows()
        except (ValueError,ArithmeticError) as error:
            trial_view_active[0]=False
            clear_target_rows()
            target_row_status.set('无法显示试算：'+str(error))
    ttk.Button(target_body,text='刷新重建明细',command=update_target_preview).pack(anchor='e')
    ttk.Checkbutton(goal_panel,text='跟随参考',variable=app.follow_target,command=refresh_rebuilt_plan).pack(side='left',padx=2)
    ttk.Button(target_body,text='隐藏',command=hide_target).pack(anchor='e')
    ttk.Button(header_tools,text='20口换算 ▾',command=toggle_target).pack(side='right',padx=2)
    ttk.Label(goal_panel,textvariable=app.target_summary).pack(side='left',padx=3)
    summary_panels=ttk.Frame(core);summary_panels.grid(row=2,column=0,sticky='ew');app.summary_panels=summary_panels
    # 55:34 rounds to 61.8:38.2 at screen-pixel precision, without
    # forcing a 1000-pixel minimum for Tk's integer uniform-group units.
    summary_panels.columnconfigure(0,weight=55,uniform='summary');summary_panels.columnconfigure(2,weight=34,uniform='summary')
    current=ttk.LabelFrame(summary_panels,text='当前回合',padding=(4,1));current.grid(row=0,column=0,sticky='nsew')
    divider=tk.Frame(summary_panels,bg='#8e969f',width=2);divider.grid(row=0,column=1,sticky='ns',padx=4,pady=1);app.summary_divider=divider
    assets=ttk.LabelFrame(summary_panels,text='本回合资产',padding=(4,1));assets.grid(row=0,column=2,sticky='nsew')
    app.current_panel=current;app.assets_panel=assets
    app.sides={side:{key:tk.StringVar(value='—') for key in ('count','bp','rate','diff','profit','average','interval')} for side in ('current','history')}
    app.tiers={side:[tk.StringVar(value=value) for value in ('30','100','200','300')] for side in ('current','history')}
    app.tier_text={side:tk.StringVar(value='—') for side in ('current','history')}
    current.columnconfigure(1,weight=0);current.columnconfigure(3,weight=0)
    fields=[(0,0,'已开','count'),(0,2,'庄/闲','bp'),(1,0,'胜率','rate'),(1,2,'庄闲差','diff'),(2,0,'做盘盈亏','profit')]
    for row,column,label,key in fields:
        ttk.Label(current,text=label+'：').grid(row=row,column=column,sticky='w')
        w=ttk.Label(current,textvariable=app.sides['current'][key],font=app.ui_fonts['stats'],anchor='w')
        w.grid(row=row,column=column+1,columnspan=3 if key=='profit' else 1,sticky='w',padx=0)
        if key=='profit':app.profit_indicator=w
    tierbox=ttk.Frame(current);tierbox.grid(row=3,column=0,columnspan=4,sticky='ew',pady=(1,1))
    for i,var in enumerate(app.tiers['current']):
        tierbox.columnconfigure(i,weight=1)
        entry=ttk.Entry(tierbox,textvariable=var,width=4,justify='right',foreground='#c92336' if i==3 else '#222222');entry.grid(row=0,column=i,sticky='ew',padx=1);app.edit_widgets.append((entry,'normal'))
    compact=ttk.Frame(current);compact.grid(row=4,column=0,columnspan=4,sticky='ew');app.core_current=compact
    app.preview_totals={kind:tk.StringVar(value='—') for kind in ('win','loss')}
    app.preview_averages={kind:tk.StringVar(value='—') for kind in ('win','loss')}
    app.history_totals={kind:tk.StringVar(value='—') for kind in ('win','loss')}
    app.history_averages={kind:tk.StringVar(value='—') for kind in ('win','loss')}
    app.win_preview=tk.StringVar(value='假如赢：—');app.loss_preview=tk.StringVar(value='假如输：—')
    app.win_history_preview=tk.StringVar(value='历史盈亏 —');app.loss_history_preview=tk.StringVar(value='历史盈亏 —')
    for row,kind,title in [(0,'win','假如赢：'),(1,'loss','假如输：')]:
        for column,text,var in [(0,title,None),(1,None,app.preview_totals[kind]),(2,'平均：',None),(3,None,app.preview_averages[kind])]:
            ttk.Label(compact,text=text or '',textvariable=var or '',style='PreviewValue.TLabel' if var is not None else 'PreviewLabel.TLabel').grid(row=row,column=column,sticky='w',padx=(0,2),pady=1)
    # Combine two short live figures in one row; the same StringVars,
    # update callbacks and financial formulas remain completely unchanged.
    for column,label,value in [(0,'加权平均负：',app.sides['current']['average']),(2,'动态下注：',app.sides['current']['interval'])]:
        ttk.Label(compact,text=label,style='CoreLabel.TLabel').grid(row=2,column=column,sticky='w',pady=0)
        ttk.Label(compact,textvariable=value,style='CoreValue.TLabel',anchor='e').grid(row=2,column=column+1,sticky='w',padx=(0,2),pady=0)
    ttk.Label(compact,text='注码区间：',style='CoreLabel.TLabel').grid(row=3,column=0,columnspan=2,sticky='w',pady=0)
    ttk.Label(compact,textvariable=app.tier_text['current'],style='CoreValue.TLabel',anchor='e').grid(row=3,column=2,columnspan=2,sticky='w',pady=0)
    app.fund_text=tk.StringVar(value='账户检查中……')
    # Each amount starts immediately after its own colon, leaving no blank value column.
    # Accounting values and all seven original asset lines stay unchanged.
    asset_grid=ttk.Frame(assets);asset_grid.pack(fill='x',anchor='nw')
    app.asset_rows=[]
    for i in range(7):
        caption=tk.StringVar(value='');value=tk.StringVar(value='—')
        line=ttk.Frame(asset_grid);line.pack(anchor='w',fill='x')
        label=ttk.Label(line,textvariable=caption,anchor='w')
        number=ttk.Label(line,textvariable=value,font=app.ui_fonts['fund_compact' if i==6 else 'fund'],anchor='w')
        label.pack(side='left')
        number.pack(side='left')
        app.asset_rows.append((caption,value,label,number))
    def align_assets(*_):
        lines=app.fund_text.get().splitlines()
        for i,(caption,value,_,__) in enumerate(app.asset_rows):
            text=lines[i] if i<len(lines) else ''
            title,separator,number=text.partition('：')
            shown=asset_aliases.get(title,title) if compact_asset_labels[0] else title
            # Keep the exact full count, just remove visual spaces in narrow mode.
            shown_number=number.replace(' / ','/') if compact_asset_labels[0] and title=='有效口数' else number
            caption.set(shown+'：' if separator else shown);value.set(shown_number if separator else '')
    app.align_assets=align_assets
    app.fund_text.trace_add('write',align_assets);align_assets()
    virtual_edit_bar=ttk.Frame(assets);virtual_edit_bar.pack(fill='x',pady=(1,0))
    for text,command in [('修改虚拟追加',app.edit_virtual_total),('追加归零',app.zero_virtual_total)]:
        b=ttk.Button(virtual_edit_bar,text='修改追加' if text=='修改虚拟追加' else text,command=command,style='RecordTools.TButton');b.pack(side='left',padx=1);app.action_widgets.append(b)
    controls=ttk.Frame(top)
    checkbox=ttk.Checkbutton(controls,text='下一口重开回合',variable=app.manual);app.edit_widgets.append((checkbox,'normal'))
    control_widgets=[checkbox]
    for label,fn in [('和局（不计口）',lambda:app.record('T')),('预览',app.preview),('保存注码',app.save_tiers)]:
        b=ttk.Button(controls,text=label,command=fn);control_widgets.append(b);app.action_widgets.append(b)
    tools=ttk.Frame(top)
    operations=[('逐笔追加虚拟利润',app.append_virtual),('重新做盘（仅虚拟）',app.reset_virtual),('虚拟追加历史',app.virtual_history),('资金存取',app.cash),('初始资金',app.initial),('完整导出/备份',app.backup),('自动导入旧版',app.import_complete),('选择文件导入',lambda:app.import_complete(True)),('恢复备份',app.restore_backup),('按口号更正',app.correct_history),('重试备份',app.retry),('自动自检',app.check),('历史回合',app.rounds),('走势图',app.graph),('导出历史',app.export),('流水统计',app.turnover)]
    buttons=[]
    for label,fn in operations:
        b=ttk.Button(tools,text=label,command=fn);buttons.append(b);app.action_widgets.append(b)
    app.tool_buttons=buttons
    def wrap_buttons(widgets,available):
        available=max(200,available-2);used=0;row=0;column=0
        for widget in widgets:
            width=widget.winfo_reqwidth()+2
            if used and used+width>available:row+=1;column=0;used=0
            widget.grid(row=row,column=column,padx=0,pady=0,sticky='w')
            used+=width;column+=1
    controls.bind('<Configure>',lambda e:wrap_buttons(control_widgets,e.width))
    app.preview_text=tk.StringVar(value='');app.batch=tk.StringVar(value='1')
    bar=ttk.Frame(upper,padding=(4,0));bar.grid(row=2,column=0,sticky='ew');app.record_tools_bar=bar
    # Keep record actions fixed with the upper controls, outside the B/P table.
    # The upper dashboard alone scrolls if the screen is too short.
    batch_label=ttk.Label(bar,text='批次',font=('Microsoft YaHei',8))
    entry=ttk.Entry(bar,textvariable=app.batch,width=6,font=('Microsoft YaHei',8));app.edit_widgets.append((entry,'normal'))
    record_tools=[batch_label,entry]
    for label,fn in [('查询',app.query_batch),('修改',app.edit_selected),('删除',app.delete_selected),('全选',app.select_all),('撤销N口',app.undo_recent),('总览',app.overview)]:
        b=ttk.Button(bar,text=label,command=fn,style='RecordTools.TButton');record_tools.append(b);app.action_widgets.append(b)
    bar.bind('<Configure>',lambda e:wrap_buttons(record_tools,e.width))
    table=ttk.Frame(lower);table.pack(fill='both',expand=True,padx=1,pady=1)
    columns=('count','result','bet','profit','round','round_diff','round_profit','history_profit','funds','end')
    labels=('全局口数','庄闲','注额','本口盈亏','回合号','回合差','回合真实盈亏','累计真实盈亏','真实总资金','结算类型')
    class ScrollableRecords(ttk.Treeview):
        """Treeview with visual-only trailing scroll space for any record count.

        Blank padding is not a ledger row, a query result or a selection.
        get_children() exposes only real B/P rows so edit/delete/select-all
        and the existing native acceptance suite retain their exact behavior.
        """
        padding_prefix='__bp_ui_scroll_padding_'
        def get_children(self,item=None):
            return tuple(i for i in super().get_children(item) if not str(i).startswith(self.padding_prefix))
        def physical_children(self):
            return super().get_children()
        def record_spacer_count(self):
            return len(self.physical_children())-len(self.get_children())
        def update_scroll_padding(self):
            real_count=len(self.get_children())
            old_pads=[i for i in self.physical_children() if str(i).startswith(self.padding_prefix)]
            # The user can scroll the entire real history completely
            # ABOVE the viewport. Keep a whole viewport of visual-only blank
            # rows *after* the last real hand at every history length (1, 54,
            # 2500, ...). Scrolling upward again reveals the original rows.
            # The blank rows are NOT database entries, bets, or history rows.
            row_height=max(1,int(style.lookup('Records.Treeview','rowheight') or 23))
            visible=max(1,self.winfo_height()//row_height)
            desired=visible+3 if real_count else 0
            for iid in old_pads[desired:]:self.delete(iid)
            for k in range(len(old_pads),desired):
                self.insert('','end',iid=self.padding_prefix+str(k),values=('',)*len(columns),tags=('ui_scroll_blank',))
            # Keep all padding after real records even if real rows were
            # just reloaded while the existing padding was still present.
            for iid in [i for i in self.physical_children() if str(i).startswith(self.padding_prefix)]:
                self.move(iid,'','end')
            # No selection of any synthetic space.
            rejected=[i for i in super().selection() if str(i).startswith(self.padding_prefix)]
            if rejected:self.selection_remove(rejected)
    app.tree=ScrollableRecords(table,columns=columns,show='headings',height=26,selectmode='extended',style='Records.Treeview')
    app.tree.bind('<Configure>',lambda e:app.tree.update_scroll_padding(),add='+')
    app.tree.bind('<<TreeviewSelect>>',lambda e:app.tree.update_scroll_padding() if any(
        str(i).startswith(app.tree.padding_prefix) for i in app.tree.selection()) else None,add='+')
    for key,label in zip(columns,labels):
        # Preserve all ten columns and horizontal scrolling; front-load narrow-window essentials.
        preferred={'count':67,'result':49,'bet':75,'profit':95}
        app.tree.heading(key,text=label);app.tree.column(key,width=preferred.get(key,110),minwidth=45,anchor='center' if key in ('result','end') else 'e',stretch=True)
    for result,color in [('B','#c92336'),('P','#1558bb')]:app.tree.tag_configure(result,foreground=color,font=('Microsoft YaHei',14,'bold'))
    app.tree.grid(row=0,column=0,sticky='nsew');table.columnconfigure(0,weight=1);table.rowconfigure(0,weight=1)
    # The scrollbar is always visible. Non-ledger blank padding makes it
    # usable even for the first recorded B/P hand. No automatic scrolling.
    sy=ttk.Scrollbar(table,orient='vertical',command=app.tree.yview);sy.grid(row=0,column=1,sticky='ns');app.record_vertical_scrollbar=sy
    sx=ttk.Scrollbar(table,orient='horizontal',command=app.tree.xview);sx.grid(row=1,column=0,sticky='ew');app.tree.configure(yscrollcommand=sy.set,xscrollcommand=sx.set)
    app.tree.bind('<Double-1>',lambda e:app.edit_selected());app.tree.bind('<Delete>',lambda e:app.delete_selected());app.tree.bind('<Control-a>',lambda e:app.select_all())
    def press(e):
        app.drag_anchor=app.tree.identify_row(e.y);app.drag_base=set(app.tree.selection()) if e.state&4 else set()
    def drag(e):
        ids=list(app.tree.get_children());end=app.tree.identify_row(e.y)
        if getattr(app,'drag_anchor','') in ids and end in ids:
            a,b=sorted((ids.index(app.drag_anchor),ids.index(end)));app.tree.selection_set(list(app.drag_base|set(ids[a:b+1])))
        return 'break'
    app.tree.bind('<ButtonPress-1>',press,add='+');app.tree.bind('<B1-Motion>',drag)
    root.protocol('WM_DELETE_WINDOW',app.close);root.bind('<Control-s>',lambda e:app.save_tiers())
    for var in [app.bet,app.direction]+app.tiers['current']+app.tiers['history']:var.trace_add('write',lambda *_:app.live_calculation())
    history_popup=tk.Toplevel(root);history_popup.withdraw()
    history_popup.title('历史统计（展开/收起）');history_popup.geometry('500x400')
    history_popup.transient(root);app.history_popup=history_popup
    hw=ttk.Frame(history_popup,padding=8);hw.pack(fill='both',expand=True)
    ttk.Label(hw,text='历史统计（使用原版数据）',font=app.ui_fonts['stats']).pack(anchor='w')
    for title,key in [('全局口数','count'),('庄/闲','bp'),('庄胜率','rate'),('庄闲差','diff'),
                      ('真实累计盈亏','profit'),('加权平均负','average'),('动态下注','interval')]:
        line=ttk.Frame(hw);line.pack(fill='x',pady=1)
        ttk.Label(line,text=title+'：',width=14).pack(side='left')
        ttk.Label(line,textvariable=app.sides['history'][key],font=app.ui_fonts['stats']).pack(side='left')
    row=ttk.Frame(hw);row.pack(fill='x',pady=4)
    ttk.Label(row,text='历史四档注码：').pack(side='left')
    for value in app.tiers['history']:
        entry=ttk.Entry(row,textvariable=value,width=5);entry.pack(side='left',padx=1)
        app.edit_widgets.append((entry,'normal'))
    for kind,title in [('win','假如赢'),('loss','假如输')]:
        row=ttk.Frame(hw);row.pack(fill='x')
        ttk.Label(row,text=title+'：').pack(side='left')
        ttk.Label(row,textvariable=app.history_totals[kind]).pack(side='left')
        ttk.Label(row,text='　平均：').pack(side='left')
        ttk.Label(row,textvariable=app.history_averages[kind]).pack(side='left')
    hist_btn=ttk.Button(header_tools,text='展开历史 ▾')
    hist_btn.pack(side='right',padx=2);app.history_toggle=hist_btn
    def hide_history():
        history_popup.withdraw()
        hist_btn.configure(text='展开历史 ▾')
    def toggle_history():
        if history_popup.state()!='withdrawn':
            hide_history();return
        root.update_idletasks()
        x=max(0,root.winfo_rootx()+root.winfo_width()-505)
        y=root.winfo_rooty()+min(root.winfo_height()-400,max(140,int(root.winfo_height()*.42)))
        history_popup.geometry(f'500x400+{x}+{y}')
        history_popup.deiconify();history_popup.lift()
        hist_btn.configure(text='收起历史 ▴')
    hist_btn.configure(command=toggle_history)
    history_popup.protocol('WM_DELETE_WINDOW',hide_history)
    ttk.Button(hw,text='收起历史 ×',command=hide_history).pack(anchor='e')
    tools_popup=tk.Toplevel(root);tools_popup.withdraw()
    tools_popup.title('更多功能（原版操作）');tools_popup.geometry('470x450')
    tools_popup.transient(root);app.tools_popup=tools_popup
    body=ttk.Frame(tools_popup,padding=8);body.pack(fill='both',expand=True)
    for i,(name,handler) in enumerate(operations):
        b=ttk.Button(body,text=name,command=handler)
        b.grid(row=i//2,column=i%2,padx=2,pady=3,sticky='ew')
        app.action_widgets.append(b)
    body.columnconfigure(0,weight=1);body.columnconfigure(1,weight=1)
    extra=ttk.LabelFrame(body,text='回合与预览',padding=3)
    extra.grid(row=8,column=0,columnspan=2,sticky='ew',pady=3)
    next_round=ttk.Checkbutton(extra,text='下一口重开回合',variable=app.manual)
    next_round.grid(row=0,column=0,columnspan=3,sticky='w');app.edit_widgets.append((next_round,'normal'))
    for i,(text,handler) in enumerate([('和局（不计口）',lambda:app.record('T')),('预览',app.preview),('保存注码',app.save_tiers)]):
        b=ttk.Button(extra,text=text,command=handler);b.grid(row=1,column=i,padx=1);app.action_widgets.append(b)
    ttk.Button(body,text='关闭',command=tools_popup.withdraw).grid(row=9,column=0,columnspan=2,sticky='e')
    def toggle_tools():
        if tools_popup.state()!='withdrawn':
            tools_popup.withdraw();return
        tools_popup.geometry(f'470x450+{max(0,root.winfo_rootx()-470)}+{max(0,root.winfo_rooty()+70)}')
        tools_popup.deiconify();tools_popup.lift()
    tools_popup.protocol('WM_DELETE_WINDOW',tools_popup.withdraw)
    more=ttk.Button(header_tools,text='更多功能 ▾',command=toggle_tools)
    more.pack(side='right',padx=2)
    wrap_buttons(control_widgets,max(200,assets.winfo_reqwidth()-12))

    tools.grid_remove()
    controls.grid_remove()
    app.tree.configure(displaycolumns=('count','result','bet','profit','round','end'))
    for name,width in [('count',83),('result',49),('bet',71),('profit',91),('round',63),('end',88)]:app.tree.column(name,width=width,minwidth=40,stretch=True)
    def fit_top():
        if not panes.winfo_exists() or panes.winfo_height()<200:return
        height=panes.winfo_height()
        target=round(height*.33)
        # Favor the agreed 33% / 67% split on the normal one-third-screen
        # window. Only very narrow windows (<=540px) may use up to 48% to
        # keep all seven account lines above the separator; all other
        # windows use 43% as a safe upper bound. The B/P table stays larger.
        needed=top.winfo_reqheight()+bar.winfo_reqheight()+4
        responsive_limit=.48 if panes.winfo_width()<=540 else .43
        ceiling=max(target,min(round(height*responsive_limit),height-210))
        panes.sashpos(0,min(max(target,needed),ceiling))
    last_size=[None]
    def resized(event):
        size=(event.width,event.height)
        if event.widget is panes and event.height>=200 and last_size[0]!=size:
            last_size[0]=size;root.after_idle(fit_top)
    panes.bind('<Configure>',resized,add='+');root.after(150,fit_top)
    from desktop_app import boot
    app.submit(lambda:boot(directory),app.started,'正在检查数据库与安全升级……')

