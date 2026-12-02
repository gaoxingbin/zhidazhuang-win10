"""B119: daily-close real-balance curves, independent of the wagering ledger."""
from datetime import datetime, timedelta
from pathlib import Path
from decimal import Decimal
import math
import json
import os
import tempfile
import tkinter as tk
from tkinter import ttk, messagebox
import click_readout
from daily_close_log_102 import number, shown
from capital_curve_corrections_139 import raw_segments, combined_history

def instant(row):
    return datetime.fromisoformat(row["closed_at"]).timestamp()

def point(row):
    return {"closed_at": row["closed_at"], "balance": shown(row["balance"])}

class CurveRounds:
    def __init__(self, directory):
        self.path = Path(directory) / "daily_capital_rounds_119.json"
        self.ends = []
        if self.path.exists():
            data = json.loads(self.path.read_text(encoding="utf-8"))
            if data.get("schema") != 1 or not isinstance(data.get("ends"), list):
                raise ValueError("资金曲线归档格式错误")
            for row in data["ends"]:
                self.ends.append(point(row))
                instant(row)
            if any(instant(a) >= instant(b) for a,b in zip(self.ends,self.ends[1:])):
                raise ValueError("资金曲线归档时间不连续")

    def series(self, rows):
        # First known closing balance is the baseline; never invent earlier profit.
        daily = sorted((point(r) for r in rows), key=instant)
        merged = sorted(daily + self.ends, key=instant)
        unique = []
        for row in merged:
            if unique and instant(unique[-1]) == instant(row):
                if number(unique[-1]["balance"]) != number(row["balance"]):
                    raise ValueError("同一时间出现不同真实资产记录")
                continue
            unique.append(row)
        if not unique:
            return [], [], []
        origin = unique[0]
        def relative(events, base):
            return [(r["closed_at"], number(r["balance"]) - number(base["balance"])) for r in events]
        history = relative(unique, origin)
        archives = []
        base = origin
        for end in self.ends:
            part = [base] + [r for r in unique if instant(base) < instant(r) <= instant(end)]
            archives.append((base, end, relative(part,base)))
            base = end
        current = [base] + [r for r in daily if instant(r) > instant(base)]
        return relative(current,base), history, archives

    def finish(self, rows, balance, now=None):
        current, _, _ = self.series(rows)
        if not current:
            raise ValueError("请先保存至少一次收盘日志，建立曲线基准")
        stamp = (now or datetime.now().astimezone()).isoformat(timespec="microseconds")
        end = {"closed_at":stamp,"balance":shown(balance)}
        if instant(end) <= datetime.fromisoformat(current[-1][0]).timestamp():
            raise ValueError("结束时间必须晚于最后一条收盘或归档记录")
        if len(current) == 1 and current[-1][1] == 0:
            base = self.ends[-1] if self.ends else min(rows,key=instant)
            if number(balance) == number(base["balance"]):
                raise ValueError("当前曲线尚无新的收盘或资产变化")
        candidate = self.ends + [end]
        self.path.parent.mkdir(parents=True,exist_ok=True)
        tmp = None
        try:
            with tempfile.NamedTemporaryFile(mode="w",encoding="utf-8",dir=self.path.parent,delete=False) as f:
                tmp=Path(f.name)
                json.dump({"schema":1,"ends":candidate},f,ensure_ascii=False,indent=2)
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp,self.path)
        finally:
            if tmp is not None and tmp.exists():
                tmp.unlink()
        self.ends = candidate

def with_live_balance(points, view, now=None):
    """Return display points with the authoritative live balance at the end."""
    if view is None:
        return points
    stamp = now or datetime.now().astimezone()
    balance = number(view["funds"])
    if not points:
        initial = number(view["virtual"]["initial"])
        if initial == balance:
            return [(stamp.isoformat(), balance)]
        return [((stamp - timedelta(microseconds=1)).isoformat(), initial),
                (stamp.isoformat(), balance)]
    if points[-1][1] == balance:
        return points
    latest = datetime.fromisoformat(points[-1][0])
    if stamp.timestamp() <= latest.timestamp():
        stamp = datetime.fromtimestamp(latest.timestamp(), stamp.tzinfo) + timedelta(microseconds=1)
    return [*points, (stamp.isoformat(), balance)]


def account_curve_points(points, view, *, account_origin=False, now=None):
    """Use real closing snapshots between the account origin and live balance."""
    if points and account_origin and view is not None:
        initial = number(view["virtual"]["initial"])
        stamp, first = points[0]
        if initial != first:
            origin = datetime.fromisoformat(stamp) - timedelta(microseconds=1)
            points = [(origin.isoformat(), initial), *points]
    return with_live_balance(points, view, now)


