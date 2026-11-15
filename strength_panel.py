"""Compact indicator in the desktop dashboard."""
from tkinter import Canvas, StringVar, Toplevel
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
        ttk.Button(self, text="趋势图 ↗", command=self.open_chart).grid(
            row=1, column=0, columnspan=2, sticky="w")
        self.chart_window = None
        self.state = None
        ttk.Label(self, textvariable=self.context).grid(row=2, column=0, columnspan=2, sticky="w")
        self.details = ttk.Label(self, justify="left", wraplength=290,
            text="满20有效口，滚动比较最近10口和前10口。某侧至少6口，且比前段多至少2口，即转强。"
                 "新信号从下一有效口跟对应一侧，最多3口。反向信号出现，当口结算后，下一口切换。"
                 "和局跳过。回落按本波10口净差峰值减当前净差。")

    def toggle_details(self):
        if self.details.winfo_ismapped():
            self.details.grid_remove()
        else:
            self.details.grid(row=3, column=0, columnspan=2, sticky="ew")

    def open_chart(self):
        if self.chart_window is not None and self.chart_window.winfo_exists():
            self.chart_window.deiconify()
            self.chart_window.lift()
            return
        window = self.chart_window = Toplevel(self)
        window.title("庄闲强弱趋势图")
        window.transient(self.winfo_toplevel())
        window.geometry("650x310")
        window.minsize(360, 230)
        self.chart_status = StringVar(window)
        ttk.Label(window, textvariable=self.chart_status, padding=(12, 6)).pack(anchor="w")
        self.chart = Canvas(window, bg="#f6f6f6", highlightthickness=0)
        self.chart.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        self.chart.bind("<Configure>", self.draw)
        self.draw()

    def draw(self, _event=None):
        if self.chart_window is None or not self.chart_window.winfo_exists():
            return
        canvas = self.chart
        canvas.delete("all")
        state = self.state
        if state is None or not state["points"]:
            self.chart_status.set("满10个有效口后绘图")
            return
        points = state["points"]
        width, height = canvas.winfo_width(), canvas.winfo_height()
        if width < 120 or height < 100:
            return
        left, right, mid = 49, width - 25, height / 2
        x = lambda i: left + i * (right - left) / max(1, len(points) - 1)
        y = lambda net: mid - net * (mid - 23) / 10
        canvas.create_line(left, mid, right, mid, fill="#666666", dash=(5, 3))
        for level, label in ((10, "庄 +10"), (0, "0"), (-10, "闲 −10")):
            canvas.create_text(left - 6, y(level), anchor="e", text=label, fill="#252525")
        count = state["count"]
        canvas.create_text(left, height - 4, anchor="sw", text=f"第{count-len(points)+1}口")
        if len(points) > 1:
            canvas.create_text(right, height - 4, anchor="se", text=f"第{count}口")
        for i, net in enumerate(points):
            if i:
                prior = points[i - 1]
                color = "#b52235" if net + prior > 0 else "#177342" if net + prior < 0 else "#606060"
                canvas.create_line(x(i - 1), y(prior), x(i), y(net), width=2, fill=color)
            marker = state["markers"][i]
            if marker or i == len(points) - 1:
                color = "#b52235" if net > 0 else "#177342" if net < 0 else "#606060"
                radius = 4 if marker else 2
                canvas.create_oval(x(i)-radius, y(net)-radius, x(i)+radius, y(net)+radius,
                                   outline="", fill=color)
        marker = state["markers"][-1]
        label = "庄转强" if marker == 1 else "闲转强" if marker == -1 else ""
        self.chart_status.set("近10口｜上方庄多，下方闲多｜大圆点为转强" + (f"｜{label}" if label else ""))

    def render(self, state):
        self.state = state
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
            current = wave * state["points"][-1]
            label = "庄" if wave == 1 else "闲"
            parts.append(f"{label}波 峰{peak}／现{current}／回落{peak-current}")
        self.context.set("｜".join(parts))
        self.draw()
