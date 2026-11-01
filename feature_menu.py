"""One numbered feature menu shared by the Banker and Player editions."""
FEATURES = [
    ('虚拟与预盈','goal','预盈设置'),
    ('虚拟与预盈','distribution','虚拟预增分布'),
    ('虚拟与预盈','virtual','虚拟追加管理'),
    ('虚拟与预盈','zero','全部虚拟追加归零'),
    ('虚拟与预盈','reset','重新做盘（仅虚拟）'),
    ('即时回合','next_round','下一口重开回合'),
    ('即时回合','tie','和局（不计口）'),
    ('即时计算','average','加权平均输'),
    ('即时计算','dynamic','动态下注（13档）'),
    ('即时计算','tiers','四档注码区间与保存'),
    ('即时计算','preview','下一口输赢预览'),
    ('真实资金','cash','资金存取'),
    ('真实资金','initial','初始资金'),
    ('回合与历史统计','statistics','当前及历史统计'),
    ('回合与历史统计','interval','区间真实盈亏查询'),
    ('回合与历史统计','capital','最大动用资产与资金回合'),
    ('回合与历史统计','returns','庄闲回归峰值与口数'),
    ('回合与历史统计','clock','回合计时与小时换算'),
    ('回合与历史统计','wage','时薪统计与口速设置'),
    ('回合与历史统计','rounds','历史回合'),
    ('回合与历史统计','overview','历史总览'),
    ('回合与历史统计','turnover','日期流水统计'),
    ('回合与历史统计','charts','资金及统计曲线'),
    ('历史记录维护','correct','按口号更正历史'),
    ('历史记录维护','edit','修改选中记录'),
    ('历史记录维护','delete','删除选中记录'),
    ('历史记录维护','undo','撤销最近N口'),
    ('数据管理','import_auto','自动导入旧版'),
    ('数据管理','import_file','选择文件导入'),
    ('数据管理','export','导出历史'),
    ('数据管理','backup','完整导出／备份'),
    ('数据管理','restore','恢复备份'),
    ('数据管理','check','自动自检'),
    ('数据管理','retry','重试备份'),
]


