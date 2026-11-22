"""81858-63: six-pattern signals with fixed-triple bead road in settings.

No duplicate recording system or secondary alert window. The main-screen stake box
stays visible but EMPTY whenever there is no completed, eligible three-hand signal.
"""
from six_model_61 import validate_stakes
from three_bead_road_ui_63 import ThreeBeadRoad


def format_four_entry_source(state):
    """Read-only explanation of the currently suggested shared wager.

    Multiple simultaneous four-style triggers are displayed together, but
    still correspond to just one shared stake. Never infer a source from the
    previous settled bet or from the independent graph-model display.
    """
    if not state or not state.get("active") or not state.get("pattern"):
        return ""
    models = tuple(state.get("models") or ())
    stake = state.get("stake", "")
    if not models or stake in (None, ""):
        return ""
    return " / ".join(models) + " " + str(stake)


class SixModelUI:
    def __init__(self, app, core):
        tk, ttk = app.tk, app.ttk
        self.app = app
        self.text = tk.StringVar(value="")
        self.compact_amount = tk.StringVar(value="")  # Display-only numeric stake
        self.compact_source = tk.StringVar(value="")  # Display-only current four-entry source
        self.frame = ttk.Frame(core)
        self.frame.grid(row=3, column=0, sticky="ew", pady=(0, 1))
        self.frame.columnconfigure(2, weight=1)
        ttk.Label(self.frame, text="四式买点",
                  font=("Microsoft YaHei", 9, "bold")).grid(
                      row=0, column=0, sticky="w", padx=(2, 5))
        # Real fixed-size, bordered display. No signal -> blank (not last bet).
        self.inline = tk.Label(self.frame, textvariable=self.text,
                               bg="#ffffff", fg="#bd1935",
                               relief="solid", bd=1, anchor="center",
                               font=("Microsoft YaHei", 11, "bold"),
                               width=8, padx=2, pady=2)
        self.inline.grid(row=0, column=1, sticky="ew", padx=2)
        ttk.Button(self.frame, text="设置注码", command=self.settings,
                   width=8).grid(row=0, column=3, sticky="e", padx=(5, 2))
        self.stakes = ("10", "20", "40")
        self.settings_window = None
        self.road = None
        self.signal_label = None

    def attach_signal_label(self, parent):
        self.signal_label = self.app.tk.Label(
            parent, text="等待信号", anchor="center", background="#ffffff",
            foreground="#586474", relief="solid", borderwidth=1, padx=4, pady=1)
        self.signal_label.grid(row=0, column=1, padx=(3, 0))

    def settings(self):
        tk, ttk = self.app.tk, self.app.ttk
        if self.settings_window is not None and self.settings_window.winfo_exists():
            self.settings_window.deiconify()
            self.settings_window.lift()
            return
        w = tk.Toplevel(self.app.root)
        self.settings_window = w
        w.title("四式买点 · 设置注码 · 三珠路图")
        w.transient(self.app.root)
        w.geometry("860x415")
        w.minsize(720,335)
        w.resizable(True,True)
        panel = ttk.Frame(w, padding=(12,8,12,4))
        panel.pack(fill="x")
        ttk.Label(panel, textvariable=self.text, foreground="#bd1935").grid(
            row=2, column=0, columnspan=7, sticky="w", padx=7)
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
                    "正在保存四式买点共用注码……")
        ttk.Button(panel, text="保存注码",command=save).grid(
            row=0,column=6,padx=(14,3))
        ttk.Label(panel,text="注码可填1～3档，按已填顺序胜进；任一注输或最后一注赢，重回首档。三珠路图仍固定每列三口。",
                  font=("Microsoft YaHei",9)).grid(
            row=1,column=0,columnspan=7,sticky="w",padx=7,pady=(0,3))
        explanation = ttk.Frame(w, padding=(12,0,12,4))
        explanation.pack(fill="x")
        body = ttk.Frame(explanation)
        lines = (
            "单跳：闲闲、庄、闲、庄、闲后买下一口庄；只要庄闲交替，遇闲继续提示；两连庄或两连闲结束。",
            "打不同：单庄＋一组或多组至少两连庄建立参照（可跨越拍拍连）；随后单庄＋新庄，提示该新庄的第二口；每组一次。",
            "二加一：两个单庄＋至少两连庄建立参照；随后两个单庄＋新庄，买该新庄的第二口；每组一次。",
            "打不同、二加一的庄组间至少一口闲，数量不限；相同组合可重复，三个新模式自动切换。",
            "四式共用胜进注码：有买点按当前档，实际买庄赢则升档；任一注输或末档赢则归首档。无信号等待；同口多个信号只记一注。"
        )
        for line in lines:
            ttk.Label(body, text=line, wraplength=790, justify="left").pack(anchor="w", pady=1)
        def toggle_help():
            if body.winfo_manager():
                body.pack_forget()
                help_button.configure(text="▸ 买点与注码说明")
            else:
                body.pack(fill="x")
                help_button.configure(text="▾ 买点与注码说明")
        help_button = ttk.Button(explanation, text="▸ 买点与注码说明", command=toggle_help)
        help_button.pack(anchor="w")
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

    def update(self, state, current=None, road=None):
        self._sync_original_bet(state)
        if self.road is not None:
            self.road.accept_live(road)
        if state is not None:
            self.stakes = tuple(state["stakes"])
        # When paused, in an incomplete group, or pattern not in the six set,
        # nothing appears in the inline frame: never leak an old amount.
        if not state or not state["active"] or not state["pattern"]:
            self.text.set("")
            self.compact_amount.set("")
            self.compact_source.set("")
            if self.signal_label is not None:
                self.signal_label.configure(text="等待信号", foreground="#586474")
            return
        stake, direction = state["stake"], state["direction"]
        color = "#bd1935" if direction == "庄" else "#1558bb"
        if self.signal_label is not None:
            caption = "买入·庄" if direction == "庄" else "卖出·闲"
            tier = state["tier_index"] + 1
            self.signal_label.configure(text=f"{caption}｜{tier}档 {stake}", foreground=color)
        self.inline.configure(fg=color)
        self.text.set((" / ".join(state.get("models", [])) + "｜" if state.get("models") else "") + "下{}  {}".format(direction, stake))
        self.compact_amount.set(str(stake))
        self.compact_source.set(format_four_entry_source(state))
        if hasattr(self, "compact_amount_label"):
            self.compact_amount_label.configure(fg=color)
