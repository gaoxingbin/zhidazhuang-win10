"""B144 display-only small-round popup; never edits a wager or ledger."""
from decimal import Decimal
import re

class SmallRoundUI:
    def __init__(self, app, parent):
        self.app=app
        tk,ttk=app.tk,app.ttk
        self.button=ttk.Button(parent,text='小回合 ▸',style='Fold.TButton',command=self.toggle)
        self.button.pack(side='left',padx=2)
        # B146: this reminder belongs only to the UI and has no ledger binding.
        self.profit_target=tk.StringVar(value='')
        self.profit_target_label=ttk.Label(parent,text='目标')
        self.profit_target_label.pack(side='left',padx=(2,0))
        self.profit_target_entry=tk.Entry(
            parent,textvariable=self.profit_target,width=6,justify='center',
            bg='#ffffff',fg='#111111',relief='solid',bd=1,
            font=app.ui_fonts['core_value'],validate='key',
            validatecommand=(app.root.register(self.valid_profit_target),'%P'))
        self.profit_target_entry.pack(side='left',padx=2)
        self.restart_button=ttk.Button(parent,text='重启',style='Fold.TButton',command=self.restart)
        self.restart_button.pack(side='left',padx=2)
        app.action_widgets.append(self.restart_button)
        self.window=tk.Toplevel(app.root)
        self.window.withdraw();self.window.title('小回合｜独立局部统计')
        self.window.transient(app.root)
        self.window.protocol('WM_DELETE_WINDOW',self.hide)
        panel=ttk.Frame(self.window,padding=12);panel.pack(fill='both',expand=True)
        self.status=tk.StringVar(value='未启动：点击重启')
        ttk.Label(panel,textvariable=self.status).grid(row=0,column=0,columnspan=2,sticky='w')
        fields=(('启动真实账户资产','initial'),('当前真实账户资产','account_assets'),
                ('有效口数','hands'),('庄 / 闲','bp'),('庄率 / 闲率','bp_rate'),
                ('实际赢 / 输口数','wl'),('零盈亏口数','zero'),
                ('实际胜率 / 负率','wl_rate'),('累计赢款','gained'),('累计输款','lost'),
                ('实际净盈亏','net'),('平均净输 / 有效口','avg_net_loss'),
                ('平均输款 / 输口','avg_losing_hand'))
        self.fields={}
        for index,(label,key) in enumerate(fields,1):
            var=tk.StringVar(value='0');self.fields[key]=var
            ttk.Label(panel,text=label).grid(row=index,column=0,sticky='w',padx=(0,18),pady=2)
            ttk.Label(panel,textvariable=var,font=app.ui_fonts['core_value']).grid(row=index,column=1,sticky='e',pady=2)
        panel.columnconfigure(1,weight=1)
        ttk.Label(panel,text='仅统计BP区已结算记录；零金额不计实际胜负率。').grid(row=len(fields)+1,column=0,columnspan=2,sticky='w',pady=(8,0))

    @staticmethod
    def valid_profit_target(value):
        return re.fullmatch(r'[0-9]*(?:\.[0-9]*)?',value) is not None

    def hide(self):
        self.window.withdraw();self.button.configure(text='小回合 ▸')

    def toggle(self):
        if self.window.state()=='withdrawn':
            self.window.deiconify();self.window.lift();self.button.configure(text='小回合 ▾')
        else:self.hide()

    def restart(self):
        app=self.app
        if app.busy or not app.controller:return
        def done(value):
            self.render(value)
            app.notice.set('小回合已重启；当前回合及资金账本不变。')
        app.submit(app.controller.restart_small_round,done,'正在重启小回合……')

    def render(self, view):
        if not view:return
        self.status.set(view['status'])
        def number(key):return format(Decimal(str(view.get(key,0))),'.2f')
        def rate(key):return number(key)+'%'
        values=dict(hands=view['hands'],zero=view['zero'],
            bp=str(view['banker'])+' / '+str(view['player']),
            wl=str(view['wins'])+' / '+str(view['losses']),
            bp_rate=rate('banker_rate')+' / '+rate('player_rate'),
            wl_rate=rate('win_rate')+' / '+rate('loss_rate'))
        for key,var in self.fields.items():
            var.set(str(values[key]) if key in values else number(key) if key in view else '—')
