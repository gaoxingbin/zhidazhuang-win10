"""B144 display-only small-round popup; never edits a wager or ledger."""
from asset_stats_ui_148 import AssetStatsPanel
import re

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
        ttk.Label(panel,text='小回合资产',font=self.heading_font).grid(row=0,column=0,columnspan=2,sticky='w',pady=(0,6))
        self.status=tk.StringVar(value='未启动：点击重启')
        ttk.Label(panel,textvariable=self.status,font=self.stats_font).grid(row=1,column=0,columnspan=2,sticky='w')
        self.stats=AssetStatsPanel(app,panel)
        for label in self.stats.frame.winfo_children():
            label.configure(font=self.stats_font)
            label.grid_configure(pady=3)
        self.stats.frame.grid(row=2,column=0,columnspan=2,sticky='ew',pady=(6,0))
        self.commission_text=tk.StringVar(value='抽水：0口｜$0.00｜口均$0.00')
        ttk.Label(panel,textvariable=self.commission_text,font=self.stats_font,
                  foreground='#374151',wraplength=320).grid(row=3,column=0,columnspan=2,sticky='ew',pady=(8,0))
        self.fields=self.stats.fields
        panel.columnconfigure(1,weight=1)

    def fit_controls(self,width):
        # Still bigger than the original 6–8pt Fold buttons at compact sizes.
        self.control_font.configure(size=10 if width<500 else 12)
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
            app.notice.set('小回合已重启；当前回合及资金账本不变。')
        app.submit(app.controller.restart_small_round,done,'正在重启小回合……')

    def render_commission(self, stats):
        from commission_stats_164 import session_display
        if not stats or stats.get('error'):
            self.commission_text.set('抽水统计暂不可用')
            return
        v=session_display(stats)
        self.commission_text.set(f"抽水：{v['count']}口｜${v['amount']}｜口均${v['average']}")

    def render(self, view):
        if not view:return
        self.status.set(view['status'])
        self.stats.render(view)
