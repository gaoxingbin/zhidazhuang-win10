"""Three-column compact dashboard; original accounting and all actions preserved."""
from concurrent.futures import ThreadPoolExecutor
from version_policy import APP_NAME,APP_VERSION,EXCEL_STANDARD
from display_rounding import whole

def build(app,root,directory):
    import tkinter as tk
    from tkinter import ttk,messagebox,filedialog
    from tkinter import font as tkfont
    app.tk=tk;app.ttk=ttk;app.messagebox=messagebox;app.filedialog=filedialog;app.root=root
    app.executor=ThreadPoolExecutor(max_workers=1);app.controller=None;app.busy=False;app.suppress_live=False
    app.action_widgets=[];app.edit_widgets=[];app.history_pending=False
    from edition import NAME
    from idle_asset_snapshot import IdleAssetSnapshot
    app.idle_asset_snapshot=IdleAssetSnapshot(directory)
    from daily_close_ui_102 import DailyCloseUI
    app.daily_close_ui=DailyCloseUI(app,directory)
    root.title(NAME)
    sw=root.winfo_screenwidth();sh=root.winfo_screenheight()
    # Restore the approved -37 right-docked, one-third-screen startup geometry.
    width=max(340,round(sw/3));height=max(500,sh-55)
    root.geometry(f'{width}x{height}+{max(0,sw-width-8)}+6')
    root.minsize(min(340,width),min(500,height));root.resizable(True,True)
    # Compact typography at laptop resolution; retain legibility on large screens.
    laptop=sh<=800
    # Keep 1024x768 usable; give all account amounts a truly larger,
    # heavier font on normal/high-resolution Windows screens.
    sizes={'base':8 if laptop else 9,'stats':8 if laptop else 11,
           'fund':8 if laptop else 11,'fund_compact':8 if laptop else 10,
           'asset_caption':11,'asset_value':11,
           'asset_final':11,
           'rows':9,'head':9,
           'core_title':9 if laptop else 11,'core_label':8 if laptop else 10,
           'core_value':9 if laptop else 11,
           'preview_label':8 if laptop else 9,'preview_value':8 if laptop else 10,
           'record_button':9 if laptop else 10}
    bold={'base','preview_label','preview_value','stats','fund','fund_compact','asset_value','asset_final','head','core_title','core_label','core_value','record_button'}
    app.ui_fonts={key:tkfont.Font(root,family='Microsoft YaHei',size=size,weight='bold' if key in bold else 'normal') for key,size in sizes.items()}
    style=ttk.Style(root);style.theme_use('clam')
    style.configure('TFrame',background='#e5e5e5')
    style.layout('Fold.TButton',[('Button.padding',{'sticky':'nswe','children':[('Button.label',{'sticky':'nswe'})]})])
    style.configure('Fold.TButton',font=('Microsoft YaHei',8),padding=0,borderwidth=0,relief='flat')
    for kind in ('TLabel','TButton','TCheckbutton','TEntry','TCombobox'):style.configure(kind,font=app.ui_fonts['base'])
    style.configure('TLabelframe.Label',font=app.ui_fonts['core_title'])
    style.configure('Records.Treeview',font=app.ui_fonts['rows'],rowheight=23)
    style.configure('Treeview.Heading',font=app.ui_fonts['head'])
    style.configure('RecordTools.TButton',font=('Microsoft YaHei',8,'bold'),padding=(1,1))
    for name,key in [('CoreLabel.TLabel','core_label'),('CoreValue.TLabel','core_value'),('PreviewLabel.TLabel','preview_label'),('PreviewValue.TLabel','preview_value')]:
        style.configure(name,font=app.ui_fonts[key],foreground='#b71932' if name=='CoreValue.TLabel' else '#222222')
    style.configure('PreviewLabel.TLabel',foreground='#111111')
    app.ui_fonts['dashboard_title']=tkfont.Font(root,family='Microsoft YaHei',size=11,weight='bold')
    style.configure('DashboardTitle.TLabel',font=app.ui_fonts['dashboard_title'],foreground='#111111')
    dashboard_value=tkfont.Font(root,family='Microsoft YaHei',size=round((sizes['core_value']+2)*2/3),weight='bold')
    style.configure('DashboardValue.TLabel',font=dashboard_value,foreground='#b71932')
    style.configure('CoreLabel.TLabel',foreground='#111111')
    app.notice=tk.StringVar(value='正在检查和打开数据库……')
    # Status remains accessible in full on click, but no longer consumes a
    # separate 20px-wide row above the ledger.
    panes=ttk.Panedwindow(root,orient='vertical');panes.pack(fill='both',expand=True);app.panes=panes
    upper=ttk.Frame(panes);lower=ttk.Frame(panes);panes.add(upper,weight=25);panes.add(lower,weight=75)
    # Keep the ledger's height even when a short window or expanded rules
    # need more dashboard space. The upper scrollbar appears only on overflow.
    canvas=tk.Canvas(upper,background='#e5e5e5',highlightthickness=0,width=1,height=1)
    canvas.grid(row=0,column=0,sticky='nsew')
    top=ttk.Frame(canvas,padding=(1,0))
    app.dashboard=top
    app.top_scroll=canvas
    top_window=canvas.create_window(0,0,window=top,anchor='nw')
    scrollbar=ttk.Scrollbar(upper,orient='vertical',command=canvas.yview)
    canvas.configure(yscrollcommand=scrollbar.set)
    upper.columnconfigure(0,weight=1)
    upper.rowconfigure(0,weight=1)
    top.columnconfigure(0,weight=1)
    def fit_dashboard_view(event=None):
        height=top.winfo_reqheight()
        canvas.itemconfigure(top_window,width=max(1,canvas.winfo_width()))
        canvas.configure(scrollregion=(0,0,canvas.winfo_width(),height))
        if height>canvas.winfo_height():
            scrollbar.grid(row=0,column=1,sticky='ns')
        else:
            scrollbar.grid_remove()
            canvas.yview_moveto(0)
    canvas.bind('<Configure>',fit_dashboard_view,add='+')
    compact_asset_labels=[True]
    asset_aliases={'本回合账户资产':'本回合资产','初始账户资产':'初始资产',
                   '本回合最大动用资产':'最大动用资产','本回合虚拟追加':'虚拟追加',
                   '账户回合实盈亏':'账户实盈亏','做盘虚拟盈亏':'做盘盈亏',
                   '自动／手动追加':'自／手追加','手动虚拟增加':'手动增加'}
    # All information is always visible without moving any scrollbars.
    # Abbreviate only captions if necessary; never abbreviate numeric values.
    def size_content(event=None):
        compact_asset_labels[0]=top.winfo_width()<700
        if hasattr(app,'align_assets'):app.align_assets()
        fit_dashboard_view()
    top.bind('<Configure>',size_content)
    core=ttk.Frame(top);core.grid(row=0,column=0,sticky='ew');core.columnconfigure(0,weight=1)
    app.core_reference=core
    # The command groups float on the two *sides* of the ceremonial banner.
    # They leave the center plaque and both animal motifs unobstructed, and
    # reclaim a full redundant toolbar row without reducing any numeric font.
    header_tools=ttk.Frame(top,padding=(2,0))
    header_right=ttk.Frame(top,padding=(2,0))
    app.header_tools_left=header_tools;app.header_tools_right=header_right
    # Current-round assets are accessed from the existing header, not a tenth grey cell.
    app.current_assets_button=ttk.Button(header_tools,text='当前回合 ▸',style='Fold.TButton',
        command=lambda:toggle_current_assets())
    app.current_assets_button.pack(side='left',padx=2)
    # A compact status preview remains directly clickable for the full message.
    status_preview=ttk.Label(header_tools,textvariable=app.notice,anchor='w',
        foreground='#744219',width=22)
    status_preview.pack(side='left',padx=(2,0))
    status_preview.bind('<Button-1>',lambda e:messagebox.showinfo('程序状态',app.notice.get(),parent=root))
    app.status_preview=status_preview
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
    zoom_button=ttk.Button(header_right,text='放大 ↗',command=toggle_zoom)
    zoom_button.pack(side='right',padx=2);app.zoom_button=zoom_button

    app.bet=tk.StringVar(value='15');app.direction=tk.StringVar(value='庄');app.manual=tk.BooleanVar(value=False)
    bet_controls=ttk.Frame(core);bet_controls.grid(row=1,column=0,sticky='ew',pady=(0,1));app.bet_controls=bet_controls
    # Equal-width outer columns keep record buttons exactly below the plaque.
    app.bet_input_group=ttk.Frame(bet_controls)
    app.bet_input_group.grid(row=0,column=0,sticky='w')
    app.record_group=ttk.Frame(bet_controls)
    app.record_group.grid(row=0,column=1)
    for col in (0,1):
        app.record_group.columnconfigure(col,weight=1,uniform='record-buttons')
    for col in (0,2):bet_controls.columnconfigure(col,weight=1,uniform='input-sides')
    bet_controls.columnconfigure(1,weight=0)
    app.bet_caption=ttk.Label(app.bet_input_group,text='下一注：',style='CoreLabel.TLabel')
    app.bet_caption.grid(row=0,column=0,sticky='w')
    entry=ttk.Entry(app.bet_input_group,textvariable=app.bet,width=6,justify='center');entry.grid(row=0,column=1,padx=1);app.edit_widgets.append((entry,'normal'))
    entry=ttk.Combobox(app.bet_input_group,textvariable=app.direction,values=('庄','闲'),state='readonly',width=2);entry.grid(row=0,column=2,padx=1);app.edit_widgets.append((entry,'readonly'))
    app.record_buttons=[]
    from edition import DIRECTION
    p_view=DIRECTION=='P'
    for column,text,result,color in [(0,'记录赢 B' if p_view else '记录庄 B','B','#c92336'),(1,'记录输 P' if p_view else '记录闲 P','P','#1558bb')]:
        button=tk.Button(app.record_group,text=text,fg=color,font=app.ui_fonts['record_button'],padx=2,pady=0,command=lambda r=result:app.record(r))
        button.grid(row=0,column=column,padx=1,sticky='ew');app.record_buttons.append(button)
    app.expected_profit=tk.StringVar(value='')
    goal_panel=ttk.Frame(bet_controls);app.expected_profit_panel=goal_panel
    ttk.Label(goal_panel,text='预盈：',style='CoreLabel.TLabel').pack(side='left')
    goal_entry=ttk.Entry(goal_panel,textvariable=app.expected_profit,width=5,justify='center')
    goal_entry.pack(side='left');app.expected_profit_entry=goal_entry
    goal_panel.grid(row=0,column=2,sticky='e',padx=(1,8))
    from six_model_ui_63 import SixModelUI
    app.entry_switch_directory = directory  # B134: same per-edition local preferences folder
    app.six_model_ui=SixModelUI(app,core)
    style.configure('Summary518.TFrame',background='#e5e5e5')
    style.configure('Summary518.Card.TFrame',background='#e5e5e5')
    style.configure('Summary518.Title.TLabel',background='#e5e5e5',foreground='#202124',
                    font=app.ui_fonts['dashboard_title'],anchor='center')
    style.configure('Summary518.Value.TLabel',background='#e5e5e5',foreground='#202124',
                    font=dashboard_value,anchor='center')
    summary_panels=ttk.Frame(core,style='Summary518.TFrame',padding=(0,2))
    summary_panels.grid(row=2,column=0,sticky='ew')
    app.six_model_ui.frame.grid_remove()
    # B122: preserve two existing grey rows; keep both entry tools adjacent.
    # Strength / four-style / pattern / CHOP, then manual memo / K-line.
    analysis_bar = ttk.Frame(core, padding=(1, 0),style='Summary518.TFrame')
    analysis_bar.grid(row=3, column=0, sticky='ew', pady=0)
    app.analysis_bar = analysis_bar
    app.analysis_cells={}
    for col in range(4):
        analysis_bar.columnconfigure(col,weight=1,uniform='analysis')
    for row in range(3):
        for col in range(4):
            cell=ttk.Frame(analysis_bar,style='Summary518.Card.TFrame',
                           padding=(2,0),relief='solid',borderwidth=1)
            cell.grid(row=row,column=col,sticky='nsew',padx=1,pady=1)
            app.analysis_cells[row,col]=cell
    style.configure('AnalysisCompact.TButton',
                    font=('Microsoft YaHei', 8, 'bold'), padding=(1,0))
    style.configure('AnalysisWarning.TButton',
                    font=('Microsoft YaHei', 8, 'bold'),
                    foreground='#E8791A', padding=(1,0))
    from strength_panel import StrengthPanel
    chop_cell=app.analysis_cells[0,1]
    ttk.Label(chop_cell,text='CHOP',font=('Microsoft YaHei',7,'bold')).grid(row=0,column=0,sticky='w')
    left_cell=app.analysis_cells[0,0]
    app.strength_panel = StrengthPanel(left_cell, chop_parent=chop_cell, lsi_parent=left_cell)
    app.chop_cell=chop_cell
    app.strength_panel.grid(row=0,column=0,columnspan=3,sticky='ew')
    style.configure('Strength522.TButton',font=('Microsoft YaHei',7,'bold'),padding=0)
    app.strength_panel.open_button.configure(style='Strength522.TButton',width=0)
    app.strength_panel.options_button.configure(style='Strength522.TButton')
    app.strength_panel.signal_box.configure(width=0,font=('Microsoft YaHei',7,'bold'),padding=0)
    app.strength_panel.open_button.grid_configure(padx=0)
    app.strength_panel.signal_box.grid_configure(padx=0)
    app.strength_panel.options_button.grid_configure(padx=0)
    left_cell.columnconfigure(1,weight=1)
    chop_cell.columnconfigure(1,weight=1)
    for widget in (app.strength_panel.chop_mark,app.strength_panel.lsi_mark):
        widget.configure(width=4,padding=(0,0),font=('Microsoft YaHei',8,'bold'))
        widget.grid_configure(padx=(1,0))
    app.strength_panel.chop_mark.configure(width=0)
    app.strength_panel.chop_mark.grid_configure(columnspan=2)
    app.strength_panel.chop_graph.grid_configure(row=1,column=0,columnspan=2,sticky='ew',padx=1)
    app.strength_panel.lsi_graph.grid_configure(padx=1)
    indicator_button=app.strength_panel.indicator_descriptions.button
    indicator_button.configure(width=1,style='Strength522.TButton')
    indicator_button.grid_configure(row=1,column=2,rowspan=1,sticky='e')
    bead_cell=app.analysis_cells[2,0]
    bead_cell.rowconfigure(0, weight=1)
    app.three_bead_button = ttk.Button(bead_cell, text='买点 ▾',
        command=app.six_model_ui.settings, style='AnalysisCompact.TButton')
    app.three_bead_button.grid(row=0, column=0, sticky='w', padx=(2,0))
    # One editable amount field: this is the EXACT real bet variable used
    # by previews/settlements, not a second display-only proposal amount.
    app.three_bead_amount = tk.Entry(
        app.analysis_cells[2,1], textvariable=app.bet, relief='solid', bd=1,
        bg='#ffffff', fg='#bd1935', justify='center',
        font=('Microsoft YaHei', 10, 'bold'), width=7)
    app.three_bead_amount.pack(fill='x',expand=True)
    app.edit_widgets.append((app.three_bead_amount, 'normal'))
    app.six_model_ui.compact_amount_label = app.three_bead_amount
    # B177: remove narrow wrapping captions and the vertical popup from
    # the dashboard. The original caption variables remain the live sources.
    app.bet.trace_add('write', app.six_model_ui.refresh_dual_caption)
    from entry_strip_177 import EntryStrip
    app.entry_strip = EntryStrip(app.analysis_cells[2,2],
        app.six_model_ui.compact_bank_caption,
        app.six_model_ui.compact_player_caption)
    strip=app.entry_strip
    strip.frame.pack(fill='both',expand=True)
    strip.title.configure(font=('Microsoft YaHei',7,'bold'),padding=0)
    strip.title.grid_configure(row=0,column=0,columnspan=2,padx=0)
    strip.text.grid_configure(row=1,column=0,columnspan=5,sticky='ew')
    strip.text.configure(font=('Microsoft YaHei',7,'bold'),pady=0)
    strip.left.configure(width=1)
    strip.right.configure(width=1)
    strip.left.grid_configure(column=2,padx=0)
    strip.right.grid_configure(column=3)
    from entry_details_174 import EntryDetails
    if app.six_model_ui.rules_206:
        strip = app.entry_strip
        app.banker_details_206 = EntryDetails(root, strip.frame, strip.frame)
        app.banker_details_206.button.configure(width=1,style='AnalysisCompact.TButton')
        app.banker_details_206.button.grid(row=0,column=4,sticky='ns')
    # 216: buy-point sound switch on the 买点明细 row. Controls ONLY the
    # buy-point chime; indicator alerts (强弱/LSI/CHOP/翻牌率/布林) keep their
    # own sound. Remembered across restarts; off until switched on.
    from entry_sound_210 import attach_switch
    app.entry_sound_toggle = attach_switch(app.analysis_cells[2,3],
        app.strength_panel.entry_sound_enabled,
        app.six_model_ui.upgrade_preferences)
    style.configure('AnalysisSound.TCheckbutton',font=('Microsoft YaHei',7,'bold'),padding=0)
    app.entry_sound_toggle.configure(style='AnalysisSound.TCheckbutton')
    app.entry_sound_toggle.pack(expand=True)
    from pattern_entry_ui_121 import PatternEntryUI
    app.pattern_entry_ui = PatternEntryUI(
        analysis_bar, directory, root,
        on_error=lambda message:app.notice.set(message))
    # Eighth full-board three-bead stake is independently configurable.
    from all_board_three_133 import load as load_full_board_stake
    app.full_board_amount = load_full_board_stake(directory)
    # Keep the three existing signal recognizers, storage, and setting
    # provider; hide only their duplicate main-screen button+amount box.

    # Keep the underlying manual/region view objects for refresh and legacy
    # operations, but do NOT show their buttons or a second dashboard row.
    from region_stats_panel import RegionStatsPanel
    app.region_stats_panel = RegionStatsPanel(analysis_bar, directory)
    app.action_widgets.append(app.three_bead_button)
    # One shared row above the buy-point details and the B/P ledger.
    from grey_manual_notes_112 import GreyManualNotes
    from upgrade_ui_181 import add_quick_results, CurrentCodeHole
    app.dashboard_action_row=app.analysis_cells[1,0]
    flip_cell=app.analysis_cells[0,2]
    flip_font=tkfont.Font(root,family='Microsoft YaHei',size=7,weight='bold')
    flip_cell.configure(height=2*flip_font.metrics('linespace')+2)
    app.strength_panel.flip_mark=ttk.Label(
        flip_cell,text='翻牌率：等待',anchor='center',justify='center',
        font=flip_font,padding=0)
    app.strength_panel.flip_mark.place(relwidth=1,relheight=1)
    flip_cell.bind('<Configure>',lambda event:app.strength_panel.flip_mark.configure(wraplength=max(event.width-8,20)))
    app.grey_manual_notes=GreyManualNotes(
        app.dashboard_action_row,directory,
        on_error=lambda message:app.notice.set(message),clear_parent=app.analysis_cells[1,1])
    app.grey_manual_notes.entry.configure(width=4,font=('Microsoft YaHei',8,'bold'))
    app.grey_manual_notes.pack(fill='x',expand=True)
    add_quick_results(app,app.analysis_cells[1,2],loss_parent=app.analysis_cells[1,3])
    app.kline_button=ttk.Button(app.analysis_cells[0,3],text='百家乐K线图',
        command=app.open_kline,style='AnalysisCompact.TButton')
    app.kline_button.pack(fill='x',expand=True)
    app.action_widgets.append(app.kline_button)
    app.save_grey_manual_notes = app.grey_manual_notes.save_now
    app.summary_panels=summary_panels
    app.summary_cells={}
    summary_columns=[]
    for col in range(3):
        summary_panels.columnconfigure(col,weight=1,uniform='summary')
        group=ttk.Frame(summary_panels,style='Summary518.TFrame')
        group.grid(row=0,column=col,sticky='nsew')
        group.columnconfigure(0,weight=1)
        summary_columns.append(group)
        for row in range(3):
            cell=ttk.Frame(group,padding=(4,0),style='Summary518.Card.TFrame',relief='solid',borderwidth=1)
            cell.grid(row=row,column=0,sticky='nsew',padx=2,pady=1)
            cell.columnconfigure(1,weight=1)
            app.summary_cells[row,col]=cell
    current,preview_panel,assets=summary_columns
    divider=tk.Frame(current,bg='#777777',width=3)
    divider.place(relx=1,rely=0,relheight=1,anchor='ne')

    app.current_panel=current;app.assets_panel=assets;app.preview_panel=preview_panel
    app.sides={side:{key:tk.StringVar(value='—') for key in ('count','bp','rate','diff','profit','average','interval')} for side in ('current','history')}
    app.tiers={side:[tk.StringVar(value=value) for value in ('30','100','200','300')] for side in ('current','history')}
    app.tier_text={side:tk.StringVar(value='—') for side in ('current','history')}
    app.downwind_peak_text=tk.StringVar(value='本回合最大下风：—')
    app.upwind_peak_text=tk.StringVar(value='本回合最大上风：—')
    app.downwind_hands_text=tk.StringVar(value='本回合已打口数：—')
    downwind_window=tk.Toplevel(root)
    downwind_window.withdraw();downwind_window.title('庄闲差｜本回合统计')
    downwind_window.transient(root)
    downwind_frame=ttk.Frame(downwind_window,padding=12);downwind_frame.pack(fill='both',expand=True)
    ttk.Label(downwind_frame,textvariable=app.downwind_peak_text,font=app.ui_fonts['stats']).pack(anchor='w',pady=4)
    ttk.Label(downwind_frame,textvariable=app.upwind_peak_text,font=app.ui_fonts['stats']).pack(anchor='w',pady=4)
    ttk.Label(downwind_frame,textvariable=app.downwind_hands_text,font=app.ui_fonts['stats']).pack(anchor='w',pady=4)
    ttk.Button(downwind_frame,text='资金回合历史 ▸',style='Fold.TButton',command=lambda:app.modification_ui.open_details()).pack(anchor='w',pady=4)
    def toggle_downwind_details():
        if downwind_window.state()=='withdrawn':
            downwind_window.deiconify();downwind_window.lift()
        else:downwind_window.withdraw()
    downwind_window.protocol('WM_DELETE_WINDOW',downwind_window.withdraw)
    app.downwind_window=downwind_window
    app.preview_totals={kind:tk.StringVar(value='—') for kind in ('win','loss')}
    app.preview_averages={kind:tk.StringVar(value='—') for kind in ('win','loss')}
    app.history_totals={kind:tk.StringVar(value='—') for kind in ('win','loss')}
    app.history_averages={kind:tk.StringVar(value='—') for kind in ('win','loss')}
    app.win_preview=tk.StringVar(value='假如赢：—');app.loss_preview=tk.StringVar(value='假如输：—')
    app.win_history_preview=tk.StringVar(value='历史盈亏 —');app.loss_history_preview=tk.StringVar(value='历史盈亏 —')
    app.virtual_added_text=tk.StringVar(value='—')
    def heading(cell,text=None,variable=None,*,card=True):
        line=ttk.Frame(cell,style='Summary518.Card.TFrame' if card else 'TFrame')
        if card:
            line.grid(row=0,column=0,sticky='w')
        else:
            line.pack(side='left')
        label_style='Summary518.Title.TLabel' if card else 'DashboardTitle.TLabel'
        ttk.Label(line,text=text or '',textvariable=variable or '',style=label_style).pack(side='left')
        return line
    def add_summary_value(cell,variable,*,card=True,formatter=None):
        if formatter is not None:
            source=variable
            variable=tk.StringVar(cell)
            def refresh(*_):
                variable.set(formatter(source.get()))
            source.trace_add('write',refresh)
            refresh()
        label_style='Summary518.Value.TLabel' if card else 'DashboardValue.TLabel'
        label=ttk.Label(cell,textvariable=variable,style=label_style)
        if card:
            label.grid(row=0,column=1,sticky='e',padx=(3,0))
        else:
            label.pack(side='left',padx=2)
        return label
    asset_window=tk.Toplevel(root)
    asset_window.withdraw();asset_window.title('本回合资产｜小回合')
    asset_window.transient(root)
    asset_window.columnconfigure(0, weight=1)
    asset_window.rowconfigure(0, weight=1)
    asset_canvas = tk.Canvas(asset_window, highlightthickness=0,
                             bg=style.lookup('TFrame', 'background') or '#d9d9d9')
    asset_scroll = ttk.Scrollbar(asset_window, orient='vertical', command=asset_canvas.yview)
    asset_horizontal_scroll = ttk.Scrollbar(asset_window, orient='horizontal', command=asset_canvas.xview)
    asset_canvas.configure(yscrollcommand=asset_scroll.set, xscrollcommand=asset_horizontal_scroll.set)
    asset_canvas.grid(row=0, column=0, sticky='nsew')
    shared_assets = ttk.Frame(asset_canvas, padding=10)
    asset_content = asset_canvas.create_window(0, 0, window=shared_assets, anchor='nw')
    shared_assets.columnconfigure(2, weight=1)

    def sync_asset_view(event=None):
        content_width = shared_assets.winfo_reqwidth()
        content_height = shared_assets.winfo_reqheight()
        viewport_width = asset_window.winfo_width()
        viewport_height = asset_window.winfo_height()
        scroll_width = asset_scroll.winfo_reqwidth()
        scroll_height = asset_horizontal_scroll.winfo_reqheight()
        scroll_x = content_width > viewport_width
        scroll_y = content_height > viewport_height - (scroll_height if scroll_x else 0)
        scroll_x = content_width > viewport_width - (scroll_width if scroll_y else 0)
        scroll_y = content_height > viewport_height - (scroll_height if scroll_x else 0)
        width = max(content_width, viewport_width - (scroll_width if scroll_y else 0))
        asset_canvas.itemconfigure(asset_content, width=width)
        asset_canvas.configure(scrollregion=(0, 0, width, content_height))
        if scroll_y:
            asset_scroll.grid(row=0, column=1, sticky='ns')
        else:
            asset_scroll.grid_remove()
            asset_canvas.yview_moveto(0)
        if scroll_x:
            asset_horizontal_scroll.grid(row=1, column=0, sticky='ew')
        else:
            asset_horizontal_scroll.grid_remove()
            asset_canvas.xview_moveto(0)

    shared_assets.bind('<Configure>', sync_asset_view)
    asset_canvas.bind('<Configure>', sync_asset_view)
    asset_wrapper = ttk.Frame(shared_assets)
    asset_wrapper.grid(row=1, column=0, sticky='new')
    asset_wrapper.grid_remove()
    app.asset_separator = ttk.Separator(shared_assets, orient='vertical')
    app.asset_separator.grid(row=1, column=1, sticky='ns', padx=10)
    app.asset_separator.grid_remove()
    app.small_asset_panel = ttk.Frame(shared_assets)
    app.small_asset_panel.grid(row=1, column=2, sticky='new')
    app.current_asset_panel=asset_wrapper
    legacy=ttk.Frame(asset_wrapper)
    legacy.grid(row=5,column=0,columnspan=4,sticky='ew',pady=(4,0))
    legacy.columnconfigure(0,weight=1)
    legacy.columnconfigure(1,weight=1)
    legacy_cells=[]
    for col in range(4):
        cell=ttk.Frame(legacy)
        cell.grid(row=col//2,column=col%2,sticky='ew',padx=2)
        legacy_cells.append(cell)
    compact=legacy_cells[0]
    app.core_current=ttk.Frame(compact)
    heading(app.summary_cells[0,0],'平均负')
    app.real_average_loss_text=tk.StringVar(value='—')
    app.real_average_loss_detail=tk.StringVar(value='本回合平均负：—')
    ttk.Label(legacy,textvariable=app.real_average_loss_detail).grid(
        row=2,column=0,columnspan=2,sticky='w',padx=2,pady=(3,0))
    add_summary_value(app.summary_cells[0,0],app.real_average_loss_text,formatter=whole)
    heading(app.summary_cells[1,0],'盈亏口数')
    app.real_round_net_hands_text=tk.StringVar(value='—')
    add_summary_value(app.summary_cells[1,0],app.real_round_net_hands_text)
    app.dynamic_mode_label=tk.StringVar(value='注码动态')
    dynamic_head=heading(compact,variable=app.dynamic_mode_label,card=False)
    dynamic_menu=tk.Menu(root,tearoff=False);app.dashboard_dynamic_menu=dynamic_menu
    def choose_dynamic(mode):
        panel=app.modification_ui.dynamic_panel
        panel.mode.set(mode);panel.select()
        (panel.toggle_count if mode=='count' else panel.toggle_amount)()
    dynamic_menu.add_command(label='注码动态 · 六档',command=lambda:choose_dynamic('count'))
    dynamic_menu.add_command(label='资金动态 · 十三档',command=lambda:choose_dynamic('amount'))
    dynamic_button=ttk.Menubutton(dynamic_head,text='▸',width=1,style='Fold.TButton',menu=dynamic_menu);dynamic_button.pack(side='left')
    add_summary_value(compact,app.sides['current']['interval'],card=False)
    virtual_cell=app.summary_cells[2,0]
    virtual_head=heading(virtual_cell,'虚拟追加')
    app.dashboard_virtual_actions={}
    add=ttk.Button(virtual_head,text='＋',width=2,style='Fold.TButton',command=app.quick_add_virtual);add.pack(side='left')
    app.dashboard_virtual_actions['＋追加']=add;app.action_widgets.append(add)
    virtual_menu=tk.Menu(root,tearoff=False);app.dashboard_virtual_menu=virtual_menu
    # Enter any amount; 0 clears it. One entry each, no duplicate zero items.
    for caption, action in [
        ('修改手动追加', app.edit_virtual_total),
        ('修改自动追加', app.edit_auto_virtual_total),
    ]:
        virtual_menu.add_command(label=caption, command=action)
    ttk.Menubutton(virtual_head,text='▸',width=1,style='Fold.TButton',menu=virtual_menu).pack(side='left')
    virtual_amount = add_summary_value(virtual_cell,app.virtual_added_text)
    virtual_amount.configure(cursor='hand2')
    virtual_amount.bind('<Button-1>', app.choose_virtual_total)
    heading(legacy_cells[1],'做盘盈亏',card=False)
    app.profit_indicator=add_summary_value(legacy_cells[1],app.sides['current']['profit'],card=False)
    app.preview_combined={}
    for index,kind,title in [(2,'win','假如赢'),(3,'loss','假如输')]:
        cell=legacy_cells[index]
        heading(cell,title,card=False)
        combined=tk.StringVar()
        app.preview_combined[kind]=combined
        def combine(*_,key=kind):
            app.preview_combined[key].set(app.preview_totals[key].get()+'  均'+app.preview_averages[key].get())
        app.preview_totals[kind].trace_add('write',combine)
        app.preview_averages[kind].trace_add('write',combine)
        add_summary_value(cell,combined,card=False)
    for (row,col),title in {
        (0,1):'累计盈利', (0,2):'有效口数',
        (1,2):'实际盈亏', (2,1):'平均盈亏', (2,2):'码洞 / 平均码洞',
    }.items():
        heading(app.summary_cells[row,col],title)
    difference_head=heading(app.summary_cells[1,1],'庄闲差 / 胜率' if not p_view else '赢输差 / 胜率')
    ttk.Button(difference_head,text='▸',width=1,style='Fold.TButton',command=toggle_downwind_details).pack(side='left')
    app.difference_rate=tk.StringVar(value='—')
    def combine_difference(*_):app.difference_rate.set(app.sides['current']['diff'].get()+' / '+app.sides['current']['rate'].get())
    for key in ('diff','rate'):app.sides['current'][key].trace_add('write',combine_difference)
    ttk.Label(downwind_frame,textvariable=app.difference_rate,font=app.ui_fonts['stats']).pack(anchor='w')
    # Reserve information is no longer a main-dashboard cell.
    app.reserve_text=tk.StringVar(value='—注')
    app.fund_text=tk.StringVar(value='账户检查中……')
    app.idle_asset_text=tk.StringVar(value='—')
    app.idle_asset_status=tk.StringVar(value='')
    # Keep the original eight asset lines and their height.
    # Display automatic/manual values together in one line. The freed
    # manual line hosts a one-click manual virtual addition popup.
    # Accounting formulas and the 34-action More Functions menu are unchanged.
    app.auto_goal_total=tk.StringVar(value='自动累计追加：—')
    app.auto_goal_manual=tk.StringVar(value='手动追加：—')
    # Asset details are in the Current Round popup; no collapsed asset title
    # occupies the three-row right-hand statistics column.
    asset_title=ttk.Frame(asset_wrapper)
    asset_title.grid(row=0,column=0,columnspan=4,sticky='w',pady=(0,4))
    ttk.Label(asset_title,text='本回合资产',font=('Microsoft YaHei',14,'bold')).pack(side='left')
    app.daily_close_button=ttk.Button(asset_title,text='收盘日志 ▸',command=app.daily_close_ui.open,style='RecordTools.TButton')
    app.daily_close_button.pack(side='left',padx=(14,0))
    app.action_widgets.append(app.daily_close_button)
    manual_close=ttk.Button(asset_title,text='手动收盘',style='RecordTools.TButton',
                            command=app.daily_close_ui.record_now)
    manual_close.pack(side='left',padx=(5,0))
    app.action_widgets.append(manual_close)
    # B119: daily-close capital charts are read-only and have independent manual grouping.
    from daily_capital_curves_119 import DailyCapitalCurves
    app.daily_capital_curves=DailyCapitalCurves(app, app.daily_close_ui.store, directory)
    app.capital_curves_button=ttk.Menubutton(asset_title,text='资金曲线图 ▸',style='RecordTools.TButton')
    curve_menu=tk.Menu(app.capital_curves_button,tearoff=False)
    curve_menu.add_command(label='当前回合资金曲线图',command=lambda:app.daily_capital_curves.open(False))
    curve_menu.add_command(label='历史资金曲线图',command=lambda:app.daily_capital_curves.open(True))
    app.capital_curves_button.configure(menu=curve_menu)
    app.capital_curves_button.pack(side='left',padx=(8,0))
    app.action_widgets.append(app.capital_curves_button)
    ttk.Button(asset_title,text='平均负历史 ▸',style='RecordTools.TButton',
               command=lambda:app.modification_ui.toggle_average_history()).pack(side='left',padx=5)
    asset_grid=ttk.Frame(asset_wrapper)
    asset_grid.grid(row=1,column=0,columnspan=4,sticky='ew')
    def fit_asset_window():
        asset_window.update_idletasks()
        width = min(sw - 30, max(440, shared_assets.winfo_reqwidth() + 22))
        height = min(sh - 90, shared_assets.winfo_reqheight() + 4)
        x = max(0, min(root.winfo_rootx(), sw - width - 16))
        y = max(0, min(root.winfo_rooty(), sh - height - 70))
        asset_window.geometry(f'{width}x{height}+{x}+{y}')
        asset_canvas.xview_moveto(0)
        asset_canvas.yview_moveto(0)

    def show_current_asset_section(expanded):
        shared_assets.columnconfigure(0, weight=2 if expanded else 0)
        if expanded:
            asset_wrapper.grid()
            app.asset_separator.grid()
        else:
            asset_wrapper.grid_remove()
            app.asset_separator.grid_remove()
        app.current_asset_toggle.configure(text='本回合资产 ▾' if expanded else '本回合资产 ▸')

    def toggle_current_asset_section():
        show_current_asset_section(not asset_wrapper.winfo_manager())
        fit_asset_window()

    app.current_asset_toggle = ttk.Button(shared_assets, text='本回合资产 ▸',
                                          command=toggle_current_asset_section)
    app.current_asset_toggle.grid(row=0, column=0, columnspan=3, sticky='w', pady=(0, 6))

    def hide_current_assets():
        asset_window.withdraw()
        show_current_asset_section(False)
        app.current_assets_button.configure(text='当前回合 ▸')
        if hasattr(app,'small_round_ui'):app.small_round_ui.button.configure(text='小回合 ▸')

    def toggle_current_assets():
        if asset_window.state()=='withdrawn':
            fit_asset_window()
            asset_window.deiconify();asset_window.lift()
            app.current_assets_button.configure(text='当前回合 ▾')
            if hasattr(app,'small_round_ui'):app.small_round_ui.button.configure(text='小回合 ▾')
        else:hide_current_assets()
    asset_window.protocol('WM_DELETE_WINDOW',hide_current_assets)
    app.current_assets_window=asset_window
    app.toggle_current_assets=toggle_current_assets
    app.hide_current_assets=hide_current_assets
    app.max_available_text=tk.StringVar(value='—')
    app.asset_rows=[]
    for i in range(8):
        caption=tk.StringVar(value='');value=tk.StringVar(value='—')
        line=ttk.Frame(asset_grid);line.pack(anchor='w',fill='x')
        # Reduce ONLY the eight asset-line heights; do not change the B/P pane,
        # its buttons, the ledger or any recorded/accounting value.
        # Plain labels eliminate themed 2px top/bottom padding on every
        # asset line. Preserve original readable font size and all figures.
        # Eight rows save ~32px without changing the B/P sash or buttons.
        asset_bg=style.lookup('TFrame','background') or '#d9d9d9'
        label=tk.Label(line,textvariable=caption,font=app.ui_fonts['asset_caption'],
                       anchor='w',bg=asset_bg,padx=0,pady=0,bd=0,highlightthickness=0)
        number=tk.Label(line,textvariable=value,font=app.ui_fonts['asset_final' if i==7 else 'asset_value'],
                        anchor='w',bg=asset_bg,padx=0,pady=0,bd=0,highlightthickness=0)
        if i in (4,5):
            label.configure(foreground='#164cc3')
            number.configure(foreground='#164cc3')
        label.pack(side='left')
        number.pack(side='left')
        if i==0:
            app.asset_source_button=ttk.Button(line,text='计算来源',
                command=app.show_asset_source,style='RecordTools.TButton')
            app.asset_source_button.pack(side='left',padx=(3,0))
            app.action_widgets.append(app.asset_source_button)
            # 87: a small bordered copy beside the original current account
            # assets. This value is not a balance entry or a control input.
            saved_box=ttk.Frame(line,borderwidth=1,relief='solid',padding=(3,1))
            saved_box.pack(side='left',padx=(6,0))
            ttk.Label(saved_box,text='2小时留存',font=app.ui_fonts['asset_caption']).pack(side='left')
            ttk.Label(saved_box,textvariable=app.idle_asset_text,font=app.ui_fonts['asset_value'],
                      foreground='#235a38').pack(side='left',padx=(3,0))
            ttk.Label(saved_box,textvariable=app.idle_asset_status,
                      foreground='#a23e1d').pack(side='left',padx=(2,0))
            app.idle_asset_box=saved_box
        elif i==2:
            # Retain the manual close button beside this funding-cycle maximum.
            app.finish_money_button=ttk.Button(line,text='结束回合',
                command=app.manual_finish_money_round,style='RecordTools.TButton')
            app.finish_money_button.pack(side='left',padx=(3,0))
            app.action_widgets.append(app.finish_money_button)
            # B112: one-click saved maximum statistics beside existing close.
            app.asset_usage_stats_button=ttk.Button(line,text='动用统计 ▸',
                command=app.show_asset_usage_statistics,style='RecordTools.TButton')
            app.asset_usage_stats_button.pack(side='left',padx=(4,0))
            app.action_widgets.append(app.asset_usage_stats_button)
        elif i==5:
            # Reuse the original hand-addition row: no extra dashboard height.
            app.quick_virtual_button=ttk.Button(line,text='＋追加',
                command=app.quick_add_virtual,style='RecordTools.TButton')
            app.quick_virtual_button.pack(side='left',padx=(3,0))
            app.action_widgets.append(app.quick_virtual_button)
        app.asset_rows.append((caption,value,label,number))
    reserve_row=ttk.Frame(asset_wrapper)
    reserve_row.grid(row=2,column=0,columnspan=4,sticky='w',pady=(8,2))
    ttk.Label(reserve_row,text='可动用注码余额：').pack(side='left')
    ttk.Label(reserve_row,textvariable=app.reserve_text,style='CoreValue.TLabel').pack(side='left')
    ttk.Button(reserve_row,text='设置 ▸',style='Fold.TButton',
        command=lambda:app.modification_ui.toggle_reserve()).pack(side='left',padx=(5,0))
    max_row=ttk.Frame(asset_wrapper)
    max_row.grid(row=3,column=0,columnspan=4,sticky='w')
    ttk.Label(max_row,text='本回合最大可动用注码数：').pack(side='left')
    ttk.Label(max_row,textvariable=app.max_available_text,style='CoreValue.TLabel').pack(side='left')
    app.current_code_hole=CurrentCodeHole(app,asset_wrapper,directory)
    app.current_code_hole.frame.grid(row=4,column=0,columnspan=4,sticky='w')
    # 211: same readable size for every text line in this window's left
    # half (labels only; buttons, colours and values are unchanged).
    def readable(widget):
        for child in widget.winfo_children():
            if isinstance(child,(tk.Label,ttk.Label)) and not isinstance(child,ttk.Button):
                try:child.configure(font=app.ui_fonts['asset_value'])
                except tk.TclError:pass
            readable(child)
    for part in (reserve_row,max_row,app.current_code_hole.frame):readable(part)
    from asset_stats_ui_148 import AssetStatsPanel
    from borrowed_note import attach
    attach(app,legacy_cells[1],directory,placement='pack')
    app.borrowed_note_entry.configure(width=4)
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
    # Move less-frequent actions to More Functions, keeping every fund
    # value visible and leaving no extra buttons inside the grey dashboard.
    app.effective_count_text=tk.StringVar(value='有效口数：—')
    controls=ttk.Frame(top)
    checkbox=ttk.Checkbutton(controls,text='下一口重开回合',variable=app.manual);app.edit_widgets.append((checkbox,'normal'))
    control_widgets=[checkbox]
    for label,fn in [('和局（不计口）',lambda:app.record('T')),('预览',app.preview),('保存注码',app.save_tiers)]:
        b=ttk.Button(controls,text=label,command=fn);control_widgets.append(b);app.action_widgets.append(b)
    tools=ttk.Frame(top)
    operations=[('逐笔手动追加虚拟利润',app.append_virtual),('重新做盘（仅虚拟）',app.reset_virtual),('虚拟追加历史',app.virtual_history),('资金存取',app.cash),('初始资金',app.initial),('完整导出/备份',app.backup),('自动导入旧版',app.import_complete),('选择文件导入',lambda:app.import_complete(True)),('恢复备份',app.restore_backup),('按口号更正',app.correct_history),('重试备份',app.retry),('自动自检',app.check),('历史回合',app.rounds),('走势图',app.graph),('导出历史',app.export),('流水统计',app.turnover)]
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
    # Keep batch and edit/delete buttons at the TOP of the lower B/P area.
    # Their 48px toolbar no longer steals space from the fixed upper 40%.
    bar=ttk.Frame(lower,padding=(2,0));bar.pack(side='top',fill='x');app.record_tools_bar=bar
    # The table below remains independently scrollable; no upper scrollbars.
    batch_label=ttk.Label(bar,text='批次',font=('Microsoft YaHei',8))
    entry=ttk.Entry(bar,textvariable=app.batch,width=6,font=('Microsoft YaHei',8));app.edit_widgets.append((entry,'normal'))
    record_tools=[batch_label,entry]
    for label,fn in [('查询',app.query_batch),('修改',app.edit_selected),('删除',app.delete_selected),('全选',app.select_all),('撤销N口',app.undo_recent),('总览',app.overview)]:
        b=ttk.Button(bar,text=label,command=fn,style='RecordTools.TButton');record_tools.append(b);app.action_widgets.append(b)
    bar.bind('<Configure>',lambda e:wrap_buttons(record_tools,e.width))
    app.records_divider=tk.Frame(lower,height=3,background='#a82032')
    app.records_divider.pack(fill='x')
    table=ttk.Frame(lower);table.pack(fill='both',expand=True,padx=1,pady=1)
    columns=('count','result','bet','profit','organizer','round','round_diff','round_profit','history_profit','funds','end')
    labels=('全局口数','记号' if p_view else '庄闲','注额','本口盈亏','盈亏整理','回合号','回合差','回合真实盈亏','累计真实盈亏','真实总资金','结算类型')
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
        preferred={'count':67,'result':49,'bet':75,'profit':95,'organizer':132}
        app.tree.heading(key,text=label);app.tree.column(key,width=preferred.get(key,110),minwidth=115 if key=='organizer' else 45,anchor='center' if key in ('result','end') else 'e',stretch=True)
    for result,color in [('B','#c92336'),('P','#1558bb')]:app.tree.tag_configure(result,foreground=color,font=('Microsoft YaHei',14,'bold'))
    from pnl_organizer import PnlOrganizer
    app.pnl_organizer=PnlOrganizer(app,directory)
    app.tree.heading('organizer', text='盈亏整理', anchor='e')
    app.tree.grid(row=0,column=0,sticky='nsew');table.columnconfigure(0,weight=1);table.rowconfigure(0,weight=1)
    # The scrollbar is always visible. Non-ledger blank padding makes it
    # usable even for the first recorded B/P hand. No automatic scrolling.
    sy=ttk.Scrollbar(table,orient='vertical',command=app.tree.yview);sy.grid(row=0,column=1,sticky='ns');app.record_vertical_scrollbar=sy
    sx=ttk.Scrollbar(table,orient='horizontal',command=app.tree.xview);sx.grid(row=1,column=0,sticky='ew');app.tree.configure(yscrollcommand=lambda first,last:(sy.set(first,last),app.pnl_organizer.schedule_draw()),xscrollcommand=lambda first,last:(sx.set(first,last),app.pnl_organizer.schedule_draw()))
    app.tree.bind('<Double-1>',lambda e:app.edit_selected());app.tree.bind('<Delete>',lambda e:app.delete_selected());app.tree.bind('<Control-a>',lambda e:app.select_all())
    # Auto-extend the selected B/P interval even when the cursor is held at
    # the bottom/top edge and there are many off-screen rows. This never
    # changes a ledger record; deletion still requires review + full backup.
    # get_children() excludes the visual-only blank padding at the end.
    drag_state={'anchor':None,'rows':(),'index':{},'base':set(),'y':0,
                'dragging':False,'timer':None,'selected':()}
    app.record_drag_state=drag_state
    def drag_end(e=None):
        if drag_state['timer'] is not None:
            try:app.tree.after_cancel(drag_state['timer'])
            except ValueError:pass
        drag_state['timer']=None
        drag_state['dragging']=False
        drag_state['anchor']=None
        drag_state['rows']=()
        drag_state['index']={}
        drag_state['base']=set()
    def press(e):
        # Do not interfere with a click on the table headings or blank padding.
        drag_end()
        if app.tree.identify_region(e.x,e.y) not in ('cell','tree'):return
        item=app.tree.identify_row(e.y)
        rows=app.tree.get_children()
        if item not in rows:return
        drag_state['anchor']=item
        drag_state['rows']=rows
        drag_state['index']={item:i for i,item in enumerate(rows)}
        selected_before=set(app.tree.selection())
        # Clicking within an existing blue selection should extend it,
        # not throw away the previously highlighted P/B rows.
        drag_state['base']=selected_before if (e.state&4 or item in selected_before) else set()
        drag_state['y']=e.y
    def endpoint(y):
        rows=drag_state['rows']
        if not rows:return None
        height=app.tree.winfo_height()
        # First 25px contain the column headings, never a B/P record.
        point=max(28,min(int(y),max(28,height-5)))
        hit=app.tree.identify_row(point)
        if hit in drag_state['index']:return hit
        # The end of the table may contain synthetic blank scroll padding.
        if hit and str(hit).startswith(app.tree.padding_prefix):return rows[-1]
        if y>=height-40:return rows[-1]
        if y<=27:return rows[0]
        return None
    def select_dragged():
        anchor=drag_state['anchor']
        index=drag_state['index']
        if anchor not in index:return
        last=endpoint(drag_state['y'])
        if last not in index:return
        low,high=sorted((index[anchor],index[last]))
        chosen=tuple(drag_state['rows'][low:high+1])
        # Keep the entire range, including off-screen rows, highlighted.
        selection=set(chosen)|drag_state['base']
        app.tree.selection_set(tuple(selection))
        drag_state['selected']=tuple(selection)
    def scroll_dragged():
        drag_state['timer']=None
        if not drag_state['dragging'] or not drag_state['anchor'] or not app.tree.winfo_exists():return
        y=drag_state['y']
        height=app.tree.winfo_height()
        edge=42
        if y>=height-edge:
            # More speed as the pointer goes further outside the table.
            speed=min(8,max(1,1+max(0,y-height)//24))
            app.tree.yview_scroll(speed,'units')
        elif y<=edge:
            speed=min(8,max(1,1+max(0,-y)//24))
            app.tree.yview_scroll(-speed,'units')
        else:
            return
        select_dragged()
        drag_state['timer']=app.tree.after(65,scroll_dragged)
    def drag(e):
        if drag_state['anchor'] not in drag_state['index']:return 'break'
        drag_state['y']=e.y
        drag_state['dragging']=True
        select_dragged()
        if drag_state['timer'] is None:
            drag_state['timer']=app.tree.after(45,scroll_dragged)
        return 'break'
    app.record_drag_handlers={'press':press,'drag':drag,'release':drag_end,
                               'tick':scroll_dragged}
    app.tree.bind('<ButtonPress-1>',press,add='+')
    app.tree.bind('<B1-Motion>',drag)
    app.tree.bind('<ButtonRelease-1>',drag_end,add='+')
    # Right click preserves the selected range and offers statistics plus safe edit/delete.
    app.tree.bind('<Button-3>',app.show_selected_interval,add='+')
    # Display the batch selection count before the user chooses Delete.
    app.selected_rows_text=tk.StringVar(value='已选0口')
    count_label=ttk.Label(bar,textvariable=app.selected_rows_text,font=('Microsoft YaHei',8))
    record_tools.append(count_label)
    def update_selected_count(event=None):
        real_ids=set(app.tree.get_children())
        app.selected_rows_text.set('已选'+str(sum(1 for iid in app.tree.selection() if iid in real_ids))+'口')
    app.tree.bind('<<TreeviewSelect>>',update_selected_count,add='+')
    root.protocol('WM_DELETE_WINDOW',app.close);root.bind('<Control-s>',lambda e:app.save_tiers())
    for var in [app.bet,app.direction]+app.tiers['current']+app.tiers['history']:var.trace_add('write',lambda *_:app.live_calculation())
    history_popup=tk.Toplevel(root);history_popup.withdraw()
    history_popup.title('历史统计（展开/收起）');history_popup.geometry('500x460')
    history_popup.transient(root);app.history_popup=history_popup
    hw=ttk.Frame(history_popup,padding=8);hw.pack(fill='both',expand=True)
    ttk.Label(hw,text='历史统计（使用原版数据）',font=app.ui_fonts['stats']).pack(anchor='w')
    app.history_asset_stats=AssetStatsPanel(app,hw)
    app.history_asset_stats.frame.pack(fill='x',pady=(2,4))
    for title,key in [('庄闲差','diff'),('加权平均负','average'),('动态下注','interval')]:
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
    hist_btn=ttk.Button(header_right,text='展开历史 ▾',style='Fold.TButton')
    hist_btn.pack(side='right',padx=2);app.history_toggle=hist_btn
    def hide_history():
        history_popup.withdraw()
        hist_btn.configure(text='展开历史 ▾')
    def toggle_history():
        if history_popup.state()!='withdrawn':
            hide_history();return
        root.update_idletasks()
        x=max(0,root.winfo_rootx()+root.winfo_width()-505)
        y=root.winfo_rooty()+min(root.winfo_height()-460,max(140,int(root.winfo_height()*.42)))
        history_popup.geometry(f'500x460+{x}+{y}')
        history_popup.deiconify();history_popup.lift()
        hist_btn.configure(text='收起历史 ▴')
    hist_btn.configure(command=toggle_history)
    history_popup.protocol('WM_DELETE_WINDOW',hide_history)
    ttk.Button(hw,text='收起历史 ×',command=hide_history).pack(anchor='e')
    tools_popup=tk.Toplevel(root);tools_popup.withdraw()
    tools_popup.title('更多功能｜34项分类操作及完整25条统计')
    tools_popup.transient(root);app.tools_popup=tools_popup
    # One vertically scrollable surface for original tools and all 25 sections.
    outer=ttk.Frame(tools_popup,padding=5);outer.pack(fill='both',expand=True)
    outer.columnconfigure(0,weight=1);outer.rowconfigure(0,weight=1)
    more_canvas=tk.Canvas(outer,highlightthickness=0,borderwidth=0)
    more_scroll=ttk.Scrollbar(outer,orient='vertical',command=more_canvas.yview)
    more_canvas.configure(yscrollcommand=more_scroll.set)
    more_canvas.grid(row=0,column=0,sticky='nsew')
    more_scroll.grid(row=0,column=1,sticky='ns')
    body=ttk.Frame(more_canvas,padding=8)
    item=more_canvas.create_window((0,0),window=body,anchor='nw')
    body.bind('<Configure>',lambda e:more_canvas.configure(scrollregion=more_canvas.bbox('all')))
    more_canvas.bind('<Configure>',lambda e:more_canvas.itemconfigure(item,width=e.width))
    app.more_canvas=more_canvas
    app.virtual_asset_reference=tk.StringVar(value='虚拟资产（仅参考）：—')
    from feature_menu_latest import UnifiedFeatureMenu
    menu_frame=ttk.Frame(body)
    menu_frame.grid(row=0,column=0,columnspan=2,sticky='ew')
    app.unified_menu=UnifiedFeatureMenu(app,menu_frame)
    body.columnconfigure(0,weight=1);body.columnconfigure(1,weight=1)
    extra=ttk.LabelFrame(body,text='注码区间、有效口数与时薪',padding=3)
    extra.grid(row=1,column=0,columnspan=2,sticky='ew',pady=3)
    app.more_extra=extra
    # 34 numbered actions above are canonical; editable four tiers remain here.
    ttk.Label(extra,text='注码区间（4档手动输入）：').grid(row=2,column=0,sticky='w')
    tierbox=ttk.Frame(extra);tierbox.grid(row=2,column=1,columnspan=2,sticky='w')
    for i,var in enumerate(app.tiers['current']):
        entry=ttk.Entry(tierbox,textvariable=var,width=6,justify='right')
        entry.grid(row=0,column=i,padx=1)
        app.edit_widgets.append((entry,'normal'))
    save_tiers=ttk.Button(extra,text='保存四档注码',command=app.save_tiers)
    save_tiers.grid(row=3,column=0,columnspan=2,sticky='w',pady=2)
    app.action_widgets.append(save_tiers)
    ttk.Label(extra,textvariable=app.effective_count_text).grid(row=4,column=0,columnspan=2,sticky='w',pady=1)
    ttk.Button(body,text='关闭',command=tools_popup.withdraw).grid(row=11,column=0,columnspan=2,sticky='e',pady=9)
    def scroll_tool(event):
        if event.delta:
            more_canvas.yview_scroll(-int(event.delta/120) if abs(event.delta)>=120 else (-1 if event.delta>0 else 1),'units')
        return 'break'
    def bind_more_wheel(widget):
        # Leave text widgets and the scrollbar to handle their own scrolling.
        if not isinstance(widget,(tk.Text,ttk.Scrollbar)):
            widget.bind('<MouseWheel>',scroll_tool,add='+')
        for child in widget.winfo_children():bind_more_wheel(child)
    def toggle_tools():
        if tools_popup.state()!='withdrawn':
            tools_popup.withdraw();return
        w=min(780,root.winfo_screenwidth()-35)
        h=min(730,root.winfo_screenheight()-95)
        tools_popup.geometry(f'{w}x{h}+{max(0,root.winfo_rootx()-w)}+{max(0,root.winfo_rooty()+35)}')
        more_canvas.yview_moveto(0)
        tools_popup.deiconify();tools_popup.lift()
    tools_popup.protocol('WM_DELETE_WINDOW',tools_popup.withdraw)
    more=ttk.Button(header_right,text='更多功能 ▾',style='Fold.TButton',command=toggle_tools)
    more.pack(side='right',padx=2)
    wrap_buttons(control_widgets,max(200,assets.winfo_reqwidth()-12))

    tools.grid_remove()
    controls.grid_remove()
    app.tree.configure(displaycolumns=('count','result','bet','profit','organizer','round','end'))
    for name,width in [('count',83),('result',49),('bet',71),('profit',91),('organizer',108),('round',63),('end',88)]:app.tree.column(name,width=width,minwidth=40,stretch=True)
    def fit_top():
        if not panes.winfo_exists() or panes.winfo_height()<200:return
        if getattr(app,'dashboard_font_busy',False):return
        height=panes.winfo_height();width=panes.winfo_width()
        expanded=getattr(app,'dashboard_expanded',False)
        discipline=app.modification_ui.discipline_open
        if getattr(app,'layout46_size',None)==(width,height,expanded,discipline):return
        app.layout46_size=(width,height,expanded,discipline)
        app.dashboard_font_generation=getattr(app,'dashboard_font_generation',0)+1
        generation=app.dashboard_font_generation
        app.dashboard_font_fitting=True
        app.dashboard_layout='nine-cells'
        for cell in app.summary_cells.values():
            cell.grid_propagate(True)
            cell.configure(height=0)
        for col, group in enumerate(summary_columns):
            summary_panels.columnconfigure(col, weight=1, uniform='summary')
            group.grid_configure(row=0, column=col, columnspan=1)
        small=width<700
        compact_indicators=width<420
        app.three_bead_amount.configure(width=4 if compact_indicators else 7)
        for graph in (app.strength_panel.lsi_graph,app.strength_panel.chop_graph):
            graph.configure(width=12 if width<500 else 24,height=11)
        for key in ('core_value','preview_value','stats'):
            app.ui_fonts[key].configure(size=(9 if width<700 else 11) if expanded else (7 if height<950 else 10))
        app.ui_fonts['preview_label'].configure(size=(8 if width<700 else 9) if expanded else (6 if height<800 else (7 if height<950 else 9)))
        style.configure('Fold.TButton',font=('Microsoft YaHei',6 if height<950 else 8,'bold'),padding=0)
        app.borrowed_note_entry.configure(font=('Microsoft YaHei',6 if height<800 else 7,'bold'))
        style.configure('Feature43.TButton',font=('Microsoft YaHei',7 if small else 9,'bold'),padding=(1,0))
        app.modification_ui.dynamic_panel.frame.grid_remove()
        header_tools.place_forget();header_right.place_forget()
        app.modification_ui.banner.master.grid_configure(row=2)
        core.grid_configure(row=3)
        header_tools.grid(row=0,column=0,sticky='w');header_right.grid(row=0,column=0,sticky='e')
        if hasattr(app,'small_round_ui'):app.small_round_ui.fit_controls(width)
        banner_height=44 if expanded else (24 if height<850 else 34)
        if int(app.modification_ui.banner.cget('height'))!=banner_height:
            app.modification_ui.banner.configure(height=banner_height)
        if hasattr(app,'dashboard_zoom_button'):app.dashboard_zoom_button.place_configure(y=0,height=min(24,banner_height-4))
        if hasattr(app,'dashboard_finish_button'):app.dashboard_finish_button.place_configure(y=2,height=banner_height-4)
        app.ui_fonts['record_button'].configure(size=7 if width<600 else 9)
        app.ui_fonts['core_label'].configure(size=7 if width<600 else 8)
        app.bet_caption.configure(text='注：' if width<400 else '下一注：')
        app.bet_input_group.grid_slaves(row=0,column=1)[0].configure(width=3 if width<400 else (4 if width<600 else 6))
        goal_entry.configure(width=4 if width<600 else 5)
        goal_panel.grid_configure(row=0,column=2,columnspan=1,sticky='e',padx=(1,8 if width>=650 else 5))
        font_keys=('core_value','preview_value','stats','preview_label','core_label','record_button','base')
        baseline={key:int(app.ui_fonts[key].cget('size')) for key in font_keys}
        baseline['base']=8 if laptop else 9
        # Reclaim the eliminated dashboard row for the B/P history ledger.
        ratio=.35
        def children_fit(parent,cell):
            for child in parent.winfo_children():
                if child.winfo_ismapped():
                    if child.winfo_rootx()+child.winfo_width()>cell.winfo_rootx()+cell.winfo_width()+1:return False
                    if child.winfo_width()+1<child.winfo_reqwidth():return False
                    if not children_fit(child,cell):return False
            return True
        app.dashboard_font_busy=True
        try:
            for extra in ((2,1,0) if expanded else (1,0)):
                for key,size in baseline.items():app.ui_fonts[key].configure(size=size+extra)
                app.ui_fonts['dashboard_title'].configure(size=baseline['preview_label']+extra)
                dashboard_value.configure(size=baseline['core_value']+extra+2)
                style.configure('Fold.TButton',font=('Microsoft YaHei',(6 if height<950 else 8)+extra,'bold'))
                style.configure('Feature43.TButton',font=('Microsoft YaHei',(7 if small else 9)+extra,'bold'))
                style.configure('DashboardZoom.TButton',font=('Microsoft YaHei',7+extra,'bold'))
                app.borrowed_note_entry.configure(font=('Microsoft YaHei',(6 if height<800 else 7)+extra,'bold'))
                for group in summary_columns:
                    for row in range(3):group.rowconfigure(row,minsize=0)
                root.update_idletasks()
                # Keep both feature entrances top-aligned. On narrow windows,
                # move the small-round controls beneath the current entrance,
                # never move the historical entrance below the current one.
                current_feature=app.feature_hubs.buttons['current']
                current_feature.pack_configure(side='left',anchor='w')
                root.update_idletasks()
                split=header_tools.winfo_reqwidth()+header_right.winfo_reqwidth()+4>width
                if split:current_feature.pack_configure(side='top',anchor='w')
                header_tools.grid_configure(row=0,sticky='nw')
                root.update_idletasks()
                split=header_tools.winfo_reqwidth()+header_right.winfo_reqwidth()+4>width
                header_right.grid_configure(row=1 if split else 0,sticky='ne')
                app.modification_ui.banner.master.grid_configure(row=2)
                core.grid_configure(row=3)
                root.update_idletasks()
                for row in range(3):
                    needed=max(app.summary_cells[row,col].winfo_reqheight() for col in range(3))
                    for group in summary_columns:group.rowconfigure(row,minsize=needed)
                panes.sashpos(0,round(panes.winfo_height()*ratio))
                root.update_idletasks()
                # Evaluate the previous version's space budget first so that
                # the larger banner/headings cannot enlarge or shrink digits.
                old_caption=app.bet_caption.winfo_reqwidth()+app.ui_fonts['core_label'].measure('下一注：')-app.ui_fonts['core_label'].measure(app.bet_caption.cget('text'))
                bet_entry=app.bet_input_group.grid_slaves(row=0,column=1)[0]
                old_entry=bet_entry.winfo_reqwidth()+app.ui_fonts['base'].measure('0')*((4 if width<600 else 6)-int(bet_entry.cget('width')))
                direction_entry=app.bet_input_group.grid_slaves(row=0,column=2)[0]
                old_controls_width=old_caption+old_entry+direction_entry.winfo_reqwidth()+sum(b.winfo_reqwidth() for b in app.record_group.grid_slaves())+goal_panel.winfo_reqwidth()+9
                fits=top.winfo_reqheight()<=round(height*ratio)
                fits=fits and max(header_tools.winfo_reqwidth(),header_right.winfo_reqwidth())<=width
                fits=fits and old_controls_width+4<=panes.winfo_width()
                fits=fits and all(children_fit(cell,cell) for cell in app.summary_cells.values())

                app.dashboard_font_diagnostics=(extra,baseline,top.winfo_reqheight(),round(panes.winfo_height()*ratio),app.ui_fonts['core_value'].cget('size'))
                if fits:break
            app.dashboard_font_increase=extra
            # Give every column the same width. Fit the single-line
            # captions and values together before measuring the pane.
            preferred_title=baseline['preview_label']+extra+2
            preferred_value=baseline['core_value']+extra+1
            for reduction in range(6):
                app.ui_fonts['dashboard_title'].configure(size=max(6,preferred_title-reduction))
                dashboard_value.configure(size=max(6,preferred_value-reduction))
                root.update_idletasks()
                if max(group.winfo_reqwidth() for group in summary_columns)*3<=canvas.winfo_width():
                    break
            app.dashboard_value_size=int(dashboard_value.cget('size'))
            for row in range(3):
                needed=max(app.summary_cells[row,col].winfo_reqheight() for col in range(3))
                for col,group in enumerate(summary_columns):
                    group.rowconfigure(row,minsize=needed)
                    cell=app.summary_cells[row,col]
                    cell.configure(height=needed)
                    cell.grid_propagate(False)
            root.update_idletasks()
            app.dashboard_target_height=min(round(height*ratio),max(round(height*.31),top.winfo_reqheight()+2))
            panes.sashpos(0,app.dashboard_target_height)
            root.update_idletasks()
            fit_dashboard_view()
            app.modification_ui.draw_banner()
        finally:
            app.dashboard_font_busy=False
            app.dashboard_font_fitting=False
        root.after(30,fit_top)
    # Preserve the B/P height when dragging near the dividing sash.
    panes.bind('<B1-Motion>',lambda e:'break')
    last_size=[None]
    def resized(event):
        size=(event.width,event.height)
        if event.widget is panes and event.height>=200 and last_size[0]!=size:
            last_size[0]=size;root.after_idle(fit_top)
    panes.bind('<Configure>',resized,add='+')
    # Explicit window and font changes may refit. The configure callback
    # also picks up deliberate expansion of the rules panel.
    top.bind('<Configure>',lambda event:root.after_idle(fit_top),add='+')
    root.after(150,fit_top)
    from modification_ui import ModificationUI
    app.modification_ui=ModificationUI(app,top,assets,body)
    app.modification_ui.banner.configure(bg='#e5e5e5')
    # Use empty left/right stretches of the original 44px banner; never overlay
    # the centered golden plaque. In particular no extra toolbar row is added.
    header_tools.place(in_=app.modification_ui.banner,x=2,y=1)
    header_right.place(in_=app.modification_ui.banner,relx=1,anchor='ne',x=-2,y=1)
    # ModificationUI created its banner AFTER these toolbar frames. Tk keeps
    # the later canvas above earlier siblings unless these overlays are raised.
    # The controls must actually be visible, not merely reported as mapped.
    header_tools.lift()
    header_right.lift()
    # 43: only two main feature entrances, grouped by subject; original dialogs remain operational,
    # reachable via the numbered groups. B/P recording stays on the main screen.
    app.current_assets_button.pack_forget()
    app.zoom_button.pack_forget()
    app.status_preview.pack_forget()
    app.history_toggle.pack_forget()
    more.pack_forget()
    app.record_tools_bar.pack_forget()
    from feature_hubs_43 import FeatureHubs43
    app.feature_hubs = FeatureHubs43(app, header_tools, header_right)
    from small_round_ui_144 import SmallRoundUI
    app.small_round_ui=SmallRoundUI(app,header_tools,app.current_assets_window,app.small_asset_panel)
    small_round=app.small_round_ui
    fields=small_round.fields
    for (row,col),variable in {
        (0,1):small_round.cumulative_profit, (0,2):fields['hands'],
        (1,2):fields['net'], (2,1):fields['average'],
        (2,2):small_round.code_hole_pair,
    }.items():
        formatter=None if (row,col)==(0,2) else whole
        if (row,col)==(2,2):
            formatter=lambda value:' / '.join(whole(part) for part in value.split(' / '))
        add_summary_value(app.summary_cells[row,col],variable,formatter=formatter)
    small_difference=tk.StringVar(value='—')
    def refresh_small_difference(*_):
        small_difference.set(fields['net_hands'].get()+' / '+fields['rate'].get())
    for key in ('net_hands','rate'):
        fields[key].trace_add('write',refresh_small_difference)
    add_summary_value(app.summary_cells[1,1],small_difference)
    app.dashboard_expanded=False
    def toggle_dashboard_size():
        app.dashboard_expanded=not app.dashboard_expanded
        app.dashboard_zoom_button.configure(text='常规字号' if app.dashboard_expanded else '放大字号')
        fit_top()
    app.toggle_dashboard_size=toggle_dashboard_size
    style.configure('DashboardZoom.TButton',font=('Microsoft YaHei',7,'bold'),padding=0)
    app.dashboard_zoom_button=ttk.Button(top,text='放大字号',width=7,style='DashboardZoom.TButton',command=toggle_dashboard_size)
    app.dashboard_zoom_button.place(in_=app.modification_ui.banner,relx=1,x=-2,y=0,anchor='ne')
    app.dashboard_zoom_button.lift()
    app.dashboard_finish_text=tk.StringVar(value='结束：0')
    def show_manual_state(*_):app.dashboard_finish_text.set('结束：'+('1' if app.manual.get() else '0'))
    app.manual.trace_add('write',show_manual_state)
    app.dashboard_finish_button=ttk.Button(top,textvariable=app.dashboard_finish_text,width=7,style='DashboardZoom.TButton',command=lambda:app.manual.set(not app.manual.get()))
    app.dashboard_finish_button.place(in_=app.modification_ui.banner,x=2,y=0,anchor='nw')
    app.dashboard_finish_button.lift()
    app.action_widgets.append(app.dashboard_finish_button)
    # Keep the original functions alive as compatibility details, not third top-level buttons.
    # DynamicPanel already occupies left-column row 2 (zero-based row 1).
    bind_more_wheel(body)
    # A lightweight UI clock also captures after two idle hours even if no
    # button is pressed; it is independent of account writes/backup timing.
    def poll_idle_asset():
        if getattr(app,'ui_closed',False) or not root.winfo_exists():return
        if hasattr(app,'view'):
            app.refresh_idle_asset()
            app.refresh_commission()
        root.after(5000,poll_idle_asset)
    root.after(5000,poll_idle_asset)
    from desktop_app import boot_with_snapshot
    app.submit(lambda:boot_with_snapshot(directory),app.started,'正在检查数据库与安全升级……')
