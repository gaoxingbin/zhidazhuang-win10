"""B144 display-only small-round popup; never edits a wager or ledger."""
from asset_stats_ui_148 import AssetStatsPanel
import re
from decimal import Decimal
import code_hole_169 as code_hole
from upgrade_ui_181 import CodeHolePreview

class SmallRoundUI:
    def __init__(self, app, parent, shared_window, panel):
        self.app=app
        tk,ttk=app.tk,app.ttk
        # Dedicated fonts: the dashboard fitting loop must not shrink these controls.
        from tkinter import font as tkfont
        self.control_font=tkfont.Font(root=app.root,family='Microsoft YaHei',size=12,weight='bold')
        style=ttk.Style(app.root)
        style.layout('SmallRound.TButton',[('Button.padding',{'sticky':'nswe','children':[('Button.label',{'sticky':'nswe'})]})])
        style.configure('SmallRound.TButton',font=self.control_font,padding=(2,1),borderwidth=0,relief='flat')
        self.button=ttk.Button(parent,text='小回合 ▸',style='SmallRound.TButton',command=self.toggle)
        self.button.pack(side='left',padx=(3,1))
        # B146: this reminder belongs only to the UI and has no ledger binding.
        self.profit_target=tk.StringVar(value='')
        self.profit_target_label=ttk.Label(parent,text='目标',font=self.control_font)
        self.profit_target_label.pack(side='left',padx=(2,0))
        self.profit_target_entry=tk.Entry(
            parent,textvariable=self.profit_target,width=6,justify='center',
            bg='#ffffff',fg='#111111',relief='solid',bd=1,
            font=self.control_font,validate='key',
            validatecommand=(app.root.register(self.valid_profit_target),'%P'))
        self.profit_target_entry.pack(side='left',padx=1)
        self.restart_button=ttk.Button(parent,text='重启',style='SmallRound.TButton',command=self.restart)
        self.restart_button.pack(side='left',padx=(1,3))
        app.action_widgets.append(self.restart_button)
        self.stats_font=tkfont.Font(root=app.root,family='Microsoft YaHei',size=13,weight='bold')
        self.heading_font=tkfont.Font(root=app.root,family='Microsoft YaHei',size=15,weight='bold')
        self.window=shared_window
        self.panel=panel
        ttk.Label(panel,text='小回合资产',font=self.heading_font).grid(row=0,column=0,columnspan=2,sticky='w',pady=(0,3))
        self.status=tk.StringVar(value='未启动：点击重启')
        # 208+: status on the left and 累计盈利 on the right of the same line,
        # so it is always visible without enlarging the window.
        status_row=ttk.Frame(panel)
        status_row.grid(row=1,column=0,columnspan=2,sticky='ew')
        status_row.columnconfigure(0,weight=1)
        ttk.Label(status_row,textvariable=self.status,font=self.stats_font).grid(row=0,column=0,sticky='w')
        cumulative = ttk.Frame(status_row)
        cumulative.grid(row=0,column=1,sticky='e')
        self.cumulative_profit = tk.StringVar(cumulative,value='0')
        ttk.Label(cumulative,text='累计盈利',font=self.stats_font).pack(side='left')
        ttk.Label(cumulative,textvariable=self.cumulative_profit,font=self.stats_font).pack(side='left',padx=6)
        clear = ttk.Button(cumulative,text='清空累计盈利',command=self.clear_cumulative_profit)
        clear.pack(side='left')
        app.action_widgets.append(clear)
        self.stats=AssetStatsPanel(app,panel,outcome_counts=True)
        for label in self.stats.frame.winfo_children():
            label.configure(font=self.stats_font)
            label.grid_configure(pady=1)
        self.stats.frame.grid(row=2,column=0,columnspan=2,sticky='ew',pady=(3,0))
        self.commission_text=tk.StringVar(value='抽水：0口｜$0.00｜口均$0.00')
        ttk.Label(panel,textvariable=self.commission_text,font=self.stats_font,
                  foreground='#374151',wraplength=320).grid(row=3,column=0,columnspan=2,sticky='ew',pady=(3,0))
        # B169: separate display-only statistic and preference; never app.bet.
        self._code_hole_view=None
        self._code_hole_directory=getattr(app,'entry_switch_directory',None)
        self.code_hole_base=tk.StringVar(value=code_hole.load(self._code_hole_directory))
        self.code_hole_text=tk.StringVar(value='—')
        self.code_hole_pair=tk.StringVar(value='— / —')
        row=ttk.Frame(panel)
        row.grid(row=5,column=0,columnspan=2,sticky='ew',pady=(3,0))
        # B170: fixed, identical field geometry and left-aligned captions.
        # The hidden details must not change the summary row's alignment.
        bg=style.lookup('TFrame','background') or '#d9d9d9'
        row.columnconfigure(2,weight=1)
        self.code_hole_button=tk.Button(row,text='码洞',font=self.stats_font,
            command=self.toggle_code_hole,anchor='w',relief='flat',overrelief='flat',
            bd=0,highlightthickness=0,padx=0,pady=0,bg=bg,activebackground=bg,
            cursor='hand2')
        self.code_hole_button.grid(row=0,column=0,sticky='w')
        box_options=dict(width=8,justify='center',bg='#ffffff',relief='solid',
                         bd=1,highlightthickness=0,font=self.stats_font)
        self.code_hole_label=tk.Entry(row,textvariable=self.code_hole_text,
            fg='#222222',readonlybackground='#ffffff',state='readonly',
            takefocus=False,**box_options)
        self.code_hole_label.grid(row=0,column=1,padx=(3,0),sticky='w')
        def click_value(event):
            self.toggle_code_hole()
            return 'break'
        self.code_hole_label.bind('<Button-1>',click_value)
        # Shown on the same line as 码洞 so it is visible without enlarging the window.
        self.average_code_hole_label=ttk.Label(row,text='平均码洞：—',font=self.stats_font)
        self.average_code_hole_label.grid(row=0,column=2,padx=(10,0),sticky='w')
        self.code_hole_detail=ttk.Frame(panel,padding=0)
        self.code_hole_detail.grid(row=4,column=0,columnspan=2,sticky='ew',pady=(2,0))
        self.code_hole_detail.columnconfigure(2,weight=1)
        self.code_hole_base_label=tk.Label(self.code_hole_detail,text='小回合基础码',
            font=self.stats_font,anchor='w',bg=bg,bd=0,highlightthickness=0,padx=0,pady=0)
        self.code_hole_base_label.grid(row=0,column=0,sticky='w')
        label_width=max(self.code_hole_button.winfo_reqwidth(),
                        self.code_hole_base_label.winfo_reqwidth())
        row.columnconfigure(0,minsize=label_width)
        self.code_hole_detail.columnconfigure(0,minsize=label_width)
        self.code_hole_entry=tk.Entry(self.code_hole_detail,textvariable=self.code_hole_base,
            validate='key',validatecommand=(app.root.register(code_hole.valid_edit),'%P'),
            **box_options)
        self.code_hole_entry.grid(row=0,column=1,padx=(3,0),sticky='w')
        self.code_hole_detail_text=tk.StringVar(value='—')
        self.code_hole_calculation=ttk.Label(panel,textvariable=self.code_hole_detail_text,
            justify='left',wraplength=300)
        self.code_hole_calculation.grid(row=6,column=0,columnspan=2,sticky='w')
        self.code_hole_calculation.grid_remove()
        self.code_hole_detail.grid_remove()
        self.code_hole_preview = CodeHolePreview(app, panel)
        self.code_hole_preview.frame.grid(row=7, column=0, columnspan=2, sticky='w', pady=(2, 0))
        for child in self.code_hole_preview.frame.winfo_children():
            try:child.configure(font=('Microsoft YaHei',12,'bold'))
            except tk.TclError:pass
        self.code_hole_expanded=False
        self.code_hole_base.trace_add('write',self._edit_code_hole)
        self.fields=self.stats.fields
        panel.columnconfigure(1,weight=1)

    def fit_controls(self,width):
        # Still bigger than the original 6–8pt Fold buttons at compact sizes.
        self.control_font.configure(size=8 if width<500 else 10)
        self.profit_target_entry.configure(width=4 if width<500 else 6)

    @staticmethod
    def valid_profit_target(value):
        return re.fullmatch(r'[0-9]*(?:\.[0-9]*)?',value) is not None

    def hide(self):
        self.app.hide_current_assets()

    def toggle(self):
        self.app.toggle_current_assets()

    def restart(self):
        app=self.app
        if app.busy or not app.controller:return
        def done(value):
            self.render(value)
            organizer = getattr(app, 'pnl_organizer', None)
            if organizer is not None and value.get('active'):
                organizer.mark_round(value['start_count'])
            app.notice.set('小回合已重启；当前回合及资金账本不变。')
        app.submit(app.controller.restart_small_round,done,'正在重启小回合……')

    def clear_cumulative_profit(self):
        app = self.app
        if not app.controller or app.busy:
            return
        app.submit(app.controller.clear_small_round_cumulative_profit,
                   self.cumulative_profit.set,'正在清空累计盈利……')

    def render_commission(self, stats):
        from commission_stats_164 import session_display
        if not stats or stats.get('error'):
            self.commission_text.set('抽水统计暂不可用')
            return
        v=session_display(stats)
        self.commission_text.set(f"抽水：{v['count']}口｜${v['amount']}｜口均${v['average']}")

    def toggle_code_hole(self):
        self.code_hole_expanded=not self.code_hole_expanded
        if self.code_hole_expanded:
            self.code_hole_detail.grid()
            self.code_hole_calculation.grid()
        else:
            self.code_hole_detail.grid_remove()
            self.code_hole_calculation.grid_remove()

    def _edit_code_hole(self,*_):
        raw=self.code_hole_base.get()
        try:
            code_hole.save(self._code_hole_directory,raw)
        except OSError:
            pass
        self._render_code_hole()

    def _render_code_hole(self):
        value,color=code_hole.present(self._code_hole_view,self.code_hole_base.get())
        self.code_hole_text.set(value)
        self.code_hole_label.configure(fg=color)
        average, average_color = code_hole.average_present(self._code_hole_view,self.code_hole_base.get())
        self.average_code_hole_label.configure(text='平均码洞：'+average,foreground=average_color)
        self.code_hole_pair.set(value+' / '+average)
        p=code_hole.projection(self._code_hole_view,self.code_hole_base.get())
        if p is None:
            detail='小回合未启动或数据不可用'
        elif p['net_losses']<=0:
            detail=(f"盈亏口数：{-p['net_losses']}｜实际盈亏：{p['net']:f}\n"
                    f"码洞：{value}")
        elif p['theoretical'] is None:
            detail='请输入基础码'
        else:
            detail=(f"净输口数：{p['net_losses']}｜实际盈亏：{p['net']:f}\n"
                    f"理论亏损：{p['theoretical']:f}｜码洞：{value}")
        self.code_hole_detail_text.set(detail)
        view = self._code_hole_view
        self.code_hole_preview.render(view if view and view.get('active') else None, self.code_hole_base.get())

    def render(self, view):
        if not view:return
        self.status.set(view['status'])
        self.cumulative_profit.set(format(Decimal(view.get('cumulative_profit', '0')), '.2f'))
        self.stats.render(view)
        self._code_hole_view=view
        self._render_code_hole()
