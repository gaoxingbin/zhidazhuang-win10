"""Optional v60 six-pattern indicator, sharing the original B/P ledger."""
from six_model_60 import validate_stakes

class SixModelUI:
    def __init__(self, app, core):
        tk,ttk = app.tk, app.ttk
        self.app=app
        self.text=tk.StringVar(value="三珠路下注：等待读取原账本")
        self.frame=ttk.Frame(core)
        self.frame.grid(row=3,column=0,sticky="ew")
        self.frame.columnconfigure(0,weight=1)
        ttk.Label(self.frame,textvariable=self.text,font=("Microsoft YaHei",8,"bold")).grid(row=0,column=0,sticky="ew")
        ttk.Button(self.frame,text="设置三档",command=self.settings,width=9).grid(row=0,column=1)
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

    def update(self,state):
        if not state:
            self.text.set("三珠路下注：等待账本")
            self.popup.withdraw()
            return
        self.stakes=tuple(state["stakes"])
        if state["paused"]:
            self.text.set("三珠路下注：连续三庄，暂停；保留第{}档".format(state["tier_index"]+1))
            self.popup.withdraw()
            self.last_key=None
        elif not state["active"]:
            self.text.set("三珠路下注：等待单庄或双庄后启动")
            self.popup.withdraw()
            self.last_key=None
        elif not state["pattern"]:
            self.text.set("三珠路下注：等待六种图形；下一档 {}".format(self.stakes[state["tier_index"]]))
            self.popup.withdraw()
            self.last_key=None
        else:
            pattern,stake=state["pattern"],state["stake"]
            self.text.set("三珠路下注：{} → 押庄 {}".format(pattern,stake))
            self.big.set("押庄  {}".format(stake))
            self.detail.set("已完成图形 {}，下一有效口第{}口，第{}档".format(
                pattern,state["next_count"],state["tier_index"]+1))
            key=(state["count"],pattern,stake)
            if key!=self.last_key:
                self.popup.deiconify()
                self.popup.lift()
            self.last_key=key
