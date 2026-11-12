"""Optional v60 six-pattern indicator, sharing the original B/P ledger."""
from six_model_60 import validate_stakes

class SixModelUI:
    def __init__(self, app, core):
        tk,ttk = app.tk, app.ttk
        self.app=app
        # A stable compact entry in the grey panel, with no stale signal text.
        # Model inactive/no signal: signal label is completely ungridded.
        self.text=tk.StringVar(value="")
        self.frame=ttk.Frame(core)
        self.frame.grid(row=3,column=0,sticky="ew",pady=(0,1))
        self.frame.columnconfigure(1,weight=1)
        ttk.Label(self.frame,text="三珠路下注",font=("Microsoft YaHei",9,"bold")).grid(
            row=0,column=0,sticky="w",padx=(2,5))
        self.inline=ttk.Label(self.frame,textvariable=self.text,foreground="#c01732",
                              font=("Microsoft YaHei",12,"bold"),anchor="center")
        self.inline.grid(row=0,column=1,sticky="ew")
        self.inline.grid_remove()
        ttk.Button(self.frame,text="三档注码",command=self.settings,width=8).grid(
            row=0,column=2,sticky="e",padx=(5,2))
        self.popup=tk.Toplevel(app.root)
        self.popup.withdraw()
        self.popup.title("三珠路下注 · 六种模型")
        self.popup.resizable(False,False)
        self.popup.transient(app.root)
        self.popup.protocol("WM_DELETE_WINDOW",self.popup.withdraw)
        panel=ttk.Frame(self.popup,padding=14)
        panel.pack()
        ttk.Label(panel,text="六种模型 · 下一注",font=("Microsoft YaHei",12,"bold")).pack()
        self.big=tk.StringVar()
        self.detail=tk.StringVar()
        ttk.Label(panel,textvariable=self.big,foreground="#bf1c36",font=("Microsoft YaHei",23,"bold")).pack(pady=8)
        ttk.Label(panel,textvariable=self.detail).pack()
        ttk.Button(panel,text="收起",command=self.popup.withdraw).pack(pady=8)
        self.last_key=None
        self.stakes=("10","20","40")
        self.model_filling=False
        self.before_model_bet=None
        self.last_applied_bet=None

    def settings(self):
        tk,ttk=self.app.tk,self.app.ttk
        w=tk.Toplevel(self.app.root)
        w.title("三珠路下注：三档注码")
        w.transient(self.app.root)
        w.resizable(False,False)
        panel=ttk.Frame(w,padding=14)
        panel.pack()
        vars=[]
        for i,amount in enumerate(self.stakes):
            ttk.Label(panel,text="第{}档".format(i+1)).grid(row=i,column=0,padx=5,pady=4)
            v=tk.StringVar(value=amount)
            ttk.Entry(panel,textvariable=v,width=12).grid(row=i,column=1,pady=4)
            vars.append(v)
        ttk.Label(panel,text="暂停或空过不会重置注码。").grid(row=3,column=0,columnspan=2,pady=5)
        def save():
            try:values=validate_stakes([v.get() for v in vars])
            except ValueError as exc:
                self.app.messagebox.showerror("注码无效",str(exc),parent=w)
                return
            if not self.app.controller:return
            ok=self.app.submit(lambda:self.app.controller.set_six_model_stakes(values),
                               self.app.render,"正在保存三珠路注码……")
            if ok:w.destroy()
        ttk.Button(panel,text="保存三档注码",command=save).grid(row=4,column=0,columnspan=2,pady=6)
        w.grab_set()

    def _sync_original_bet(self,state):
        """Reuses the original edition-59 stake entry; no parallel money writes.

        In one/two-banker model mode, non-signal hands are recorded with 0 stake.
        On a confirmed pattern, only the existing stake field is auto-filled.
        The previous ordinary stake returns after the model pauses.
        """
        app=self.app
        enabled=bool(state and state["active"])
        if enabled:
            if not self.model_filling:
                self.before_model_bet=(app.bet.get(),app.direction.get())
                self.model_filling=True
            target=str(state["stake"]) if state["pattern"] else "0"
            app.bet.set(target)
            app.direction.set("庄")
            self.last_applied_bet=target
        elif self.model_filling:
            if self.before_model_bet is not None and app.bet.get()==self.last_applied_bet:
                app.bet.set(self.before_model_bet[0])
                app.direction.set(self.before_model_bet[1])
            self.before_model_bet=None
            self.last_applied_bet=None
            self.model_filling=False

    def update(self,state):
        self._sync_original_bet(state)
        if state is not None:
            self.stakes=tuple(state["stakes"])
        # Absolutely NO visible stale stake when paused, waiting or unmatched.
        if not state or not state["active"] or not state["pattern"]:
            self.text.set("")
            self.inline.grid_remove()
            self.popup.withdraw()
            self.last_key=None
            return
        pattern,stake=state["pattern"],state["stake"]
        direction=state["direction"]
        self.text.set("下{}  ${}".format(direction,stake))
        self.inline.grid()
        self.big.set("下{}  ${}".format(direction,stake))
        self.detail.set("固定三珠 {} · 下一有效口第{}口 · 第{}档".format(
            pattern,state["next_count"],state["tier_index"]+1))
        key=(state["count"],pattern,direction,stake)
        if key!=self.last_key:
            self.popup.deiconify()
            self.popup.lift()
        self.last_key=key
