"""Version 86: independent 55%/60% primary statistics and 85 fusion auxiliary statistics."""
from signal_mirror import mirror_text as M
import math
import tkinter as tk
from tkinter import ttk


def _percent(number, total):
    return f"{number / total:.1%}" if total else "—"


def _quantile(sorted_values, fraction):
    if not sorted_values:
        return "—"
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
        self.title(M("只打庄81858-86｜主强弱主统计与85融合辅助统计"))
        self.geometry("900x670")
        self.minsize(690, 490)
        self.transient(parent.winfo_toplevel())
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.current_labels = {}
        self.summaries = {}
        self.tables = {}
        self.histories = {}
        self.offset = {}
        self.order = {}
        self.cached_version = {}
        self.cached_quantiles = {}
        self.state = None

        ttk.Label(self, text="同一牌路分别计数；新信号只验证下一有效口，和牌不计；切换页面不会清零。",
                  padding=(10, 8)).pack(anchor="w")
        model_tabs = ttk.Notebook(self)
        model_tabs.pack(fill="both", expand=True, padx=10, pady=8)
        for model, title in (("double", "86主强弱｜主统计"),
                             ("fusion", "85融合版｜辅助统计")):
            root = ttk.Frame(model_tabs, padding=6)
            model_tabs.add(root, text=M(title))
            live = ttk.LabelFrame(root, text="① 当前实时统计｜优先显示", padding=8)
            live.pack(fill="x", pady=(2, 6))
            for side, side_name in ((1, "庄强"), (-1, "闲强")):
                line = ttk.Frame(live)
                line.pack(fill="x", pady=2)
                ttk.Label(line, text=M(side_name), width=8).pack(side="left")
                var = tk.StringVar(self, "等待首次判断正确")
                self.current_labels[(model, side)] = var
                ttk.Label(line, textvariable=var).pack(side="left")
            if model == "fusion":
                ttk.Label(root, text="橙色85融合版提示：同侧连续错满5次进入观察；不代表下一次必胜，不触发自动下注。",
                          foreground="#B66A00", wraplength=820).pack(anchor="w", pady=4)

            side_tabs = ttk.Notebook(root)
            side_tabs.pack(fill="both", expand=True)
            for side, side_name in ((1, "庄强统计"), (-1, "闲强统计")):
                key = (model, side)
                self.offset[key] = 0
                self.order[key] = "gap"
                self.cached_version[key] = None
                page = ttk.Frame(side_tabs, padding=7)
                side_tabs.add(page, text=M(side_name))
                summary = tk.StringVar(self)
                self.summaries[key] = summary
                ttk.Label(page, textvariable=summary, justify="left", wraplength=830).pack(
                    fill="x", anchor="w", pady=(0, 5))
                controls = ttk.Frame(page)
                controls.pack(fill="x")
                ttk.Label(controls, text="已完成的正确到正确区间｜点击表头按降序排列").pack(side="left")
                ttk.Button(controls, text="上一页",
                           command=lambda k=key: self.change_page(k, -1)).pack(side="right")
                ttk.Button(controls, text="下一页",
                           command=lambda k=key: self.change_page(k, 1)).pack(side="right")
                columns = ("start", "end", "errors", "gap")
                table = ttk.Treeview(page, columns=columns, show="headings", height=8)
                headings = {"start": "上次正确口号", "end": "本次正确口号",
                            "errors": "期间错误次数", "gap": "实际间隔口数"}
                for col in columns:
                    table.heading(col, text=M(headings[col]),
                                  command=lambda k=key, c=col: self.set_sort(k, c))
                    table.column(col, anchor="center", width=140)
                scroll = ttk.Scrollbar(page, orient="vertical", command=table.yview)
                table.configure(yscrollcommand=scroll.set)
                scroll.pack(side="right", fill="y")
                table.pack(fill="both", expand=True)
                self.tables[key] = table
                footer = tk.StringVar(self)
                self.histories[key] = footer
                ttk.Label(page, textvariable=footer).pack(anchor="w", pady=(3, 0))

    def close(self):
        self.on_close()
        self.destroy()

    def _data(self, key):
        model, side = key
        return self.state["double_cycles" if model == "double" else "cycles"][side]

    def set_sort(self, key, col):
        self.order[key] = col
        self.offset[key] = 0
        self.refresh_rows(key)

    def change_page(self, key, direction):
        if self.state is None:
            return
        maximum = max(0, (len(self._data(key)["records"]) - 1) //
                      self.PAGE_SIZE * self.PAGE_SIZE)
        self.offset[key] = max(0, min(maximum,
                           self.offset[key] + direction * self.PAGE_SIZE))
        self.refresh_rows(key)

    def refresh_rows(self, key):
        if self.state is None:
            return
        data = self._data(key)
        sorter = {"start": 0, "end": 1, "errors": 2, "gap": 3}[self.order[key]]
        ordered = sorted(data["records"], key=lambda rec: (rec[sorter], rec[1]),
                         reverse=True)
        offset = self.offset[key]
        table = self.tables[key]
        children = table.get_children()
        if children:
            table.delete(*children)
        for rec in ordered[offset:offset + self.PAGE_SIZE]:
            table.insert("", "end", values=rec)
        count = len(ordered)
        display = (f"{offset + 1}～{min(offset + self.PAGE_SIZE, count)}组"
                   if count else "空列表")
        self.histories[key].set(
            M(f"共{count}组；当前按{self.order[key]}从大到小；显示{display}"))

    def update_state(self, state):
        self.state = state
        for model in ("double", "fusion"):
            for side in (1, -1):
                key = (model, side)
                data = self._data(key)
                live = data["live"]
                if live is None:
                    self.current_labels[key].set(
                        M(f"尚无首次判断正确｜已判断{data['right']+data['wrong']}次"
                        f"｜当前连错{data['consecutive_wrong']}次"))
                else:
                    self.current_labels[key].set(
                        M(f"距上次正确 {live} 口｜期间错误 {data['pending']} 次"
                        f"｜当前连错{data['consecutive_wrong']}次"))

                right, wrong, groups = data["right"], data["wrong"], data["groups"]
                triple = data["triple"]
                if self.cached_version[key] != groups:
                    gaps = sorted(rec[3] for rec in data["records"])
                    bands = {"1～10": 0, "11～20": 0, "21～50": 0,
                             "51～100": 0, ">100": 0}
                    for gap, count in data["gap_hist"].items():
                        bands[_gap_band(gap)] += count
                    self.cached_quantiles[key] = (_quantile(gaps, .5),
                                                   _quantile(gaps, .9),
                                                   _quantile(gaps, .99), bands)
                    self.cached_version[key] = groups
                    self.refresh_rows(key)

                median, p90, p99, bands = self.cached_quantiles[key]
                error_summary = ", ".join(
                    f"错{k}次:{v}组({_percent(v, groups)})"
                    for k, v in sorted(data["histogram"].items())[:8]) or "尚无完成记录"
                band_summary = ", ".join(
                    f"{k}口:{v}组({_percent(v, groups)})"
                    for k, v in bands.items())
                three_hist = triple["histogram"]
                three_summary = "，".join(
                    f"赢{k}口:{three_hist.get(k, 0)}组"
                    f"({_percent(three_hist.get(k, 0), triple['completed'])})"
                    for k in range(4))
                if groups:
                    gap_summary = (
                        f"最长{data['longest']}口，最短{data['shortest']}口，"
                        f"平均{data['total_gap'] / groups:.1f}口")
                else:
                    gap_summary = "尚无完成记录"
                self.summaries[key].set(
                    M(f"② 首次判断成功率：成功{right}次 / 错误{wrong}次，"
                    f"成功率{_percent(right, right+wrong)}\n"
                    f"③ 两次正确之间错误次数：已完成{groups}组；{error_summary}\n"
                    f"④ 两次正确之间有效间隔：{gap_summary}\n"
                    f"⑤ 统计分布：错误次数{error_summary}；间隔{band_summary}\n"
                    f"⑥ 历史间隔：中位数{median}口，90%分位{p90}口，"
                    f"99%分位{p99}口（仅已完成区间）\n"
                    f"⑦ 连跟三口（独立实验）：已结算{triple['completed']}组，"
                    f"{three_summary}；等额每注单位净盈亏{triple['net']:+.2f}，"
                    f"最大回撤{triple['max_drawdown']:.2f}单位，"
                    f"最长连续亏损{triple['max_loss_run']}组"))
