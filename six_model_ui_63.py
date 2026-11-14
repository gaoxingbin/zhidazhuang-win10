"""81858-63: six-pattern signals with fixed-triple bead road in settings.

No duplicate recording system or secondary alert window. The main-screen stake box
stays visible but EMPTY whenever there is no completed, eligible three-hand signal.
"""
import sqlite3
from decimal import Decimal
from tkinter import simpledialog

from rebate_log import RebateLog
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
        self.rebate_root = None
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
                   command=self.show_rebate_log).grid(
                      row=0, column=2, sticky="w", padx=(5, 2))
        ttk.Button(self.frame, text="设置注码", command=self.settings,
                   width=8).grid(row=0, column=4, sticky="e", padx=(5, 2))
        self.stakes = ("10", "20", "40")
        self.settings_window = None
        self.road = None

    def refresh_rebate_total(self):
        controller = self.app.controller
        root = controller.workspace.root if controller else None
        if root != self.rebate_root:
            self.rebate_root = root
            self.yellow_water.set("返水转出  $0")
            if root is not None:
                try:
                    self.show_rebate_total(RebateLog(root).total())
                except (OSError, sqlite3.Error):
                    self.yellow_water.set("返水转出 · 读取失败")

    def show_rebate_total(self, cents):
        self.yellow_water.set(f"返水转出  ${Decimal(cents) / 100:,.2f}")

    def show_rebate_log(self):
        self.refresh_rebate_total()
        if self.rebate_root is None:
            return
        log = RebateLog(self.rebate_root)
        window = self.app.tk.Toplevel(self.app.root)
        window.title("累计返水转出")
        window.transient(self.app.root)
        window.grab_set()
        ttk = self.app.ttk
        panel = ttk.Frame(window, padding=12)
        panel.pack(fill="both", expand=True)
        table = ttk.Treeview(panel, columns=("time", "amount"), show="headings")
        table.heading("time", text="记录时间")
        table.heading("amount", text="转出金额")
        scroll = ttk.Scrollbar(panel, orient="vertical", command=table.yview)
        scroll.pack(side="right", fill="y")
        table.configure(yscrollcommand=scroll.set)
        table.pack(fill="both", expand=True)

        def refresh():
            for item in table.get_children():
                table.delete(item)
            rows = log.rows()
            for cents, recorded in rows:
                table.insert("", "end", values=(recorded, f"${Decimal(cents) / 100:,.2f}"))
            self.show_rebate_total(sum(cents for cents, _ in rows))

        def add():
            value = simpledialog.askstring("记一笔返水转出", "请输入转出金额（美元）", parent=window)
            if value is None:
                return
            try:
                log.add(value)
                refresh()
            except (ValueError, OSError, sqlite3.Error) as exc:
                self.app.messagebox.showerror("返水记账未完成", str(exc), parent=window)

        ttk.Button(window, text="记一笔返水转出", command=add).pack(pady=(0, 10))
        try:
            refresh()
        except (OSError, sqlite3.Error) as exc:
            window.destroy()
            self.app.messagebox.showerror("无法读取返水记录", str(exc), parent=self.app.root)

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

    def update(self, state, current=None, road=None):
        self.refresh_rebate_total()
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
