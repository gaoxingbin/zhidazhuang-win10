"""Version 85 hidden strength statistics, opened by the indicator's triangle."""
import math
import tkinter as tk
from tkinter import ttk


def _percent(number, total):
    return f"{number / total:.1%}" if total else "—"


def _quantile(sorted_values, fraction):
    if not sorted_values:
        return "—"
    # Nearest-rank percentile, explicitly based on completed intervals only.
    return sorted_values[max(0, math.ceil(fraction * len(sorted_values)) - 1)]


def _gap_band(gap):
    if gap <= 10:
        return "1～10"
    if gap <= 20:
        return "11～20"
    if gap <= 50:
        return "21～50"
    if gap <= 100:
        return "51～100"
    return ">100"


class StrengthStatisticsWindow(tk.Toplevel):
    PAGE_SIZE = 100

    def __init__(self, parent, on_close):
        super().__init__(parent)
        self.on_close = on_close
        self.title("只打庄81858-85｜庄闲强弱统计")
        self.geometry("880x630")
        self.minsize(650, 490)
        self.transient(parent.winfo_toplevel())
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.current_labels = {}
        self.summaries = {}
        self.tables = {}
        self.histories = {}
        self.offset = {1: 0, -1: 0}
        self.order = {1: "gap", -1: "gap"}
        self.cached_version = {1: None, -1: None}
        self.cached_quantiles = {}
        self.state = None

        live = ttk.LabelFrame(self, text="① 当前实时统计｜优先显示", padding=10)
        live.pack(fill="x", padx=10, pady=(10, 6))
        for side, name in ((1, "庄强"), (-1, "闲强")):
            line = ttk.Frame(live)
            line.pack(fill="x", pady=3)
            ttk.Label(line, text=name, width=8).pack(side="left")
            variable = tk.StringVar(self, "等待首次判断正确")
            self.current_labels[side] = variable
            ttk.Label(line, textvariable=variable).pack(side="left", fill="x")

        ttk.Label(self, text="每次新信号只判断下一口有效庄闲；和牌不计。历史区间要等下一次正确才结算。",
                  padding=(10, 0)).pack(anchor="w")
        tabs = ttk.Notebook(self)
        tabs.pack(fill="both", expand=True, padx=10, pady=8)

        for side, title in ((1, "庄强统计"), (-1, "闲强统计")):
            frame = ttk.Frame(tabs, padding=8)
            tabs.add(frame, text=title)
            summary = tk.StringVar(self)
            self.summaries[side] = summary
            ttk.Label(frame, textvariable=summary, justify="left",
                      wraplength=810).pack(fill="x", anchor="w", pady=(0, 6))
            controls = ttk.Frame(frame)
            controls.pack(fill="x")
            ttk.Label(controls, text="已完成的两次成功之间记录（点击表头可从大到小排序）").pack(side="left")
            ttk.Button(controls, text="上一页", command=lambda s=side: self.change_page(s, -1)).pack(side="right")
            ttk.Button(controls, text="下一页", command=lambda s=side: self.change_page(s, 1)).pack(side="right")
            columns = ("start", "end", "errors", "gap")
            table = ttk.Treeview(frame, columns=columns, show="headings", height=9)
            headings = {"start": "上次正确口号", "end": "本次正确口号",
                        "errors": "期间错误次数", "gap": "实际间隔口数"}
            for col in columns:
                table.heading(col, text=headings[col],
                              command=lambda s=side, c=col: self.set_sort(s, c))
                table.column(col, anchor="center", width=140)
            scroll = ttk.Scrollbar(frame, orient="vertical", command=table.yview)
            table.configure(yscrollcommand=scroll.set)
            scroll.pack(side="right", fill="y")
            table.pack(fill="both", expand=True)
            self.tables[side] = table
            footer = tk.StringVar(self)
            self.histories[side] = footer
            ttk.Label(frame, textvariable=footer).pack(anchor="w", pady=(3, 0))

    def close(self):
        self.on_close()
        self.destroy()

    def set_sort(self, side, col):
        self.order[side] = {"start": "start", "end": "end",
                            "errors": "errors", "gap": "gap"}[col]
        self.offset[side] = 0
        self.refresh_rows(side)

    def change_page(self, side, direction):
        current = self.state["cycles"][side] if self.state else None
        if current is None:
            return
        max_offset = max(0, (len(current["records"]) - 1) // self.PAGE_SIZE * self.PAGE_SIZE)
        self.offset[side] = max(0, min(max_offset, self.offset[side] + direction * self.PAGE_SIZE))
        self.refresh_rows(side)

    def refresh_rows(self, side):
        if self.state is None:
            return
        data = self.state["cycles"][side]
        sorter = {"start": 0, "end": 1, "errors": 2, "gap": 3}[self.order[side]]
        ordered = sorted(data["records"], key=lambda item: (item[sorter], item[1]), reverse=True)
        offset = self.offset[side]
        table = self.tables[side]
        children = table.get_children()
        if children:
            table.delete(*children)
        for record in ordered[offset:offset + self.PAGE_SIZE]:
            table.insert("", "end", values=record)
        count = len(ordered)
        self.histories[side].set(
            f"共{count}组；当前按{self.order[side]}从大到小；显示"
            + (f"{offset+1}～{min(offset+self.PAGE_SIZE, count)}组" if count else "空列表"))

    def update_state(self, state):
        self.state = state
        for side in (1, -1):
            data = state["cycles"][side]
            live = data["live"]
            if live is None:
                self.current_labels[side].set(
                    f"尚无首次判断正确｜已判断{data['right'] + data['wrong']}次")
            else:
                self.current_labels[side].set(
                    f"距上次判断正确 {live} 口｜期间错误 {data['pending']} 次")

            right, wrong, groups = data["right"], data["wrong"], data["groups"]
            triple = data["triple"]
            version = groups
            if self.cached_version[side] != version:
                gaps = sorted(rec[3] for rec in data["records"])
                median = _quantile(gaps, .5)
                p90 = _quantile(gaps, .9)
                p99 = _quantile(gaps, .99)
                gap_bands = {"1～10": 0, "11～20": 0, "21～50": 0,
                             "51～100": 0, ">100": 0}
                for gap, count in data["gap_hist"].items():
                    gap_bands[_gap_band(gap)] += count
                self.cached_quantiles[side] = (median, p90, p99, gap_bands)
                self.cached_version[side] = version
                self.refresh_rows(side)

            median, p90, p99, gap_bands = self.cached_quantiles[side]
            error_hist = data["histogram"]
            common_errors = ", ".join(
                f"错{k}次:{v}组({_percent(v, groups)})"
                for k, v in sorted(error_hist.items(), key=lambda pair: pair[0])[:8])
            gap_labels = ", ".join(
                f"{k}口:{v}组({_percent(v, groups)})" for k, v in gap_bands.items())
            three_hist = triple["histogram"]
            three_labels = "，".join(
                f"赢{k}口:{three_hist.get(k, 0)}组({_percent(three_hist.get(k, 0), triple['completed'])})"
                for k in range(4))
            summary = (
                f"② 首次判断成功率：成功{right}次 / 错误{wrong}次，"
                f"成功率 {_percent(right, right+wrong)}\n"
                f"③ 两次正确之间错误次数：已完成{groups}组，最多"
                f"{max(error_hist, default=0) if groups else '—'}次；{common_errors or '尚无完成记录'}\n"
                f"④ 两次正确之间有效间隔：最长{data['longest'] or '—'}口，"
                f"最短{data['shortest'] or '—'}口，平均"
                f"{data['total_gap']/groups:.1f}口\n" if groups else
                f"② 首次判断成功率：成功{right}次 / 错误{wrong}次，成功率 {_percent(right, right+wrong)}\n"
                f"③ 两次正确之间错误次数：尚无完成记录\n"
                f"④ 两次正确之间有效间隔：尚无完成记录\n")
            summary += (
                f"⑤ 统计分布：错误次数 {common_errors or '—'}；"
                f"间隔分组 {gap_labels}\n"
                f"⑥ 历史间隔：中位数{median}口，90%分位{p90}口，"
                f"99%分位{p99}口；只计算已完成区间\n"
                f"⑦ 连跟三口（独立实验）：已结算{triple['completed']}组，{three_labels}；"
                f"等额每注单位净盈亏{triple['net']:+.2f}，"
                f"最大累计回撤{triple['max_drawdown']:.2f}单位，"
                f"最长连续亏损{triple['max_loss_run']}组")
            self.summaries[side].set(summary)
