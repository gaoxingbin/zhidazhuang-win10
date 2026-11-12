"""81858-62: six-pattern signals, automatic weighted-average fallback.

No duplicate recording system or secondary alert window. The main-screen stake box
stays visible but EMPTY whenever there is no completed, eligible three-hand signal.
"""
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation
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
        self.normal_default = None
        self.last_normal_autofill = None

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

    @staticmethod
    def _average_normal_stake(current):
        """59-compatible current-round weighted loss, rounded for the bet entry.

        This is the live projection BEFORE the next hand, not an old stake
        captured at the moment the three-pattern model was entered.
        """
        raw = current.get("average_exact") if current else None
        if raw is None or raw in ("", "—"):
            return None
        try:
            value = Decimal(str(raw))
        except (InvalidOperation, ValueError):
            return None
        if not value.is_finite() or value <= 0:
            return None
        rounded = value.quantize(Decimal("1"), rounding=ROUND_HALF_UP)
        return str(max(1, int(rounded)))

    def _sync_original_bet(self, state, current=None):
        """One shared record input. Only the active model replaces normal stakes.

        Paused by 3B or failed PPP, or before a model starts: recompute
        today's weighted average on EVERY ledger update; never reuse the
        frozen pre-model 15 or the special 'no-signal' zero amount.
        """
        if getattr(self, "disable_autofill_for_legacy_smoke", False):
            return
        app = self.app
        model_active = bool(state and state["active"])
        average_amount = self._average_normal_stake(current)
        if not model_active:
            if average_amount is None:
                # No weighted-average loss yet: preserve the user's initial
                # normal stake instead of forcing an arbitrary $150.
                raw = app.bet.get().strip()
                if not self.model_filling and raw != self.last_normal_autofill:
                    try:
                        if Decimal(raw) > 0:
                            self.normal_default = raw
                    except (InvalidOperation, ValueError):
                        pass
                if self.normal_default is None:
                    self.normal_default = self.before_model_bet[0] if self.before_model_bet else "15"
                target = self.normal_default
            else:
                target = average_amount
            app.bet.set(target)
            app.direction.set("庄")
            self.last_normal_autofill = target
            self.model_filling = False
            self.before_model_bet = None
            self.last_applied_bet = None
            return

        if not self.model_filling:
            self.before_model_bet = (app.bet.get(), app.direction.get())
            # Preserve the latest user-set base before the model takes over.
            if self.normal_default is None:
                self.normal_default = app.bet.get() or "15"
        self.model_filling = True
        target = str(state["stake"]) if state["pattern"] else "0"
        app.bet.set(target)
        app.direction.set(state["direction"] if state["pattern"] else "庄")
        self.last_applied_bet = target

    def update(self, state, current=None):
        self._sync_original_bet(state, current)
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
