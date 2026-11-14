"""81858-63: six-pattern signals with fixed-triple bead road in settings.

No duplicate recording system or secondary alert window. The main-screen stake box
stays visible but EMPTY whenever there is no completed, eligible three-hand signal.
"""
from six_model_61 import validate_stakes
from three_bead_road_ui_63 import ThreeBeadRoad


class SixModelUI:
    def __init__(self, app, core):
        tk, ttk = app.tk, app.ttk
        self.app = app
        self.text = tk.StringVar(value="")
        self.frame = ttk.Frame(core)
        self.frame.grid(row=3, column=0, sticky="ew", pady=(0, 1))
        self.frame.columnconfigure(3, weight=1)
        self.yellow_water = tk.StringVar(value="返水转出  $0")
        ttk.Label(self.frame, text="三珠路下注",
                  font=("Microsoft YaHei", 9, "bold")).grid(
                      row=0, column=0, sticky="w", padx=(2, 5))
        # Real fixed-size, bordered display. No signal -> blank (not last bet).
        self.inline = tk.Label(self.frame, textvariable=self.text,
                               bg="#ffffff", fg="#bd1935",
                               relief="solid", bd=1, anchor="center",
                               font=("Microsoft YaHei", 11, "bold"),
                               width=8, padx=2, pady=2)
        self.inline.grid(row=0, column=1, sticky="ew", padx=2)
        ttk.Button(self.frame, textvariable=self.yellow_water,
                   command=self.show_yellow_water).grid(
                      row=0, column=2, sticky="w", padx=(5, 2))
        ttk.Button(self.frame, text="设置注码", command=self.settings,
                   width=8).grid(row=0, column=4, sticky="e", padx=(5, 2))
        self.stakes = ("10", "20", "40")
        self.settings_window = None
        self.road = None

    def show_yellow_water(self):
        if not self.app.controller:
            return
        self.app.submit(
            lambda: list(self.app.controller.yellow_water_withdrawals()),
            self.show_yellow_water_rows,
            "正在读取返水转出……")

    def show_yellow_water_rows(self, rows):
        from decimal import Decimal
        window = self.app.tk.Toplevel(self.app.root)
        window.title("累计返水转出")
        window.transient(self.app.root)
        table = self.app.ttk.Treeview(window, columns=("event", "amount"), show="headings")
        table.heading("event", text="记录序号")
        table.heading("amount", text="转出金额")
        scroll = self.app.ttk.Scrollbar(window, orient="vertical", command=table.yview)
        table.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        table.pack(side="left", fill="both", expand=True)
        for event_id, value in rows:
            table.insert("", "end", values=(event_id, f"${-Decimal(str(value)):,.2f}"))

    def settings(self):
        tk, ttk = self.app.tk, self.app.ttk
        if self.settings_window is not None and self.settings_window.winfo_exists():
            self.settings_window.deiconify()
            self.settings_window.lift()
            return
        w = tk.Toplevel(self.app.root)
        self.settings_window = w
        w.title("设置注码 · 三珠路图")
        w.transient(self.app.root)
        w.geometry("860x415")
        w.minsize(720,335)
        w.resizable(True,True)
        panel = ttk.Frame(w, padding=(12,8,12,4))
        panel.pack(fill="x")
        inputs = []
        for i, amount in enumerate(self.stakes):
            ttk.Label(panel, text="第{}档".format(i+1)).grid(
                row=0, column=i*2, padx=(7,1), pady=4)
            var = tk.StringVar(value=amount)
            ttk.Entry(panel, textvariable=var, width=9,justify="center").grid(
                row=0, column=i*2+1,padx=(0,8),pady=4)
            inputs.append(var)
        def save():
            try:
                values = validate_stakes([v.get() for v in inputs])
            except ValueError as exc:
                self.app.messagebox.showerror("注码无效", str(exc), parent=w)
                return
            if self.app.controller:
                # Keep the graph open after saving, so later manual B/P input
                # refreshes the visible road without a second click.
                self.app.submit(
                    lambda: self.app.controller.set_six_model_stakes(values),
                    self.app.render,
                    "正在保存三珠路三档注码……")
        ttk.Button(panel, text="保存注码",command=save).grid(
            row=0,column=6,padx=(14,3))
        ttk.Label(panel,text="按主界面录入顺序，固定每列三口；红庄、蓝闲，和牌跳过。",
                  font=("Microsoft YaHei",9)).grid(
            row=1,column=0,columnspan=7,sticky="w",padx=7,pady=(0,3))
        # A read-only road in the HIDDEN stake editor, not on the main screen.
        self.road = ThreeBeadRoad(self.app,w)
        if hasattr(self.app,"view"):
            self.road.accept_live(self.app.view.get("three_bead_road"))
        ttk.Label(w,text="此图只读取当前主账本；删除／更正／导入／新录入均自动同步。可保持窗口打开继续记录。",
                  font=("Microsoft YaHei",8)).pack(anchor="w",padx=14,pady=(2,5))
        def hide():
            if self.road:
                self.road.closed()
            self.road=None
            self.settings_window=None
            w.destroy()
        w.protocol("WM_DELETE_WINDOW",hide)
        # Deliberately NO grab_set: the main B/P panel must remain clickable
        # while this settings window is open for live three-bead updates.

    def _sync_original_bet(self, state):
        if getattr(self, "disable_autofill_for_legacy_smoke", False):
            return
        from edition import DIRECTION
        has_signal = bool(state and state["active"] and state["pattern"])
        self.app.bet.set(str(state["stake"]) if has_signal else "0")
        self.app.direction.set("闲" if DIRECTION == "P" else "庄")

    def update(self, state, current=None, road=None, yellow_water_out="0"):
        from decimal import Decimal
        total = format(Decimal(yellow_water_out), ",.2f").rstrip("0").rstrip(".")
        self.yellow_water.set("返水转出  $" + total)
        self._sync_original_bet(state)
        if self.road is not None:
            self.road.accept_live(road)
        if state is not None:
            self.stakes = tuple(state["stakes"])
        # When paused, in an incomplete group, or pattern not in the six set,
        # nothing appears in the inline frame: never leak an old amount.
        if not state or not state["active"] or not state["pattern"]:
            self.text.set("")
            return
        stake, direction = state["stake"], state["direction"]
        self.inline.configure(fg="#bd1935" if direction == "庄" else "#1558bb")
        self.text.set("下{}  {}".format(direction, stake))
