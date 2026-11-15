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
        window.title("庄闲强弱 K 线图")
        window.transient(self.winfo_toplevel())
        window.geometry("650x310")
        window.minsize(360, 230)
        self.first = None
        self.selected = None
        self.chart_status = StringVar(window)
        ttk.Label(window, textvariable=self.chart_status, padding=(12, 6)).pack(anchor="w")
        navigation = ttk.Frame(window)
        navigation.pack(side="bottom", fill="x", padx=8, pady=(0, 8))
        ttk.Button(navigation, text="最新", command=self.show_latest).pack(side="right")
        self.scrollbar = ttk.Scrollbar(navigation, orient="horizontal", command=self.scroll)
        self.scrollbar.pack(side="left", fill="x", expand=True)
        self.selection_text = StringVar(window, "点一根K线查看那一口的庄闲净差")
        ttk.Label(window, textvariable=self.selection_text, padding=(12, 0, 12, 6)).pack(anchor="w")
        self.chart = Canvas(window, bg="#f6f6f6", highlightthickness=0)
        self.chart.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        self.chart.bind("<Configure>", self.draw)
        self.chart.bind("<Button-1>", self.select_candle)
        self.draw()

    def show_latest(self):
        self.first = None
        self.draw()

    def scroll(self, action, amount, units=None):
        if action == "moveto":
            start = round(float(amount) * self.state["count"])
        else:
            start = self.visible_first + int(amount) * (self.visible_count if units == "pages" else 1)
        self.first = max(0, start) if start < self.latest_first else None
        self.draw()

    def select_candle(self, event):
        if self.state is None or not self.state["count"] or not hasattr(self, "plot_bounds"):
            return
        left, right = self.plot_bounds
        if left <= event.x < right:
            self.selected = self.visible_first + int(
                (event.x - left) * self.visible_count / (right - left))
            self.draw()

    def draw(self, _event=None):
        if self.chart_window is None or not self.chart_window.winfo_exists():
            return
        canvas = self.chart
        canvas.delete("all")
        state = self.state
        if state is None or not state["points"]:
            self.chart_status.set("录入首口后绘图")
            self.selection_text.set("点一根K线查看那一口的庄闲净差")
            return
        width, height = canvas.winfo_width(), canvas.winfo_height()
        if width < 120 or height < 100:
            return
        left, right, mid = 36, width - 17, height / 2
        self.plot_bounds = (left, right)
        count = state["count"]
        self.visible_count = min(count, max(1, int((right - left) / 8)))
        self.latest_first = count - self.visible_count
        first = self.latest_first if self.first is None else min(self.first, self.latest_first)
        last = first + self.visible_count
        self.visible_first = first
        self.scrollbar.set(first / count, last / count)
        points = state["points"][first:last]
        marks = state["markers"][first:last]
        step = (right - left) / len(points)
        body_width = max(2, min(12, step * 0.62))
        x = lambda i: left + (i + 0.5) * step
        y = lambda net: mid - net * (mid - 23) / 10
        canvas.create_line(left, mid, right, mid, fill="#80868b")
        for level in (10, 0, -10):
            canvas.create_text(left - 7, y(level), anchor="e", text=f"{level:g}", fill="#383838")
        canvas.create_text(left, height - 4, anchor="sw", text=f"第{first+1}口")
        if len(points) > 1:
            canvas.create_text(right, height - 4, anchor="se", text=f"第{last}口")
        for i, (opening, closing, result, marker) in enumerate(zip(
                state["openings"][first:last], points, state["results"][first:last], marks)):
            top, bottom = sorted((y(opening), y(closing)))
            if bottom - top < 3:
                top, bottom = top - 1.5, bottom + 1.5
            center = x(i)
            left_edge, right_edge = center - body_width / 2, center + body_width / 2
            color = "#ca263c" if result == ord("B") else "#2061b6"
            if first + i == self.selected:
                canvas.create_line(center, 9, center, height - 19, fill="#a9a9a9")
                canvas.create_rectangle(left_edge - 1, top - 1, right_edge + 1, bottom + 1,
                                        fill=color, outline="#222222")
            else:
                canvas.create_rectangle(left_edge, top, right_edge, bottom, fill=color, outline="")
            if marker:
                tip = top - 5 if marker == 1 else bottom + 5
                canvas.create_polygon(center, tip-3, center+3, tip, center, tip+3,
                                      center-3, tip, fill=color)
        if self.selected is not None and self.selected < count:
            index = self.selected
            size = min(10, index + 1)
            net = state["points"][index]
            prior = state["openings"][index]
            banker = (size + net) // 2
            difference = f"{'庄' if net > 0 else '闲'}多{abs(net)}口" if net else "庄闲打平"
            opening = f"{prior:+d}" if prior else "0"
            closing = f"{net:+d}" if net else "0"
            self.selection_text.set(
                f"第{index+1}口｜近{size}口 {banker}庄{size-banker}闲｜{difference}｜{opening} → {closing}")
        else:
            self.selection_text.set("点一根K线查看那一口的庄闲净差")
        marker = marks[-1]
        label = "庄转强" if marker == 1 else "闲转强" if marker == -1 else ""
        self.chart_status.set(f"共{count}口 · 灰线为0 · 菱形为转强" + (f"｜{label}" if label else ""))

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
            current = wave * state["points"][count - 1]
            label = "庄" if wave == 1 else "闲"
            parts.append(f"{label}波 峰{peak}／现{current}／回落{peak-current}")
        self.context.set("｜".join(parts))
        self.draw()
