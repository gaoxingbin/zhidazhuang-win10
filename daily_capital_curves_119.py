"""B119: daily-close real-balance curves, independent of the wagering ledger."""
from datetime import datetime
from pathlib import Path
from decimal import Decimal
import json
import os
import tempfile
import tkinter as tk
from tkinter import ttk, messagebox
from daily_close_log_102 import number, shown
from capital_curve_corrections_139 import (
    CapitalCurveEdits, raw_segments, corrected_segments,
    combined_history, validate_amount,
)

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

class DailyCapitalCurves:
    def __init__(self, app, daily, directory):
        self.app=app
        self.daily=daily
        self.directory=directory
        self.windows={}

    def open(self, historical=False):
        title = "历史资金曲线图" if historical else "当前回合资金曲线图"
        if historical in self.windows and self.windows[historical][0].winfo_exists():
            w, refresh = self.windows[historical]
            w.deiconify()
            w.lift()
            refresh(force_fields=True)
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

        # Only curve-local figures are edited. Raw account, daily-close records
        # and wager/settlement fields are intentionally never written here.
        balance_bar = ttk.Frame(body)
        balance_bar.pack(fill="x", pady=(9, 4))
        start_var = tk.StringVar()
        current_var = tk.StringVar()
        start_label = "历史起始资金" if historical else "本回合起始资金"
        end_label = "历史最新资金" if historical else "本回合现在资金"
        ttk.Label(balance_bar, text=start_label).pack(side="left")
        start_entry = ttk.Entry(balance_bar, width=16, textvariable=start_var)
        start_entry.pack(side="left", padx=(4, 16))
        ttk.Label(balance_bar, text=end_label).pack(side="left")
        end_entry = ttk.Entry(balance_bar, width=16, textvariable=current_var)
        end_entry.pack(side="left", padx=(4, 12))

        ttk.Label(
            body, text="输入实际金额，点「保存金额修正」即可重新绘图；"
                       "每日新收盘记录自动延续增减。修改只影响本资金曲线，"
                       "原始每日收盘日志、下注账本、真实资产和结算均不改变。",
            wraplength=980, foreground="#475569",
        ).pack(anchor="w", pady=(1, 6))
        info = tk.StringVar(value="")
        ttk.Label(body, textvariable=info, wraplength=990).pack(anchor="w")
        canvas = tk.Canvas(body, bg="white", highlightthickness=0)
        canvas.pack(fill="both", expand=True)
        shown_values = {"selection": None, "start": "", "now": ""}
        selected_data = {"start_segment": None, "end_segment": None}

        def refresh(event=None, force_fields=False):
            if not w.winfo_exists():
                return
            try:
                if self.daily.load_error:
                    raise ValueError(self.daily.load_error)
                source = CurveRounds(self.directory)
                raw = raw_segments(self.daily.rows, source)
                edits = CapitalCurveEdits(self.directory)
                segments = corrected_segments(raw, edits)
                if not segments:
                    selected_data["start_segment"] = None
                    selected_data["end_segment"] = None
                    draw_curve(canvas, [], absolute=True)
                    info.set("尚无每日收盘记录；首次收盘后可填写起始资金与现在资金。")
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
                        first_seg, last_seg = segments[0], segments[-1]
                        display_label = "全部历史"
                    else:
                        first_seg = last_seg = segments[selected-1]
                        points = first_seg["points"]
                        display_label = f"已归档第{selected}回合"
                else:
                    first_seg = last_seg = segments[-1]
                    points = last_seg["points"]
                    display_label = f"当前第{len(segments)}回合"
                selected_data["start_segment"] = first_seg
                selected_data["end_segment"] = last_seg
                first = points[0][1]
                last = points[-1][1]
                delta = last - first
                draw_curve(canvas, points, absolute=True)
                info.set(
                    f"{display_label}｜起始资金：{shown(first)}｜"
                    f"现在/结束资金：{shown(last)}｜"
                    f"累计资金变化：{shown(delta, sign=True)}｜"
                    f"记录点：{len(points)}｜已归档回合：{len(segments)-1}"
                )
                selection = (historical, archived.current() if historical else 0,
                             first_seg["key"], last_seg["key"])
                focused = w.focus_get()
                user_editing = focused in (start_entry, end_entry)
                unchanged = (start_var.get() == shown_values["start"] and
                             current_var.get() == shown_values["now"])
                if force_fields or selection != shown_values["selection"] or (
                        not user_editing and unchanged):
                    start_var.set(shown(first))
                    current_var.set(shown(last))
                    shown_values.update(selection=selection,
                                        start=start_var.get(), now=current_var.get())
            except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
                canvas.delete("all")
                info.set("曲线读取失败，原数据未修改：" + str(exc))

        def save_corrected_amounts():
            if self.app.busy:
                messagebox.showwarning("资金曲线", "账目正在处理，请稍后再修改。", parent=w)
                return
            try:
                # Reload source immediately before editing in case new daily-close
                # records were saved while the window remained open.
                if self.daily.load_error:
                    raise ValueError(self.daily.load_error)
                source = CurveRounds(self.directory)
                raw = raw_segments(self.daily.rows, source)
                edits = CapitalCurveEdits(self.directory)
                segments = corrected_segments(raw, edits)
                if not segments:
                    raise ValueError("请先保存一次每日收盘记录作为曲线起点")
                if historical:
                    selection = archived.current()
                    start_seg = segments[0] if selection <= 0 else segments[selection-1]
                    end_seg = segments[-1] if selection <= 0 else segments[selection-1]
                else:
                    start_seg = end_seg = segments[-1]
                starting = validate_amount(start_var.get())
                ending = validate_amount(current_var.get())
                explanation = (
                    f"起始资金：{shown(starting)}\n"
                    f"现在/结束资金：{shown(ending)}\n\n"
                    "修改只作用于资金曲线显示，不更改实际资金账本、"
                    "原始收盘日志、下注及结算。保存后会重新绘图，确认？")
                if not messagebox.askyesno("保存资金曲线金额修正",
                                           explanation, parent=w):
                    return
                edits.save(start_seg["key"], end_seg["key"], starting, ending,
                           end_seg["raw_current"], end_seg["anchor_at"])
            except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
                messagebox.showerror("资金曲线金额未保存", str(exc), parent=w)
                return
            for other, fn in list(self.windows.values()):
                if other.winfo_exists():
                    fn(force_fields=True)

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
                    fn(force_fields=True)

        ttk.Button(balance_bar, text="保存金额修正",
                   command=save_corrected_amounts).pack(side="left", padx=4)
        if historical:
            archived.bind("<<ComboboxSelected>>",
                          lambda event: refresh(event, force_fields=True))
        else:
            ttk.Button(bar, text="结束曲线回合", command=finish).pack(side="left", padx=8)
        ttk.Button(bar, text="刷新", command=lambda: refresh(force_fields=True)).pack(
            side="left", padx=8)
        canvas.bind("<Configure>", refresh)
        self.windows[historical] = (w, refresh)
        refresh(force_fields=True)