class DailyCapitalCurves:
    def __init__(self, app, daily, directory):
        self.app=app
        self.daily=daily
        self.directory=directory
        self.windows={}

    def refresh_open_windows(self):
        for historical, (window, refresh) in list(self.windows.items()):
            if window.winfo_exists():
                refresh()
            else:
                del self.windows[historical]

    def open(self, historical=False):
        title = "历史资金曲线图" if historical else "当前回合资金曲线图"
        if historical in self.windows and self.windows[historical][0].winfo_exists():
            w, refresh = self.windows[historical]
            w.deiconify()
            w.lift()
            refresh()
            return
        w = tk.Toplevel(self.app.root)
        w.title(title)
        w.geometry("1080x670")
        w.minsize(720, 470)
        body = ttk.Frame(w, padding=10)
        body.pack(fill="both", expand=True)
        bar = ttk.Frame(body)
        bar.pack(fill="x")
        ttk.Label(bar, text=title, font=("Microsoft YaHei", 13, "bold")).pack(side="left")
        archived = ttk.Combobox(bar, state="readonly", width=34) if historical else None
        if archived:
            archived.pack(side="left", padx=8)

        info = tk.StringVar(value="")
        ttk.Label(body, textvariable=info, wraplength=990).pack(anchor="w")
        canvas = tk.Canvas(body, bg="white", highlightthickness=0)
        canvas.pack(fill="both", expand=True)

        def refresh(event=None):
            if not w.winfo_exists():
                return
            try:
                if self.daily.load_error:
                    raise ValueError(self.daily.load_error)
                source = CurveRounds(self.directory)
                segments = raw_segments(self.daily.rows, source)
                view = getattr(self.app, "view", None)
                if not segments:
                    points = account_curve_points([], view)
                    draw_curve(canvas, points, absolute=True)
                    info.set(f"实时账户资产：{shown(points[-1][1])}｜尚无收盘记录"
                             if points else "尚无收盘记录")
                    return
                if historical:
                    options = ["全部历史（实际资金连续曲线）"] + [
                        f"第{i+1}回合｜{seg['points'][0][0][:10]}至{seg['points'][-1][0][:10]}"
                        for i, seg in enumerate(segments[:-1])
                    ]
                    old = archived.get()
                    if list(archived["values"]) != options:
                        archived.configure(values=options)
                    if old in options:
                        archived.current(options.index(old))
                    else:
                        archived.current(0)
                    selected = archived.current()
                    if selected == 0:
                        points = combined_history(segments)
                        display_label = "全部历史"
                    else:
                        points = segments[selected-1]["points"]
                        display_label = f"已归档第{selected}回合"
                else:
                    points = segments[-1]["points"]
                    display_label = f"当前第{len(segments)}回合"
                live = not historical or archived.current() == 0
                if live:
                    points = account_curve_points(points, view, account_origin=historical or len(segments) == 1)
                first = points[0][1]
                last = points[-1][1]
                delta = last - first
                draw_curve(canvas, points, absolute=True)
                view = getattr(self.app, "view", None)
                live_summary = (f"｜当前账户资产：{shown(view['funds'])}"
                                if not live and view is not None else "")
                info.set(
                    f"{display_label}｜起始资金：{shown(first)}｜"
                    f"{'实时账户资产' if live else '结束资金'}：{shown(last)}｜"
                    f"累计资金变化：{shown(delta, sign=True)}｜"
                    f"记录点：{len(points)}｜已归档回合：{len(segments)-1}{live_summary}"
                )
            except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
                canvas.delete("all")
                info.set("曲线读取失败，原数据未修改：" + str(exc))

        def finish():
            if self.app.busy or not getattr(self.app, "view", None):
                return
            if not messagebox.askyesno(
                    "结束曲线回合",
                    "只归档当前曲线并从新曲线回合开始，"
                    "不改变真实资产、下注和原资金结算。确认？", parent=w):
                return
            try:
                if self.daily.load_error:
                    raise ValueError(self.daily.load_error)
                CurveRounds(self.directory).finish(self.daily.rows,
                                                   self.app.view["funds"])
            except (OSError, ValueError, KeyError, TypeError) as exc:
                messagebox.showerror("未归档", str(exc), parent=w)
                return
            for other, fn in list(self.windows.values()):
                if other.winfo_exists():
                    fn()

        if historical:
            archived.bind("<<ComboboxSelected>>", refresh)
        else:
            ttk.Button(bar, text="结束曲线回合", command=finish).pack(side="left", padx=8)
        ttk.Button(bar, text="刷新", command=refresh).pack(
            side="left", padx=8)
        canvas.bind("<Configure>", refresh)
        self.windows[historical] = (w, refresh)
        refresh()

