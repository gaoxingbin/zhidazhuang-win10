"""81858-60: compact in-place six-pattern signal beside the original B/P controls.

No duplicate recording system or secondary alert window. The main-screen stake box
stays visible but EMPTY whenever there is no completed, eligible three-hand signal.
"""
from six_model_61 import validate_stakes


class SixModelUI:
    def __init__(self, app, core):
        tk, ttk = app.tk, app.ttk
        self.app = app
        self.text = tk.StringVar(value="")
        self.frame = ttk.Frame(core)
        self.frame.grid(row=3, column=0, sticky="ew", pady=(0, 1))
        self.frame.columnconfigure(1, weight=1)
        ttk.Label(self.frame, text="三珠路下注",
                  font=("Microsoft YaHei", 9, "bold")).grid(
                      row=0, column=0, sticky="w", padx=(2, 5))
        # Real fixed-size, bordered display. No signal -> blank (not last bet).
        self.inline = tk.Label(self.frame, textvariable=self.text,
                               bg="#ffffff", fg="#bd1935",
                               relief="solid", bd=1, anchor="center",
                               font=("Microsoft YaHei", 11, "bold"),
                               padx=7, pady=2)
        self.inline.grid(row=0, column=1, sticky="ew", padx=2)
        ttk.Button(self.frame, text="设置注码", command=self.settings,
                   width=8).grid(row=0, column=2, sticky="e", padx=(5, 2))
        self.stakes = ("10", "20", "40")
        self.model_filling = False
        self.before_model_bet = None
        self.last_applied_bet = None

    def settings(self):
        tk, ttk = self.app.tk, self.app.ttk
        w = tk.Toplevel(self.app.root)
        w.title("三珠路下注 · 设置三档金额")
        w.transient(self.app.root)
        w.resizable(False, False)
        panel = ttk.Frame(w, padding=14)
        panel.pack()
        inputs = []
        for i, amount in enumerate(self.stakes):
            ttk.Label(panel, text="第{}档".format(i+1)).grid(
                row=i, column=0, padx=5, pady=4)
            var = tk.StringVar(value=amount)
            ttk.Entry(panel, textvariable=var, width=12).grid(
                row=i, column=1, pady=4)
            inputs.append(var)
        ttk.Label(panel, text="无信号不下注；空过或连续三庄暂停，档位继续保留。").grid(
            row=3, column=0, columnspan=2, pady=6)
        def save():
            try:
                values = validate_stakes([v.get() for v in inputs])
            except ValueError as exc:
                self.app.messagebox.showerror("注码无效", str(exc), parent=w)
                return
            if not self.app.controller:
                return
            accepted = self.app.submit(
                lambda: self.app.controller.set_six_model_stakes(values),
                self.app.render,
                "正在保存三珠路三档注码……")
            if accepted:
                w.destroy()
        ttk.Button(panel, text="保存注码", command=save).grid(
            row=4, column=0, columnspan=2, pady=7)
        w.grab_set()

    def _sync_original_bet(self, state):
        if getattr(self, 'disable_autofill_for_legacy_smoke', False):
            return
        """In one-/two-banker mode, reuse 59's existing bet field for recording.

        This preview never writes a new cash event. The original field is auto
        populated only when the model is active. Without a signal it is 0.
        During >=3-bankers pause the original 59 input is restored.
        """
        app = self.app
        enabled = bool(state and state["active"])
        if enabled:
            if not self.model_filling:
                self.before_model_bet = (app.bet.get(), app.direction.get())
                self.model_filling = True
            target = str(state["stake"]) if state["pattern"] else "0"
            app.bet.set(target)
            app.direction.set(state["direction"] if state["pattern"] else "庄")
            self.last_applied_bet = target
        elif self.model_filling:
            if state and state.get("pause_reason") == "ppp_missed":
                # A failed last PPP wager must NOT leave its old amount sitting
                # in the 59-style recording field. Subsequent P outcomes are
                # history only until a new banker re-arms this model.
                app.bet.set("0")
                app.direction.set("庄")
            elif self.before_model_bet is not None and app.bet.get() == self.last_applied_bet:
                # The original 59 manual field returns when a 3B streak ends
                # the temporary model mode (as explicitly specified earlier).
                app.bet.set(self.before_model_bet[0])
                app.direction.set(self.before_model_bet[1])
            self.before_model_bet = None
            self.last_applied_bet = None
            self.model_filling = False

    def update(self, state):
        self._sync_original_bet(state)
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
