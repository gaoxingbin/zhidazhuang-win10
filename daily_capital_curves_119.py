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
        title="历史资金曲线图" if historical else "当前回合资金曲线图"
        if historical in self.windows and self.windows[historical][0].winfo_exists():
            w,refresh=self.windows[historical]
            w.deiconify();w.lift();refresh();return
        w=tk.Toplevel(self.app.root)
        w.title(title);w.geometry("940x600");w.minsize(570,370)
        body=ttk.Frame(w,padding=10);body.pack(fill="both",expand=True)
        bar=ttk.Frame(body);bar.pack(fill="x")
        ttk.Label(bar,text=title,font=("Microsoft YaHei",13,"bold")).pack(side="left")
        info=tk.StringVar(value="")
        canvas=tk.Canvas(body,bg="white",highlightthickness=0)
        ttk.Label(body,text="只读取每日收盘真实资产差额（包含存取款，不等于纯下注利润）；首次收盘作零点。手动结束曲线回合，不改变原资金结算。",wraplength=850).pack(anchor="w",pady=6)
        ttk.Label(body,textvariable=info,wraplength=850).pack(anchor="w")
        canvas.pack(fill="both",expand=True)
        archived=ttk.Combobox(bar,state="readonly",width=30) if historical else None
        options=[]
        def refresh(event=None):
            if not w.winfo_exists():return
            try:
                if self.daily.load_error:raise ValueError(self.daily.load_error)
                current,history,rounds=CurveRounds(self.directory).series(self.daily.rows)
                points=history if historical else current
                if historical:
                    choices=["全部历史（连续累计）"]+[f"第{i+1}回合｜{a['closed_at'][:10]}至{b['closed_at'][:10]}" for i,(a,b,_) in enumerate(rounds)]
                    old=archived.get()
                    if list(archived["values"])!=choices:archived.configure(values=choices)
                    if old not in choices:archived.current(0)
                    elif archived.current()>0:points=rounds[archived.current()-1][2]
                draw_curve(canvas,points)
                info.set(("已归档曲线回合："+str(len(rounds))+"　" if historical else "当前曲线回合："+str(len(rounds)+1)+"　")+
                         ("累计资产变化："+shown(points[-1][1],sign=True)+"　记录数："+str(len(points)) if points else "暂无每日收盘记录"))
            except (OSError,ValueError,KeyError,TypeError) as exc:
                canvas.delete("all");info.set("读取失败，原数据未修改："+str(exc))
        def finish():
            if self.app.busy or not getattr(self.app,"view",None):return
            if not messagebox.askyesno("结束曲线回合","只归档当前曲线并从零开始下一曲线回合，不改变真实资产、下注和原资金结算。确认？",parent=w):return
            try:
                if self.daily.load_error:raise ValueError(self.daily.load_error)
                CurveRounds(self.directory).finish(self.daily.rows,self.app.view["funds"])
            except (OSError,ValueError,KeyError,TypeError) as exc:
                messagebox.showerror("未归档",str(exc),parent=w);return
            for other,fn in list(self.windows.values()):
                if other.winfo_exists():fn()
        if historical:
            archived.pack(side="left",padx=8)
            archived.bind("<<ComboboxSelected>>",refresh)
        else:
            ttk.Button(bar,text="结束曲线回合",command=finish).pack(side="left",padx=8)
        ttk.Button(bar,text="刷新",command=refresh).pack(side="left",padx=8)
        canvas.bind("<Configure>",refresh)
        self.windows[historical]=(w,refresh)
        refresh()

def draw_curve(canvas,points):
    canvas.delete("all")
    width=max(200,canvas.winfo_width());height=max(160,canvas.winfo_height())
    if not points:
        canvas.create_text(width/2,height/2,text="暂无有效收盘记录");return
    vals=[float(v) for _,v in points];low=min(0,*vals);high=max(0,*vals)
    pad=max(1,(high-low)*0.1);low-=pad;high+=pad
    left,right,top,bottom=84,width-25,23,height-42
    def y(v):return top+(high-v)/(high-low)*(bottom-top)
    canvas.create_line(left,y(0),right,y(0),fill="#64748b",dash=(4,3))
    canvas.create_text(left-8,y(0),text="0",anchor="e")
    for v in (low,high):canvas.create_text(left-8,y(v),text=f"{v:,.0f}",anchor="e")
    coords=[]
    for i,value in enumerate(vals):
        x=left+(right-left)*i/max(1,len(vals)-1);coords.extend((x,y(value)))
    if len(coords)>2:canvas.create_line(*coords,fill="#1665a7",width=2)
    if len(points)<=80:
        for x,z in zip(coords[::2],coords[1::2]):canvas.create_oval(x-2,z-2,x+2,z+2,fill="#1665a7",outline="")
    canvas.create_text(left,bottom+18,text=points[0][0][:10],anchor="w")
    if len(points)>1:canvas.create_text(right,bottom+18,text=points[-1][0][:10],anchor="e")