def draw_curve(canvas, points, absolute=False):
    """B140: label exact starting/end balances and end-level guide line.

    All numbers are drawn from the supplied immutable chart points (including
    B139 display-only corrections). This changes no underlying transactions.
    Open series may include an unpersisted live account endpoint.
    """
    canvas.delete("all")
    width = max(200, canvas.winfo_width())
    height = max(160, canvas.winfo_height())
    if not points:
        click_readout.attach(canvas, [])
        canvas.create_text(width/2, height/2,
                           text="暂无有效收盘记录", tags=("curve_empty",))
        return

    vals = [float(v) for _, v in points]
    if not all(math.isfinite(v) for v in vals):
        raise ValueError("资金曲线存在非有限金额")
    reference = vals[0] if absolute else 0.0
    low = min(reference, *vals)
    high = max(reference, *vals)
    # Flat or single-point graphs must still have a legible vertical scale.
    spread = high - low
    pad = max(1.0, spread * .1 if spread else max(1.0, abs(high) * .05))
    low -= pad
    high += pad
    if absolute and low < 0:
        low = 0

    # Use round readable money ticks instead of arbitrary scaled decimals.
    target = max((high-low)/5, .01)
    unit = 10 ** math.floor(math.log10(target))
    step = next((p*unit for p in (1, 2, 2.5, 5, 10) if p*unit >= target),
                10*unit)
    grid_low = math.floor(low/step)*step
    grid_high = math.ceil(high/step)*step
    if grid_high <= grid_low:
        grid_high = grid_low + step

    # Reserve dedicated space on the RIGHT for a large exact end-balance tag.
    # The chart itself still extends nearly all available screen width.
    left, right, top, bottom = 103, max(210, width-164), 36, height-63
    if right <= left:
        right = left + 80
    def y(v):
        return bottom-(v-grid_low)/(grid_high-grid_low)*(bottom-top)
    def money(v, precise=False):
        if absolute:
            return "$" + format(number(v), ",.2f" if precise else ",.0f")
        return shown(v, sign=precise)

    grid_count = round((grid_high-grid_low)/step)
    for i in range(grid_count+1):
        v = grid_low+i*step
        py = y(v)
        canvas.create_line(left, py, right, py, fill="#e2e8f0",
                           dash=(3, 5), tags=("curve_grid",))
        canvas.create_text(left-10, py, text=money(v), anchor="e",
                           fill="#475569", font=("Microsoft YaHei", 9),
                           tags=("curve_y_tick",))

    coords = []
    for i, value in enumerate(vals):
        x = left+(right-left)*i/max(1, len(vals)-1)
        coords.extend((x, y(value)))
    end_x, end_y = coords[-2:]
    start_x, start_y = coords[:2]

    # The terminal guide line is BLUE and matches the exact end amount. It
    # runs from the y-axis up to the dedicated amount label beside the endpoint.
    canvas.create_line(left, end_y, right, end_y,
                       fill="#1681d0", dash=(6, 4), width=1.4,
                       tags=("curve_terminal_guide",))
    if len(coords) > 2:
        canvas.create_line(*coords, fill="#1665a7", width=2.5,
                           tags=("curve_series",))
    if len(points) <= 80:
        for x, py in zip(coords[::2], coords[1::2]):
            canvas.create_oval(x-2, py-2, x+2, py+2,
                               fill="#1665a7", outline="",
                               tags=("curve_point",))
    # Emphasise the exact current/last recorded value.
    canvas.create_oval(end_x-5, end_y-5, end_x+5, end_y+5,
                       fill="#1665a7", outline="white", width=1,
                       tags=("curve_terminal_dot",))
    start_label_y = min(bottom-15, max(top+15, start_y-23))
    canvas.create_text(start_x+10, start_label_y,
                       text="起点 " + money(points[0][1], precise=True),
                       anchor="w", fill="#14588a",
                       font=("Microsoft YaHei", 10, "bold"),
                       tags=("curve_start_amount",))

    # Give the end amount its own high-contrast tag in the otherwise unused
    # right margin. Its vertical position follows the endpoint, clamped so
    # that it never clips at the top or bottom of the graph.
    label_y = min(bottom-14, max(top+14, end_y))
    label_id = canvas.create_text(
        right+10, label_y,
        text=money(points[-1][1], precise=True),
        anchor="w", fill="white",
        font=("Microsoft YaHei", 11, "bold"),
        tags=("curve_end_amount",))
    bounds = canvas.bbox(label_id)
    if bounds is not None:
        x1, y1, x2, y2 = bounds
        backdrop = canvas.create_rectangle(
            x1-7, y1-4, min(width-4, x2+7), y2+4,
            fill="#1665a7", outline="#1665a7", width=1,
            tags=("curve_end_label_box",))
        canvas.tag_lower(backdrop, label_id)
    canvas.create_line(right+1, end_y, right+7, label_y,
                       fill="#1665a7", width=1.5,
                       tags=("curve_end_connector",))
    canvas.create_text(left, bottom+25, text=points[0][0][:10],
                       anchor="w", fill="#475569", tags=("curve_start_date",))
    if len(points) > 1:
        canvas.create_text(right, bottom+25, text=points[-1][0][:10],
                           anchor="e", fill="#475569",
                           tags=("curve_end_date",))
    # B220: click a point to read time, balance and win/loss vs the start.
    first = number(points[0][1])
    readout = []
    for (stamp, value), x, py in zip(points, coords[::2], coords[1::2]):
        lines = [str(stamp)[:16].replace("T", " ")]
        if absolute:
            lines.append("资金：$" + click_readout.money(value))
            lines.append(click_readout.outcome(number(value) - first))
        else:
            lines.append(click_readout.outcome(value))
        readout.append((x, py, lines))
    click_readout.attach(canvas, readout, (left, top, right, bottom))
