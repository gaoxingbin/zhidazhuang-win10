"""Compact, resizable layout. All accounting remains in the existing controller."""
from concurrent.futures import ThreadPoolExecutor
from version_policy import APP_NAME,APP_VERSION,EXCEL_STANDARD

def build(app,root,directory):
    import tkinter as tk
    from tkinter import ttk,messagebox,filedialog
    app.tk=tk;app.ttk=ttk;app.messagebox=messagebox;app.filedialog=filedialog;app.root=root
    app.executor=ThreadPoolExecutor(max_workers=1);app.controller=None;app.busy=False;app.suppress_live=False
    app.action_widgets=[];app.edit_widgets=[];app.history_pending=False
    root.title(APP_NAME+' — '+APP_VERSION+' 统一整改验收版')
    root.geometry(str(min(1440,root.winfo_screenwidth()-40))+'x'+str(min(960,root.winfo_screenheight()-80)));root.minsize(920,620)
    style=ttk.Style(root);style.theme_use('clam')
    style.configure('Records.Treeview',font=('Microsoft YaHei',11),rowheight=28)
    style.configure('Treeview.Heading',font=('Microsoft YaHei',10,'bold'))
    style.configure('Core.TLabel',font=('Microsoft YaHei',12,'bold'),foreground='#b71932')
    app.notice=tk.StringVar(value='正在检查和打开数据库……')
    ttk.Label(root,textvariable=app.notice,foreground='#744219',anchor='w').pack(fill='x',padx=8,pady=2)
    panes=ttk.Panedwindow(root,orient='vertical');panes.pack(fill='both',expand=True);app.panes=panes
    upper=ttk.Frame(panes);lower=ttk.Frame(panes);panes.add(upper,weight=1);panes.add(lower,weight=2)
    # Scrollable upper panel keeps every control reachable on small/DPI screens.
    scroll=tk.Canvas(upper,highlightthickness=0,height=270);scroll.pack(side='left',fill='both',expand=True);app.top_scroll=scroll
    v=ttk.Scrollbar(upper,orient='vertical',command=scroll.yview);v.pack(side='right',fill='y');scroll.configure(yscrollcommand=v.set)
    top=ttk.Frame(scroll,padding=(6,2));item=scroll.create_window((0,0),window=top,anchor='nw')
    top.bind('<Configure>',lambda e:scroll.configure(scrollregion=scroll.bbox('all')))
    scroll.bind('<Configure>',lambda e:scroll.itemconfigure(item,width=e.width))
    top.columnconfigure(0,weight=3);top.columnconfigure(1,weight=5);top.columnconfigure(2,weight=2)
    stats=ttk.Frame(top);stats.grid(row=0,column=0,sticky='nsew',padx=3)
    app.sides={};app.tiers={}
    for col,(side,title) in enumerate((('current','当前回合'),('history','历史总统计'))):
        frame=ttk.LabelFrame(stats,text=title,padding=3);frame.grid(row=0,column=col,sticky='nsew',padx=2);stats.columnconfigure(col,weight=1)
        variables={key:tk.StringVar(value='—') for key in ('count','bp','rate','diff','profit','average','interval')};app.sides[side]=variables
        fields=[(0,0,'已开','count'),(0,2,'庄 / 闲','bp'),(1,0,'庄胜率','rate'),(1,2,'庄闲差','diff'),(2,0,'做盘盈亏' if side=='current' else '真实累计盈亏','profit')]
        for row,column,label,key in fields:
            ttk.Label(frame,text=label+'：').grid(row=row,column=column,sticky='w')
            w=ttk.Label(frame,textvariable=variables[key],font=('Microsoft YaHei',10,'bold'),anchor='e');w.grid(row=row,column=column+1,columnspan=3 if key=='profit' else 1,sticky='ew',padx=4)
            if side=='current' and key=='profit':app.profit_indicator=w
        frame.columnconfigure(1,weight=1)
        frame.columnconfigure(3,weight=1)
        tierbox=ttk.Frame(frame);tierbox.grid(row=3,column=0,columnspan=4,sticky='ew')
        app.tiers[side]=[]
        for i in range(4):
            var=tk.StringVar(value=('30','100','200','300')[i]);app.tiers[side].append(var)
            entry=ttk.Entry(tierbox,textvariable=var,width=5,justify='right');entry.grid(row=0,column=i,padx=1);app.edit_widgets.append((entry,'normal'))
    core=ttk.LabelFrame(top,text='下注核心参考区（预览不入账）',padding=4);core.grid(row=0,column=1,sticky='nsew',padx=3)
    core.columnconfigure(0,weight=1);core.columnconfigure(2,weight=1)
    current_ref=ttk.Frame(core);current_ref.grid(row=0,column=0,sticky='nsew',padx=(3,9))
    tk.Frame(core,bg='#c92336',width=2).grid(row=0,column=1,sticky='ns',padx=4)
    history_ref=ttk.Frame(top);history_ref.grid(row=0,column=2,sticky='nsew',padx=3)
    app.core_current=current_ref;app.core_history=history_ref
    # Every outcome is a four-column grid rather than an uneven text string.
    # This aligns the average heading on win/loss rows and on the history side.
    style.configure('CoreLabel.TLabel',font=('Microsoft YaHei',11,'bold'))
    style.configure('CoreValue.TLabel',font=('Microsoft YaHei',11,'bold'),foreground='#b71932')
    # What-if numbers are quieter than actionable average/interval references.
    style.configure('PreviewLabel.TLabel',font=('Microsoft YaHei',10))
    style.configure('PreviewValue.TLabel',font=('Microsoft YaHei',10),foreground='#222222')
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
        ttk.Label(current_ref,textvariable=app.preview_totals[kind],style='PreviewValue.TLabel').grid(row=row,column=1,sticky='w',padx=(4,10))
        ttk.Label(current_ref,text='平均：',style='PreviewLabel.TLabel').grid(row=row,column=2,sticky='w')
        ttk.Label(current_ref,textvariable=app.preview_averages[kind],style='PreviewValue.TLabel').grid(row=row,column=3,sticky='w',padx=4)
        ttk.Label(history_ref,text='历史盈亏：',style='PreviewLabel.TLabel').grid(row=row,column=0,sticky='w')
        ttk.Label(history_ref,textvariable=app.history_totals[kind],style='PreviewValue.TLabel').grid(row=row,column=1,sticky='w',padx=(4,10))
        ttk.Label(history_ref,text='历史平均：',style='PreviewLabel.TLabel').grid(row=row,column=2,sticky='w')
        ttk.Label(history_ref,textvariable=app.history_averages[kind],style='PreviewValue.TLabel').grid(row=row,column=3,sticky='w',padx=4)
    app.tier_text={side:tk.StringVar(value='—') for side in ('current','history')}
    for side,frame,prefix in [('current',current_ref,'本回合'),('history',history_ref,'历史')]:
        for row,label,variable in [(3,'平均差',app.sides[side]['average']),(4,'注码区间',app.tier_text[side]),(5,'动态下注',app.sides[side]['interval'])]:
            ttk.Label(frame,text=prefix+label+'：',style='CoreLabel.TLabel').grid(row=row,column=0,columnspan=2,sticky='w')
            ttk.Label(frame,textvariable=variable,style='CoreValue.TLabel').grid(row=row,column=2,columnspan=2,sticky='w',padx=4)
    # Keep one actual stake field and both record buttons beside the what-if
    # values. The same StringVars still drive the live preview; no duplicate
    # betting inputs or duplicate record handlers are created.
    app.core_reference=core
    app.bet=tk.StringVar(value='30');app.direction=tk.StringVar(value='庄');app.manual=tk.BooleanVar(value=False)
    bet_controls=ttk.Frame(core);bet_controls.grid(row=1,column=0,columnspan=3,pady=(4,0))
    app.bet_controls=bet_controls
    ttk.Label(bet_controls,text='下一注：',style='CoreLabel.TLabel').pack(side='left')
    entry=ttk.Entry(bet_controls,textvariable=app.bet,width=9);entry.pack(side='left',padx=3);app.edit_widgets.append((entry,'normal'))
    entry=ttk.Combobox(bet_controls,textvariable=app.direction,values=('庄','闲'),state='readonly',width=4);entry.pack(side='left');app.edit_widgets.append((entry,'readonly'))
    app.record_buttons=[]
    for text,result,color in [('记录庄 B','B','#c92336'),('记录闲 P','P','#1558bb')]:
        button=tk.Button(bet_controls,text=text,fg=color,font=('Microsoft YaHei',12,'bold'),command=lambda r=result:app.record(r));button.pack(side='left',padx=3);app.record_buttons.append(button)
    app.fund_text=tk.StringVar(value='账户检查中……')
    assets=ttk.LabelFrame(core,text='账户资产与进度',padding=3);assets.grid(row=0,column=2,sticky='nsew',padx=3);app.asset_panel=assets
    ttk.Label(assets,textvariable=app.fund_text,font=('Microsoft YaHei',10,'bold'),anchor='w').pack(fill='both',expand=True)
    virtual_edit_bar=ttk.Frame(assets);virtual_edit_bar.pack(fill='x',pady=(3,0))
    edit_target=ttk.Button(virtual_edit_bar,text='修改虚拟追加',command=app.edit_virtual_total);edit_target.pack(side='left',padx=2)
    zero_target=ttk.Button(virtual_edit_bar,text='追加归零',command=app.zero_virtual_total);zero_target.pack(side='left',padx=2)
    app.action_widgets.extend((edit_target,zero_target))
    controls=ttk.Frame(top);controls.grid(row=1,column=0,columnspan=3,sticky='w')
    checkbox=ttk.Checkbutton(controls,text='下一口重开回合',variable=app.manual);checkbox.pack(side='left',padx=4);app.edit_widgets.append((checkbox,'normal'))
    for label,fn in [('和局（不计口）',lambda:app.record('T')),('预览',app.preview),('保存注码',app.save_tiers)]:
        b=ttk.Button(controls,text=label,command=fn);b.pack(side='left',padx=2);app.action_widgets.append(b)
    tools=ttk.Frame(top);tools.grid(row=2,column=0,columnspan=3,sticky='ew',pady=2)
    operations=[('逐笔追加虚拟利润',app.append_virtual),('重新做盘（仅虚拟）',app.reset_virtual),('虚拟追加历史',app.virtual_history),('资金存取',app.cash),('初始资金',app.initial),('完整导出/备份',app.backup),('自动导入旧版',app.import_complete),('选择文件导入',lambda:app.import_complete(True)),('恢复备份',app.restore_backup),('按口号更正',app.correct_history),('重试备份',app.retry),('自动自检',app.check),('历史回合',app.rounds),('走势图',app.graph),('导出历史',app.export)]
    buttons=[]
    for label,fn in operations:
        b=ttk.Button(tools,text=label,command=fn);buttons.append(b);app.action_widgets.append(b)
    app.tool_buttons=buttons
    def flow(event):
        available=max(500,event.width);x=0;row=0;col=0
        for b in buttons:
            width=b.winfo_reqwidth()+4
            if x+width>available:row+=1;col=0;x=0
            b.grid(row=row,column=col,padx=2,pady=1,sticky='w');x+=width;col+=1
    tools.bind('<Configure>',flow)
    app.preview_text=tk.StringVar(value='');app.batch=tk.StringVar(value='1')
    bar=ttk.Frame(lower,padding=(6,2));bar.pack(fill='x')
    ttk.Label(bar,text='逐口记录　批次').pack(side='left');entry=ttk.Entry(bar,textvariable=app.batch,width=6);entry.pack(side='left');app.edit_widgets.append((entry,'normal'))
    for label,fn in [('查询',app.query_batch),('修改选中口',app.edit_selected),('删除选中记录',app.delete_selected),('全选当前批次',app.select_all),('撤销最近N口',app.undo_recent),('长期总览',app.overview)]:
        b=ttk.Button(bar,text=label,command=fn);b.pack(side='left',padx=2);app.action_widgets.append(b)
    table=ttk.Frame(lower);table.pack(fill='both',expand=True,padx=6,pady=2)
    columns=('count','result','bet','profit','round','round_diff','round_profit','history_profit','funds','end')
    labels=('全局口数','庄闲','注额','本口盈亏','回合号','回合差','回合真实盈亏','累计真实盈亏','真实总资金','结算类型')
    app.tree=ttk.Treeview(table,columns=columns,show='headings',height=26,selectmode='extended',style='Records.Treeview')
    for key,label in zip(columns,labels):
        app.tree.heading(key,text=label);app.tree.column(key,width=110 if key!='result' else 55,minwidth=55,anchor='center' if key in ('result','end') else 'e',stretch=True)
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
    root.after(150,lambda:panes.sashpos(0,max(225,int(panes.winfo_height()/3),core.winfo_reqheight()+12)))
    from desktop_app import boot
    app.submit(lambda:boot(directory),app.started,'正在检查数据库与安全升级……')

