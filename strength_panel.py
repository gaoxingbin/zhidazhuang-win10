"""Compact indicator in the desktop dashboard."""
from tkinter import Canvas, StringVar
from tkinter import ttk


class StrengthPanel(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent, padding=(3, 0))
        self.columnconfigure(0, weight=1)
        self.status = StringVar(self, "庄闲强弱")
        self.context = StringVar(self)
        ttk.Label(self, textvariable=self.status).grid(row=0, column=0, sticky="w")
        ttk.Button(self, text="说明", width=5, style="Fold.TButton",
                   command=self.toggle_details).grid(row=0, column=1, sticky="e")
        self.chart = Canvas(self, height=21, width=1, bg="#e9e9e9", highlightthickness=0)
        self.chart.grid(row=1, column=0, columnspan=2, sticky="ew")
        self.chart.bind("<Configure>", self.draw)
        ttk.Label(self, textvariable=self.context).grid(row=2, column=0, columnspan=2, sticky="w")
        self.details = ttk.Label(self, justify="left", wraplength=290,
            text="满20有效口，滚动比较最近10口和前10口。某侧至少6口，且比前段多至少2口，即转强。"
                 "新信号从下一有效口跟对应一侧，最多3口。反向信号出现，当口结算后，下一口切换。"
                 "和局跳过。回落按本波10口净差峰值减当前净差。")
        self.points = ()

    def toggle_details(self):
        if self.details.winfo_ismapped():
            self.details.grid_remove()
        else:
            self.details.grid(row=3, column=0, columnspan=2, sticky="ew")

    def draw(self, _event=None):
        self.chart.delete("all")
        width = max(4, self.chart.winfo_width())
        self.chart.create_line(2, 10, width - 2, 10, fill="#858585")
        coordinates = [(2 + i * (width - 4) / max(1, len(self.points) - 1),
                        10 - net * 0.8) for i, net in enumerate(self.points)]
        if len(coordinates) == 1:
            x, y = coordinates[0]
            self.chart.create_oval(x-2, y-2, x+2, y+2, fill="#343b51", outline="")
        elif coordinates:
            self.chart.create_line(*(value for pair in coordinates for value in pair),
                                   fill="#343b51", width=2)

    def render(self, state):
        self.points = state["points"]
        count, recent = state["count"], state["recent"]
        signal, remaining = state["signal"], state["remaining"]
        side = "庄" if state["side"] == 1 else "闲"
        if count < 20:
            self.status.set(f"庄闲强弱｜有效口 {count}/20")
        else:
            label = {1: "庄转强", -1: "闲转强"}.get(signal)
            label = label or ("庄占优" if recent > 5 else "闲占优" if recent < 5 else "均衡")
            action = f"下口跟{side} · 余{remaining}口" if remaining else "等待新信号"
            self.status.set(f"{label}｜10口 {recent}庄{10-recent}闲｜{action}")
        short = state["short"]
        parts = [f"近5口 {short}庄{5-short}闲"] if count >= 5 else ["近5口待满"]
        wave = state["wave"]
        if wave:
            peak = state["peak"]
            current = wave * self.points[-1]
            label = "庄" if wave == 1 else "闲"
            parts.append(f"{label}波 峰{peak}／现{current}／回落{peak-current}")
        self.context.set("｜".join(parts))
        self.draw()
