"""One organized 34-action More Functions menu for both 25-edition programs.

This is presentation/navigation only. The original 25 detailed reporting
components remain available unchanged and are folded below these buttons.
"""
FEATURES = [
 ('虚拟与预盈','goal','预盈设置'),
 ('虚拟与预盈','distribution','虚拟预增分布'),
 ('虚拟与预盈','virtual','虚拟追加管理'),
 ('虚拟与预盈','zero','全部虚拟追加归零'),
 ('虚拟与预盈','reset','重新做盘（仅虚拟）'),
 ('即时回合','next_round','下一口重开回合'),
 ('即时回合','tie','和局（不计口）'),
 ('即时计算','average','加权平均负'),
 ('即时计算','dynamic','动态下注（注码／金额）'),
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
 ('数据管理','retry','重试备份')
]
assert len(FEATURES)==34 and len({key for _,key,_ in FEATURES})==34

class UnifiedFeatureMenu:
    def __init__(self,app,parent):
        self.app=app
        ttk=app.ttk
        parent.columnconfigure(0,weight=1)
        ttk.Label(parent,text='更多功能：34项分类操作',font=('Microsoft YaHei',12,'bold')).grid(row=0,column=0,sticky='w',pady=(2,8))
        ttk.Label(parent,text='有效口数、注码和时薪，以及原25条全部统计，都保留在同一窗口内。',wraplength=700).grid(row=1,column=0,sticky='w',pady=(0,8))
        ttk.Label(parent,textvariable=app.virtual_asset_reference,foreground='#5d6472').grid(row=2,column=0,sticky='w',pady=(0,4))
        self.buttons={};group=None;row=3
        for index,(category,key,label) in enumerate(FEATURES,1):
            if category!=group:
                ttk.Label(parent,text=category,font=('Microsoft YaHei',10,'bold'),foreground='#694720').grid(row=row,column=0,sticky='w',pady=(8,2))
                row+=1;group=category
            if key=='next_round':
                widget=ttk.Checkbutton(parent,text=f'{index:02d}. {label}',variable=app.manual)
                app.edit_widgets.append((widget,'normal'))
            else:
                widget=ttk.Button(parent,text=f'{index:02d}. {label}',command=lambda key=key:self.invoke(key))
                app.action_widgets.append(widget)
            widget.grid(row=row,column=0,sticky='ew',padx=4,pady=1)
            self.buttons[key]=widget;row+=1
        app.menu_entries=[(i+1,key,label) for i,(_,key,label) in enumerate(FEATURES)]

    def scroll_to_extra(self):
        a=self.app
        a.root.update_idletasks()
        bounds=a.more_canvas.bbox('all') or (0,0,0,1)
        total=max(1,bounds[3])
        a.more_canvas.yview_moveto(min(1,max(0,a.more_extra.winfo_y()/total)))

    def invoke(self,key):
        a=self.app
        if a.busy or not a.controller:return
        ui=a.modification_ui
        if key=='dynamic':a.stake_dynamic_ui.toggle();return
        if key in ('goal','distribution','average','interval','capital','wage'):
            ui.open_details()
            if key=='goal':ui.edit_side_goal()
            elif key=='wage':ui.wage_rate()
            return
        if key=='returns':ui.open_recovery();return
        if key=='tiers':self.scroll_to_extra();return
        if key=='clock':
            if not ui.clock_open:ui.toggle_clock()
            self.scroll_to_extra()
            return
        handlers={
            'virtual':a.virtual_history,
            'zero':a.zero_virtual_total,
            'reset':a.reset_virtual,
            'tie':lambda:a.record('T'),
            'preview':a.preview,
            'cash':a.cash,
            'initial':a.initial,
            'statistics':a.history_toggle.invoke,
            'rounds':a.rounds,
            'overview':a.overview,
            'turnover':a.turnover,
            'charts':a.graph,
            'correct':a.correct_history,
            'edit':a.edit_selected,
            'delete':a.delete_selected,
            'undo':a.undo_recent,
            'import_auto':a.import_complete,
            'import_file':lambda:a.import_complete(True),
            'export':a.export,
            'backup':a.backup,
            'restore':a.restore_backup,
            'check':a.check,
            'retry':a.retry
        }
        handlers[key]()