def draw_curve(canvas,points,absolute=False):
    canvas.delete("all")
    width=max(200,canvas.winfo_width());height=max(160,canvas.winfo_height())
    if not points:
        canvas.create_text(width/2,height/2,text="暂无有效收盘记录");return
    vals=[float(v) for _,v in points]
    reference = vals[0] if absolute else 0
    low=min(reference,*vals);high=max(reference,*vals)
    pad=max(1,(high-low)*0.1);low-=pad;high+=pad
    left,right,top,bottom=84,width-25,23,height-42
    def y(v):return top+(high-v)/(high-low)*(bottom-top)
    canvas.create_line(left,y(reference),right,y(reference),fill="#64748b",dash=(4,3))
    canvas.create_text(left-8,y(reference),
                       text=f"{reference:,.2f}" if absolute else "0",anchor="e")
    for v in (low,high):canvas.create_text(left-8,y(v),text=f"{v:,.2f}" if absolute else f"{v:,.0f}",anchor="e")
    coords=[]
    for i,value in enumerate(vals):
        x=left+(right-left)*i/max(1,len(vals)-1);coords.extend((x,y(value)))
    if len(coords)>2:canvas.create_line(*coords,fill="#1665a7",width=2)
    if len(points)<=80:
        for x,z in zip(coords[::2],coords[1::2]):canvas.create_oval(x-2,z-2,x+2,z+2,fill="#1665a7",outline="")
    canvas.create_text(left,bottom+18,text=points[0][0][:10],anchor="w")
    if len(points)>1:canvas.create_text(right,bottom+18,text=points[-1][0][:10],anchor="e")
