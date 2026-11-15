"""Dashboard controls for manual results and the one/two-Banker region."""
from contextlib import closing
from pathlib import Path
import sqlite3
from tkinter import StringVar, Toplevel, messagebox, ttk


class RegionStatsPanel(ttk.Frame):
    def __init__(self, parent, directory):
        super().__init__(parent)
        self.path = Path(directory) / "free-fight.sqlite3"
        self.manual_text = StringVar(self, "赢0口 输0口")
        self.lead = StringVar(self, "庄闲持平")
        self.details = StringVar(self)
        self.loaded = False
        self.manual_window = self.region_window = None
        ttk.Button(self, text="自由搏击", command=self.open_manual,
                   style="Analysis.TButton", width=0).grid(row=0, column=0, sticky="w")
        ttk.Button(self, textvariable=self.manual_text, command=self.open_manual,
                   style="Analysis.TButton", width=0).grid(row=0, column=1, sticky="w")
        ttk.Button(self, text="一－二庄区域统计", command=self.open_region,
                   style="Analysis.TButton", width=0).grid(row=1, column=0, sticky="w")
        ttk.Button(self, textvariable=self.lead, command=self.open_region,
                   style="Analysis.TButton", width=0).grid(row=1, column=1, sticky="w")
        self.signal = ttk.Label(self, width=4, anchor="center")
        self.signal.grid(row=1, column=2, sticky="w")

    def manual_counts(self, counts=None):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("""CREATE TABLE IF NOT EXISTS results
                (id INTEGER PRIMARY KEY CHECK(id=1), wins INTEGER NOT NULL CHECK(wins>=0),
                 losses INTEGER NOT NULL CHECK(losses>=0))""")
            if counts is not None:
                db.execute("INSERT OR REPLACE INTO results VALUES (1, ?, ?)", counts)
            return db.execute("SELECT wins, losses FROM results WHERE id=1").fetchone() or (0, 0)

    def show_manual(self, counts):
        self.manual_text.set(f"赢{counts[0]}口 输{counts[1]}口")

    def open_manual(self):
        if self.manual_window is not None and self.manual_window.winfo_exists():
            self.manual_window.lift()
            return
        try:
            counts = self.manual_counts()
        except sqlite3.Error as error:
            messagebox.showerror("自由搏击", str(error), parent=self)
            return
        window = self.manual_window = Toplevel(self)
        window.title("自由搏击")
        window.transient(self.winfo_toplevel())
        fields = [StringVar(window, str(count)) for count in counts]

        def values():
            numbers = tuple(int(field.get()) for field in fields)
            if any(number < 0 or number >= 10**9 for number in numbers):
                raise ValueError
            return numbers

        def save():
            try:
                self.show_manual(self.manual_counts(values()))
            except ValueError:
                messagebox.showerror("自由搏击", "请输入0至999999999之间的整数。", parent=window)
            except sqlite3.Error as error:
                messagebox.showerror("自由搏击", str(error), parent=window)
            else:
                window.destroy()

        def add(field):
            try:
                field.set(str(int(field.get() or "0") + 1))
            except ValueError:
                messagebox.showerror("自由搏击", "请输入整数。", parent=window)

        form = ttk.Frame(window, padding=10)
        form.pack()
        for row, label in enumerate(("赢口数", "输口数")):
            ttk.Label(form, text=label).grid(row=row, column=0, padx=4, pady=4)
            ttk.Entry(form, width=12, textvariable=fields[row]).grid(row=row, column=1)
            ttk.Button(form, text="+1", command=lambda item=fields[row]: add(item)).grid(row=row, column=2)
        ttk.Button(form, text="保存", command=save).grid(row=2, column=1, pady=4)

    def open_region(self):
        if self.region_window is not None and self.region_window.winfo_exists():
            self.region_window.lift()
            return
        window = self.region_window = Toplevel(self)
        window.title("一－二庄区域统计")
        window.transient(self.winfo_toplevel())
        ttk.Label(window, textvariable=self.details, justify="left", padding=12).pack(anchor="w")

    def render(self, state):
        if not self.loaded:
            self.loaded = True
            if self.path.exists():
                try:
                    self.show_manual(self.manual_counts())
                except sqlite3.Error:
                    self.manual_text.set("读取失败")
        banker, player = state["banker"], state["player"]
        difference = banker - player
        self.lead.set(f"{'庄' if difference > 0 else '闲'}多{abs(difference)}口"
                      if difference else "庄闲持平")
        signal = state["signal"]
        self.signal.configure(text={1: "庄强", -1: "闲强"}.get(signal, ""),
                              foreground="#ca263c" if signal == 1 else "#2061b6")
        ratio = f"闲占 {player / (banker + player):.1%}" if banker + player else "闲占 —"
        previous, recent = state["previous"], state["recent"]
        comparison = (f"前10口 {previous}庄{10-previous}闲｜最近10口 {recent}庄{10-recent}闲"
                      if previous is not None else f"本段计入 {state['hands']}/20口，待满20口")
        self.details.set(f"累计 {banker}庄、{player}闲｜{self.lead.get()}｜{ratio}\n{comparison}")
