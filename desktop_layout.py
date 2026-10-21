"""Compact, resizable layout. All accounting remains in the existing controller."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import os
from version_policy import APP_NAME,APP_VERSION,EXCEL_STANDARD

def build(app,root,directory):
    import tkinter as tk
    from tkinter import ttk,messagebox,filedialog
    app.tk=tk;app.ttk=ttk;app.messagebox=messagebox;app.filedialog=filedialog;app.root=root
    app.executor=ThreadPoolExecutor(max_workers=1);app.controller=None;app.busy=False;app.suppress_live=False
    app.action_widgets=[];app.edit_widgets=[];app.history_pending=False
    # New Compact04 edition has a separate writable ledger. The original v0.5.1 records are never opened here.
    if directory is None:
        base=Path(os.environ.get('LOCALAPPDATA') or (Path.home()/'AppData'/'Local'))
        directory=base/'ZhiDaZhuang16-Compact04-Isolated'
    root.title(APP_NAME+' — '+APP_VERSION+' 紧凑04独立记录版')
    # Open at 38% of the screen on the right, but remain freely resizable/maximizable.
    screen_width=root.winfo_screenwidth();screen_height=root.winfo_screenheight()
    initial_width=max(350,round(screen_width*.38));initial_height=max(500,screen_height-80)
    root.geometry(f'{initial_width}x{initial_height}+{max(0,screen_width-initial_width-8)}+20')
    root.minsize(340,500)
    from tkinter import font as tkfont
    app.ui_fonts={
        'base':tkfont.Font(root,family='Microsoft YaHei',size=10),
        'stats':tkfont.Font(root,family='Microsoft YaHei',size=10,weight='bold'),
        'fund':tkfont.Font(root,family='Microsoft YaHei',size=10,weight='bold'),
        'rows':tkfont.Font(root,family='Microsoft YaHei',size=11),
        'head':tkfont.Font(root,family='Microsoft YaHei',size=10,weight='bold'),
        'core_title':tkfont.Font(root,family='Microsoft YaHei',size=12,weight='bold'),
        'core_label':tkfont.Font(root,family='Microsoft YaHei',size=11,weight='bold'),
        'core_value':tkfont.Font(root,family='Microsoft YaHei',size=11,weight='bold'),
        'preview_label':tkfont.Font(root,family='Microsoft YaHei',size=10),
        'preview_value':tkfont.Font(root,family='Microsoft YaHei',size=10),
        'record_button':tkfont.Font(root,family='Microsoft YaHei',size=12,weight='bold')
    }
    style=ttk.Style(root);style.theme_use('clam')
    for kind in ('TLabel','TButton','TCheckbutton','TEntry','TCombobox'):
        style.configure(kind,font=app.ui_fonts['base'])
    style.configure('Records.Treeview',font=app.ui_fonts['rows'],rowheight=28)
    style.configure('Treeview.Heading',font=app.ui_fonts['head'])
    style.configure('Core.TLabel',font=app.ui_fonts['core_title'],foreground='#b71932')
    app.notice=tk.StringVar(value='正在检查和打开数据库……')
    ttk.Label(root,textvariable=app.notice,foreground='#744219',anchor='w').pack(fill='x',padx=8,pady=2)
    panes=ttk.Panedwindow(root,orient='vertical');panes.pack(fill='both',expand=True);app.panes=panes
    upper=ttk.Frame(panes);lower=ttk.Frame(panes);panes.add(upper,weight=1);panes.add(lower,weight=2)
    # Scrollable safety fallback; mandatory current/assets figures remain at the top.
    scroll=tk.Canvas(upper,highlightthickness=0,height=100);scroll.pack(side='left',fill='both',expand=True);app.top_scroll=scroll
    v=ttk.Scrollbar(upper,orient='vertical',command=scroll.yview);v.pack(side='right',fill='y');scroll.configure(yscrollcommand=v.set)
    top=ttk.Frame(scroll,padding=(2,1));item=scroll.create_window((0,0),window=top,anchor='nw')
    top.bind('<Configure>',lambda e:scroll.configure(scrollregion=scroll.bbox('all')))
    scroll.bind('<Configure>',lambda e:scroll.itemconfigure(item,width=e.width))
    top.columnconfigure(0,weight=1);top.columnconfigure(1,weight=1);top.columnconfigure(2,weight=1)
    summary_panels=ttk.Panedwindow(top,orient='horizontal')
    app.summary_panels=summary_panels
    app.sides={};app.tiers={};summary_frames={};compact_stat_labels=[]
    for side,title in (('current','当前回合'),('history','历史总统计')):
        frame=ttk.LabelFrame(summary_panels,text=title,padding=1)
        summary_frames[side]=frame
        variables={key:tk.StringVar(value='—') for key in ('count','bp','rate','diff','profit','average','interval')};app.sides[side]=variables
        fields=[(0,0,'已开','count'),(0,2,'庄 / 闲','bp'),(1,0,'庄胜率','rate'),(1,2,'庄闲差','diff'),(2,0,'做盘盈亏' if side=='current' else '真实累计盈亏','profit')]
        for row,column,label,key in fields:
            lab=ttk.Label(frame,text=label+'：');lab.grid(row=row,column=column,sticky='w')
            compact_stat_labels.append((lab,label+'：',{'庄 / 闲':'庄/闲','庄胜率':'胜率','真实累计盈亏':'真实盈亏'}.get(label,label)+'：'))
            w=ttk.Label(frame,textvariable=variables[key],font=app.ui_fonts['stats'],anchor='e');w.grid(row=row,column=column+1,columnspan=3 if key=='profit' else 1,sticky='ew',padx=1)
            if side=='current' and key=='profit':app.profit_indicator=w
        frame.columnconfigure(1,weight=1)
        frame.columnconfigure(3,weight=1)
        tierbox=ttk.Frame(frame);tierbox.grid(row=3,column=0,columnspan=4,sticky='ew')
        app.tiers[side]=[]
        for i in range(4):
            var=tk.StringVar(value=('30','100','200','300')[i]);app.tiers[side].append(var)
            entry=ttk.Entry(tierbox,textvariable=var,width=4,justify='right');entry.grid(row=0,column=i,padx=0);app.edit_widgets.append((entry,'normal'))
    core=ttk.LabelFrame(top,text='下注核心参考区（预览不入账）',padding=1)
    core.columnconfigure(0,weight=1);core.columnconfigure(2,weight=1)
    # Preserve original current/history live-calculation variables and child widgets
    # without putting the old two-side-by-side reference grid on the screen.
    current_ref=ttk.Frame(core)
    core_divider=tk.Frame(core,bg='#c92336',width=2)
    history_ref=ttk.Frame(core)
    app.core_current=current_ref;app.core_history=history_ref
    # Every outcome is a four-column grid rather than an uneven text string.
    # This aligns the average heading on win/loss rows and on the history side.
    style.configure('CoreLabel.TLabel',font=app.ui_fonts['core_label'])
    style.configure('CoreValue.TLabel',font=app.ui_fonts['core_value'],foreground='#b71932')
    # What-if numbers are quieter than actionable average/interval references.
    style.configure('PreviewLabel.TLabel',font=app.ui_fonts['preview_label'])
    style.configure('PreviewValue.TLabel',font=app.ui_fonts['preview_value'],foreground='#222222')
    ttk.Label(current_ref,text='本回合',style='CoreLabel.TLabel').grid(row=0,column=0,columnspan=4,sticky='w')
    ttk.Label(history_ref,text='历史统计',style='CoreLabel.TLabel').grid(row=0,column=0,columnspan=4,sticky='w')
    app.win_preview=tk.StringVar(value='假如赢：—');app.loss_preview=tk.StringVar(value='假如输：—')
    app.win_history_preview=tk.StringVar(value='历史盈亏 —');app.loss_history_preview=tk.StringVar(value='历史盈亏 —')
    app.preview_totals={kind:tk.StringVar(value='—') for kind in ('win','loss')}
    app.preview_averages={kind:tk.StringVar(value='—') for kind in ('win','loss')}
    app.history_totals={kind:tk.StringVar(value='—') for kind in ('win','loss')}
    app.history_averages={kind:tk.StringVar(value='—') for kind in ('win','loss')}
    for row,kind,verb in ((1,'win','假如赢'),(2,'loss','假如输')):
        ttk.Label(current_ref,text=verb+'：',style='PreviewLabel.TLabel').grid(row=row,column=0,sticky='w')
        ttk.Label(current_ref,textvariable=app.preview_totals[kind],style='PreviewValue.TLabel').grid(row=row,column=1,sticky='w',padx=(1,2))
        ttk.Label(current_ref,text='平均：',style='PreviewLabel.TLabel').grid(row=row,column=2,sticky='w')
        ttk.Label(current_ref,textvariable=app.preview_averages[kind],style='PreviewValue.TLabel').grid(row=row,column=3,sticky='w',padx=1)
        ttk.Label(history_ref,text='历史盈亏：',style='PreviewLabel.TLabel').grid(row=row,column=0,sticky='w')
        ttk.Label(history_ref,textvariable=app.history_totals[kind],style='PreviewValue.TLabel').grid(row=row,column=1,sticky='w',padx=(1,2))
        ttk.Label(history_ref,text='历史平均：',style='PreviewLabel.TLabel').grid(row=row,column=2,sticky='w')
        ttk.Label(history_ref,textvariable=app.history_averages[kind],style='PreviewValue.TLabel').grid(row=row,column=3,sticky='w',padx=1)
    app.tier_text={side:tk.StringVar(value='—') for side in ('current','history')}
    compact_core_labels=[]
    for side,frame,prefix in [('current',current_ref,'本回合'),('history',history_ref,'历史')]:
        for row,label,variable in [(3,'平均差',app.sides[side]['average']),(4,'注码区间',app.tier_text[side]),(5,'动态下注',app.sides[side]['interval'])]:
            heading=ttk.Label(frame,text=prefix+label+'：',style='CoreLabel.TLabel');heading.grid(row=row,column=0,columnspan=2,sticky='w');compact_core_labels.append((heading,prefix+label+'：',label+'：'))
            ttk.Label(frame,textvariable=variable,style='CoreValue.TLabel').grid(row=row,column=2,columnspan=2,sticky='w',padx=1)
    # Model 04 visual order: hypothetical win/loss on one row, then average + history,
    # then tier range and dynamic wager. Values are bound to the original StringVars.
    preview_strip=ttk.Frame(core);preview_strip.grid(row=1,column=0,columnspan=3,sticky='ew',padx=2)
    for col,kind,title in ((0,'win','假如赢：'),(1,'loss','假如输：')):
        sidebox=ttk.Frame(preview_strip);sidebox.grid(row=0,column=col,sticky='w',padx=(1,6))
        ttk.Label(sidebox,text=title,style='PreviewLabel.TLabel').pack(side='left')
        ttk.Label(sidebox,textvariable=app.preview_totals[kind],style='PreviewValue.TLabel').pack(side='left')
        ttk.Label(sidebox,text='  平均：',style='PreviewLabel.TLabel').pack(side='left')
        ttk.Label(sidebox,textvariable=app.preview_averages[kind],style='PreviewValue.TLabel').pack(side='left')
    avgbar=ttk.Frame(core);avgbar.grid(row=2,column=0,columnspan=3,sticky='w',padx=2)
    ttk.Label(avgbar,text='平均差：',style='CoreLabel.TLabel').pack(side='left')
    ttk.Label(avgbar,textvariable=app.sides['current']['average'],style='CoreValue.TLabel').pack(side='left')
    def toggle_history():
        opened=getattr(app,'history_popup',None)
        if opened is not None and opened.winfo_exists():
            opened.destroy();app.history_popup=None;history_button.configure(text='展开历史 ▾');return
        win=tk.Toplevel(root);app.history_popup=win
        win.title('历史统计（按需展开）— 紧凑04');win.geometry('335x420')
        win.transient(root)
        pad=ttk.Frame(win,padding=10);pad.pack(fill='both',expand=True)
        ttk.Label(pad,text='历史总统计',font=app.ui_fonts['core_title']).pack(anchor='w',pady=(0,6))
        for title,key in [('历史已开','count'),('庄 / 闲','bp'),('历史庄胜率','rate'),('历史庄闲差','diff'),('真实累计盈亏','profit'),('历史平均差','average'),('历史动态下注','interval')]:
            line=ttk.Frame(pad);line.pack(fill='x',pady=2)
            ttk.Label(line,text=title+'：').pack(side='left')
            ttk.Label(line,textvariable=app.sides['history'][key],font=app.ui_fonts['stats']).pack(side='right')
        ttk.Label(pad,text='历史四档注码（独立可编辑）').pack(anchor='w',pady=(9,2))
        htiers=ttk.Frame(pad);htiers.pack(fill='x')
        for i,var in enumerate(app.tiers['history']):
            ttk.Entry(htiers,textvariable=var,width=6,justify='right').grid(row=0,column=i,padx=1)
        ttk.Label(pad,text='历史下注预览（不入账）').pack(anchor='w',pady=(8,3))
        for label,total,average in [('假如赢：',app.history_totals['win'],app.history_averages['win']),('假如输：',app.history_totals['loss'],app.history_averages['loss'])]:
            line=ttk.Frame(pad);line.pack(anchor='w')
            ttk.Label(line,text=label).pack(side='left')
            ttk.Label(line,textvariable=total).pack(side='left')
            ttk.Label(line,text='  平均：').pack(side='left')
            ttk.Label(line,textvariable=average).pack(side='left')
        def close_history():
            if win.winfo_exists():win.destroy()
            app.history_popup=None;history_button.configure(text='展开历史 ▾')
        ttk.Button(pad,text='收起历史',command=close_history).pack(anchor='e',pady=(9,0))
        win.protocol('WM_DELETE_WINDOW',close_history)
        history_button.configure(text='收起历史 ▴')
    history_button=ttk.Button(avgbar,text='展开历史 ▾',command=toggle_history)
    history_button.pack(side='left',padx=(12,0))
    for line,title,var in ((3,'注码区间：',app.tier_text['current']),(4,'动态下注：',app.sides['current']['interval'])):
        strip=ttk.Frame(core);strip.grid(row=line,column=0,columnspan=3,sticky='w',padx=2)
        ttk.Label(strip,text=title,style='CoreLabel.TLabel').pack(side='left')
        ttk.Label(strip,textvariable=var,style='CoreValue.TLabel').pack(side='left')
    # Keep one actual stake field and both record buttons beside the what-if
    # values. The same StringVars still drive the live preview; no duplicate
    # betting inputs or duplicate record handlers are created.
    app.core_reference=core
    app.bet=tk.StringVar(value='30');app.direction=tk.StringVar(value='庄');app.manual=tk.BooleanVar(value=False)
    bet_controls=ttk.Frame(core);bet_controls.grid(row=0,column=0,columnspan=3,pady=(2,3))
    app.bet_controls=bet_controls
    bet_caption=ttk.Label(bet_controls,text='下一注：',style='CoreLabel.TLabel')
    bet_entry=ttk.Entry(bet_controls,textvariable=app.bet,width=7);app.edit_widgets.append((bet_entry,'normal'))
    direction_entry=ttk.Combobox(bet_controls,textvariable=app.direction,values=('庄','闲'),state='readonly',width=3);app.edit_widgets.append((direction_entry,'readonly'))
    app.record_buttons=[]
    for text,result,color in [('记录庄 B','B','#c92336'),('记录闲 P','P','#1558bb')]:
        button=tk.Button(bet_controls,text=text,fg=color,font=app.ui_fonts['record_button'],command=lambda r=result:app.record(r))
        app.record_buttons.append(button)
    app.fund_text=tk.StringVar(value='账户检查中……')
    assets=ttk.LabelFrame(summary_panels,text='账户资产与进度',padding=1)
    ttk.Label(assets,textvariable=app.fund_text,font=app.ui_fonts['fund'],anchor='w').pack(fill='both',expand=True)
    virtual_edit_bar=ttk.Frame(assets);virtual_edit_bar.pack(fill='x',pady=(1,0))
    edit_target=ttk.Button(virtual_edit_bar,text='修改虚拟追加',command=app.edit_virtual_total);edit_target.pack(side='left',padx=2)
    zero_target=ttk.Button(virtual_edit_bar,text='追加归零',command=app.zero_virtual_total);zero_target.pack(side='left',padx=2)
    app.action_widgets.extend((edit_target,zero_target))
    # History remains live in memory but opens on demand, never shrinking current/assets.
    for section in (summary_frames['current'],assets):
        summary_panels.add(section,weight=1)
    controls=ttk.Frame(top)
    checkbox=ttk.Checkbutton(controls,text='下一口重开回合',variable=app.manual);app.edit_widgets.append((checkbox,'normal'))
    control_widgets=[checkbox]
    for label,fn in [('和局（不计口）',lambda:app.record('T')),('预览',app.preview),('保存注码',app.save_tiers)]:
        b=ttk.Button(controls,text=label,command=fn);control_widgets.append(b);app.action_widgets.append(b)
    def toggle_tools():
        if tools.winfo_manager():
            tools.grid_remove();more_button.configure(text='展开更多功能 ▾')
        else:
            tools.grid(row=3,column=0,columnspan=3,sticky='ew',padx=1,pady=0)
            more_button.configure(text='收起更多功能 ▴')
    more_button=ttk.Button(controls,text='展开更多功能 ▾',command=toggle_tools)
    control_widgets.append(more_button)
    app.more_button=more_button
    tools=ttk.Frame(top)
    operations=[('逐笔追加虚拟利润',app.append_virtual),('重新做盘（仅虚拟）',app.reset_virtual),('虚拟追加历史',app.virtual_history),('资金存取',app.cash),('初始资金',app.initial),('完整备份/U盘',app.backup),('恢复备份',app.restore_backup),('按口号更正',app.correct_history),('重试备份',app.retry),('自动自检',app.check),('历史回合',app.rounds),('走势图',app.graph),('导出历史',app.export)]
    buttons=[]
    for label,fn in operations:
        b=ttk.Button(tools,text=label,command=fn);buttons.append(b);app.action_widgets.append(b)
    app.tool_buttons=buttons
    def wrap_buttons(widgets,available):
        available=max(200,available-2);used=0;row=0;column=0
        for widget in widgets:
            width=widget.winfo_reqwidth()+2
            if used and used+width>available:
                row+=1;column=0;used=0
            widget.grid(row=row,column=column,padx=0,pady=0,sticky='w')
            used+=width;column+=1
    tools.bind('<Configure>',lambda e:wrap_buttons(buttons,e.width))
    controls.bind('<Configure>',lambda e:wrap_buttons(control_widgets,e.width))
    app.preview_text=tk.StringVar(value='');app.batch=tk.StringVar(value='1')
    bar=ttk.Frame(lower,padding=(6,2));bar.pack(fill='x')
    batch_label=ttk.Label(bar,text='逐口记录　批次')
    entry=ttk.Entry(bar,textvariable=app.batch,width=6);app.edit_widgets.append((entry,'normal'))
    record_tools=[batch_label,entry]
    for label,fn in [('查询',app.query_batch),('修改选中口',app.edit_selected),('删除选中记录',app.delete_selected),('全选当前批次',app.select_all),('撤销最近N口',app.undo_recent),('长期总览',app.overview)]:
        b=ttk.Button(bar,text=label,command=fn);record_tools.append(b);app.action_widgets.append(b)
    bar.bind('<Configure>',lambda e:wrap_buttons(record_tools,e.width))
    table=ttk.Frame(lower);table.pack(fill='both',expand=True,padx=1,pady=1)
    columns=('count','result','bet','profit','round','round_diff','round_profit','history_profit','funds','end')
    labels=('全局口数','庄闲','注额','本口盈亏','回合号','回合差','回合真实盈亏','累计真实盈亏','真实总资金','结算类型')
    # Six visual columns only; all ten original columns remain in each record.
    app.tree=ttk.Treeview(table,columns=columns,displaycolumns=('count','result','bet','profit','round','end'),show='headings',height=26,selectmode='extended',style='Records.Treeview')
    for key,label in zip(columns,labels):
        # Preserve all ten columns and horizontal scrolling; front-load narrow-window essentials.
        preferred={'count':82,'result':48,'bet':70,'profit':89,'round':63,'end':87}
        app.tree.heading(key,text=label);app.tree.column(key,width=preferred.get(key,110),minwidth=45,anchor='center' if key in ('result','end') else 'e',stretch=True)
    for result,color in [('B','#c92336'),('P','#1558bb')]:app.tree.tag_configure(result,foreground=color,font=('Microsoft YaHei',14,'bold'))
    app.tree.grid(row=0,column=0,sticky='nsew');table.columnconfigure(0,weight=1);table.rowconfigure(0,weight=1)
    sy=ttk.Scrollbar(table,orient='vertical',command=app.tree.yview);sy.grid(row=0,column=1,sticky='ns');sx=ttk.Scrollbar(table,orient='horizontal',command=app.tree.xview);sx.grid(row=1,column=0,sticky='ew');app.tree.configure(yscrollcommand=sy.set,xscrollcommand=sx.set)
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
    # Preserve the original v0.5.1 live variables and business logic, changing presentation only.
    # Stable 0.5.1 dashboard structure: same zones at every window width,
    # without switching their order or changing font sizes as the window resizes.
    # The three summary columns have draggable separators; all record columns
    # retain the original independently draggable Treeview headings.
    last_pane_size=[None]
    core.grid(row=0,column=0,columnspan=3,sticky='ew',padx=1,pady=0)
    summary_panels.grid(row=1,column=0,columnspan=3,sticky='ew',padx=1,pady=0)
    controls.grid(row=2,column=0,columnspan=3,sticky='ew',padx=1,pady=0)
    tools.grid(row=3,column=0,columnspan=3,sticky='ew',padx=1,pady=0)
    tools.grid_remove()
    for column in range(3):top.columnconfigure(column,weight=1)
    # Always use the same compact wording, avoiding distracting layout jumps.
    for label,full,short in compact_stat_labels+compact_core_labels:
        label.configure(text=short)
    # Trim presentation only: same numerical StringVars, formulas and actions.
    bet_caption.grid(row=0,column=0,sticky='w')
    bet_entry.grid(row=0,column=1,padx=1,sticky='w')
    direction_entry.grid(row=0,column=2,padx=1,sticky='w')
    app.record_buttons[0].grid(row=0,column=3,pady=0,padx=1,sticky='w')
    app.record_buttons[1].grid(row=0,column=4,pady=0,padx=1,sticky='w')
    # Record controls remain first in view; never stack/hide the top cards.
    baseline={'base':9,'stats':9,'fund':9,'rows':11,'head':9,'core_title':11,
              'core_label':10,'core_value':10,'preview_label':10,'preview_value':10,'record_button':11}
    for key,value in baseline.items():
        app.ui_fonts[key].configure(size=value)
    style.configure('Records.Treeview',rowheight=28)
    # Extra width can reveal longer numbers; do not reparent or magnify cards.
    def keep_table_visible(event):
        # Only outer pane resizing resets the default 40/60 split. Dragging the
        # separator manually does not resize the outer pane and remains allowed.
        size=(event.width,event.height)
        if event.widget is not panes or event.height<200 or last_pane_size[0]==size:return
        last_pane_size[0]=size
        root.after_idle(lambda:panes.sashpos(0,int(panes.winfo_height()*.34)) if panes.winfo_exists() else None)
    panes.bind('<Configure>',keep_table_visible,add='+')
    root.after(150,lambda:panes.sashpos(0,int(panes.winfo_height()*.34)))
    from desktop_app import boot
    app.submit(lambda:boot(directory),app.started,'正在检查数据库与安全升级……')