class FeatureMenu:
    def __init__(self,app,header):
        self.app=app;tk=app.tk;ttk=app.ttk
        self.popup=tk.Toplevel(app.root);self.popup.withdraw();self.popup.title('更多功能')
        self.popup.transient(app.root);self.popup.minsize(430,360)
        app.tools_popup=self.popup
        top=ttk.Frame(self.popup,padding=8);top.pack(fill='x')
        ttk.Label(top,text='更多功能',font=('Microsoft YaHei',12,'bold')).pack(side='left')
        ttk.Button(top,text='关闭',command=self.popup.withdraw).pack(side='right')
        area=ttk.Frame(self.popup);area.pack(fill='both',expand=True)
        self.canvas=tk.Canvas(area,highlightthickness=0)
        scroll=ttk.Scrollbar(area,orient='vertical',command=self.canvas.yview)
        scroll.pack(side='right',fill='y');self.canvas.pack(side='left',fill='both',expand=True)
        self.canvas.configure(yscrollcommand=scroll.set)
        self.body=ttk.Frame(self.canvas,padding=8)
        item=self.canvas.create_window((0,0),window=self.body,anchor='nw')
        self.body.columnconfigure(0,weight=1)
        self.body.bind('<Configure>',lambda e:self.canvas.configure(scrollregion=self.canvas.bbox('all')))
        self.canvas.bind('<Configure>',lambda e:self.canvas.itemconfigure(item,width=e.width))
        def wheel(event):
            self.canvas.yview_scroll(-1 if event.delta>0 else 1,'units');return 'break'
        self.popup.bind('<MouseWheel>',wheel)
        self.buttons={};self.values={};group=None;row=0
        for number,(category,key,label) in enumerate(FEATURES,1):
            if category!=group:
                ttk.Label(self.body,text=category,font=('Microsoft YaHei',11,'bold'),foreground='#68421c').grid(row=row,column=0,sticky='w',pady=(10,3))
                row+=1;group=category
            frame=ttk.Frame(self.body);frame.grid(row=row,column=0,sticky='ew',pady=2);frame.columnconfigure(0,weight=1)
            text=str(number)+'. '+label
            if key=='next_round':
                button=ttk.Checkbutton(frame,text=text,variable=app.manual)
                app.edit_widgets.append((button,'normal'))
            else:
                button=ttk.Button(frame,text=text,command=lambda k=key:self.invoke(k))
                app.action_widgets.append(button)
            button.grid(row=0,column=0,sticky='ew');self.buttons[key]=button
            if key in ('goal','distribution','virtual','zero','average','dynamic','preview'):
                value=tk.StringVar();self.values[key]=value
                ttk.Label(frame,textvariable=value,wraplength=520,foreground='#555555').grid(row=1,column=0,sticky='w',padx=12)
            row+=1
        app.tool_buttons=list(self.buttons.values())
        app.menu_entries=[(i+1,key,label) for i,(_,key,label) in enumerate(FEATURES)]
        self.popup.protocol('WM_DELETE_WINDOW',self.popup.withdraw)
        ttk.Button(header,text='更多功能 ▾',command=self.toggle).pack(side='right',padx=2)

    def show(self):
        a=self.app;w=min(620,max(430,a.root.winfo_screenwidth()-80));h=min(760,max(360,a.root.winfo_screenheight()-100))
        self.popup.geometry(f'{w}x{h}+{max(0,a.root.winfo_rootx()-w)}+{max(0,a.root.winfo_rooty()+30)}')
        self.popup.deiconify();self.popup.lift()
        if hasattr(a,'view'):self.render(a.view)

    def toggle(self):
        if self.popup.state()=='withdrawn':self.show()
        else:self.popup.withdraw()

    def render(self,view):
        m=view['modification'];v=view['virtual']
        self.values['goal'].set('当前 '+m['settings']['current.goal']+'；历史 '+m['settings']['history.goal'])
        self.values['distribution'].set('下风5／10／15／20口的自动预增分布')
        self.values['virtual'].set('新增、修改、撤销选中追加；含逐笔历史查询')
        self.values['zero'].set('本回合手动追加 '+str(v.get('manual_target','0'))+'；自动预增由预盈规则决定')
        self.values['average'].set('当前 '+m['current']['average']+'；历史 '+m['history']['average'])
        self.values['dynamic'].set('当前 '+(' / '.join(map(str,m['current']['dynamic'][:3])) or '—'))
        self.values['preview'].set('赢 '+self.app.preview_totals['win'].get()+'；输 '+self.app.preview_totals['loss'].get())

    def invoke(self,key):
        a=self.app
        if not a.controller or a.busy:return
        self.popup.withdraw()
        sections={'distribution':'预盈分布','average':'加权平均输','dynamic':'动态下注13档',
                  'interval':'区间查询','capital':'资金回合历史','returns':'庄闲回归（峰值倒序）','wage':'时薪阶段'}
        if key in sections:return a.modification_ui.open_details(sections[key])
        handlers={'goal':self.goal_dialog,'virtual':a.virtual_history,'zero':a.zero_virtual_total,
                  'reset':a.reset_virtual,'tie':lambda:a.record('T'),'tiers':self.tiers_dialog,
                  'preview':self.preview_dialog,'cash':a.cash,'initial':a.initial,
                  'statistics':self.show_history,'clock':self.show_clock,'rounds':a.rounds,
                  'overview':a.overview,'turnover':a.turnover,'charts':a.graph,
                  'correct':a.correct_history,'edit':a.edit_selected,'delete':a.delete_selected,
                  'undo':a.undo_recent,'import_auto':a.import_complete,'import_file':lambda:a.import_complete(True),
                  'export':a.export,'backup':a.backup,'restore':a.restore_backup,'check':a.check,'retry':a.retry}
        handlers[key]()

    def show_history(self):
        a=self.app
        if a.history_popup.state()=='withdrawn':a.toggle_history()
        else:a.history_popup.lift()

    def show_clock(self):
        ui=self.app.modification_ui
        if not ui.clock_open:ui.toggle_clock()
        self.app.top_scroll.yview_moveto(1)

    def goal_dialog(self):
        a=self.app;w=a.tk.Toplevel(a.root);w.title('预盈设置');w.transient(a.root)
        variables={}
        for row,(side,label) in enumerate((('current','当前回合预盈'),('history','历史累计预盈'))):
            a.ttk.Label(w,text=label).grid(row=row,column=0,padx=12,pady=8)
            value=a.tk.StringVar(value=a.view['modification']['settings'][side+'.goal']);variables[side]=value
            a.ttk.Entry(w,textvariable=value,width=18).grid(row=row,column=1,padx=12,pady=8)
        def save():
            from core.modification_one import positive
            try:values={side:str(positive(var.get())) for side,var in variables.items()}
            except ValueError as e:a.messagebox.showerror('预盈无效',str(e),parent=w);return
            def task():
                for side,value in values.items():a.controller.modification.set(side+'.goal',value)
                return a.controller.snapshot()
            def done(view):a.render(view);w.destroy()
            a.submit(task,done,'正在保存预盈并重算……')
        a.ttk.Button(w,text='保存并重算',command=save).grid(row=2,column=0,columnspan=2,pady=10)

    def tiers_dialog(self):
        a=self.app;w=a.tk.Toplevel(a.root);w.title('四档注码区间');w.transient(a.root)
        variables={}
        for row,(side,label) in enumerate((('current','当前回合'),('history','历史累计'))):
            a.ttk.Label(w,text=label).grid(row=row,column=0,padx=10,pady=8)
            variables[side]=[a.tk.StringVar(value=v) for v in a.view['tiers'][side]]
            for column,v in enumerate(variables[side],1):a.ttk.Entry(w,textvariable=v,width=8).grid(row=row,column=column,padx=3)
        def save():
            from app_controller import amount
            try:values={side:[str(amount(v.get())) for v in items] for side,items in variables.items()}
            except ValueError as e:a.messagebox.showerror('注码无效',str(e),parent=w);return
            def done(view):a.render(view);w.destroy()
            a.submit(lambda:a.controller.set_tiers(values['current'],values['history']),done,'正在保存独立四档注码……')
        a.ttk.Button(w,text='保存注码',command=save).grid(row=2,column=0,columnspan=5,pady=10)

    def preview_dialog(self):
        a=self.app;w=a.tk.Toplevel(a.root);w.title('下一口输赢预览');w.transient(a.root)
        a.ttk.Label(w,text='下一口金额').grid(row=0,column=0,padx=10,pady=8)
        a.ttk.Entry(w,textvariable=a.bet,width=12).grid(row=0,column=1,padx=10,pady=8)
        for row,kind in enumerate(('win','loss'),1):
            a.ttk.Label(w,text='假如赢' if kind=='win' else '假如输').grid(row=row,column=0,padx=10,pady=5)
            a.ttk.Label(w,textvariable=a.preview_totals[kind]).grid(row=row,column=1,padx=10)
            a.ttk.Label(w,text='平均').grid(row=row,column=2,padx=5)
            a.ttk.Label(w,textvariable=a.preview_averages[kind]).grid(row=row,column=3,padx=10)
            a.ttk.Label(w,text='历史').grid(row=row,column=4,padx=5)
            a.ttk.Label(w,textvariable=a.history_totals[kind]).grid(row=row,column=5,padx=10)
            a.ttk.Label(w,textvariable=a.history_averages[kind]).grid(row=row,column=6,padx=10)
        a.ttk.Label(w,text='预览不记入真实账户。').grid(row=3,column=0,columnspan=7,pady=8)
