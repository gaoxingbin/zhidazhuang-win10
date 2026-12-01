"""102 收盘日志界面：使用独立记录文件，绝不调用账本写入接口。"""
import tkinter as tk
from tkinter import ttk, messagebox
from daily_close_log_102 import DailyCloseLog, wind, shown

class DailyCloseUI:
    def __init__(self, app, directory):
        self.app = app
        self.store = DailyCloseLog(directory)
        self.window = None
        from auto_close_164 import AutoClose164
        self.auto_close=AutoClose164(directory,self.store)

    def open(self):
        a = self.app
        if self.window is not None and self.window.winfo_exists():
            self.window.deiconify(); self.window.lift(); self.refresh(); return
        w = tk.Toplevel(a.root)
        self.window = w
        w.title("收盘日志｜每日真实资产、上下风与平均盈亏（仅记录）")
        w.geometry("1150x650")
        w.minsize(740, 460)
        w.transient(a.root)
        w.protocol("WM_DELETE_WINDOW", w.withdraw)
        body = ttk.Frame(w, padding=10)
        body.pack(fill="both", expand=True)
        ttk.Label(body, text="收盘日志", font=("Microsoft YaHei", 14, "bold")).pack(anchor="w")
        ttk.Label(body, text="连续两小时未新增有效牌局自动收盘，也可手动记录；只读取赌场真实账户余额，不计入虚拟资产、不影响任何原有计算。",
                  wraplength=1080, foreground="#475569").pack(anchor="w", pady=(2, 7))
        line = ttk.Frame(body); line.pack(fill="x", pady=4)
        ttk.Button(line, text="已收盘", command=self.record).pack(side="left")
        ttk.Button(line, text="刷新记录", command=self.refresh).pack(side="left", padx=8)
        self.current = tk.StringVar(value="—")
        ttk.Label(line, textvariable=self.current).pack(side="left", padx=10)
        ttk.Label(body, text="上风、下风都按相同方式对比；每口平均盈亏 = （今日真实资产－昨日真实资产）÷ 净口差变化绝对值；亏损显示负号、盈利显示正号，保留两位小数。均负高低仅比较绝对值。跨资金回合或口差不变不计算。",
                  foreground="#52606d", wraplength=1080).pack(anchor="w", pady=4)
        columns = [
            ("day","日期",94),("previous_balance","昨日资产",122),
            ("balance","今日资产",122),("balance_change","资金盈亏",112),
            ("previous_wind","昨日上下风",108),("today_wind","今日上下风",108),
            ("hand_change","净口差变化",98),("per_hand","每口平均",98),
            ("weighted_average","当日加权均负",112),("relation","均负高低",90)]
        table_area = ttk.Frame(body); table_area.pack(fill="both", expand=True)
        table_area.columnconfigure(0, weight=1); table_area.rowconfigure(0, weight=1)
        self.table = ttk.Treeview(table_area, columns=[x[0] for x in columns],
                                  show="headings", selectmode="browse", height=12)
        for key, caption, width in columns:
            self.table.heading(key, text=caption)
            self.table.column(key, width=width, minwidth=65, anchor="center", stretch=False)
        self.table.grid(row=0,column=0,sticky="nsew")
        vertical = ttk.Scrollbar(table_area,orient="vertical",command=self.table.yview)
        vertical.grid(row=0,column=1,sticky="ns")
        horizontal = ttk.Scrollbar(table_area,orient="horizontal",command=self.table.xview)
        horizontal.grid(row=1,column=0,sticky="ew")
        self.table.configure(yscrollcommand=vertical.set,xscrollcommand=horizontal.set)
        self.table.bind("<<TreeviewSelect>>", self.selected)
        ttk.Label(body,text="对比总结",font=("Microsoft YaHei",10,"bold")).pack(anchor="w",pady=(9,2))
        self.summary = tk.StringVar(value="—")
        ttk.Label(body,textvariable=self.summary,wraplength=1080,justify="left").pack(anchor="w",fill="x")
        ttk.Label(body,text="备注（选择日期后可填写并保存）").pack(anchor="w",pady=(10,3))
        notes = ttk.Frame(body);notes.pack(fill="x")
        self.note = tk.Text(notes,height=3,wrap="word");self.note.pack(side="left",fill="both",expand=True)
        ttk.Button(notes,text="保存备注",command=self.save_note).pack(side="left",padx=8)
        ttk.Label(body,text="注意：存取款也会改变真实账户余额。本日志是资金差额与口差的记录，不自动判断下注纯利润。",
                  foreground="#606a75",wraplength=1080).pack(anchor="w",pady=(6,0))
        self.commission_summary=ttk.Frame(body)
        self.commission_summary.pack(fill="x",pady=(8,0))
        self.commission_today=tk.StringVar(value="当天抽水：—")
        self.commission_total=tk.StringVar(value="历史累计抽水：—")
        self.commission_status=tk.StringVar(value="")
        for var in (self.commission_today,self.commission_total,self.commission_status):
            ttk.Label(self.commission_summary,textvariable=var,anchor="w").pack(fill="x")
        self.commission_details=ttk.Frame(body)
        self.commission_toggle=ttk.Button(body,text="抽水日期明细 ▸",command=self.toggle_commission_details)
        self.commission_toggle.pack(anchor="w")
        columns=("day","count","amount","average")
        self.commission_table=ttk.Treeview(self.commission_details,columns=columns,show="headings",height=5)
        for key,title in zip(columns,("日期","实际抽水口数","累计抽水","平均每口抽水")):
            self.commission_table.heading(key,text=title)
            self.commission_table.column(key,width=135,anchor="center")
        scroll=ttk.Scrollbar(self.commission_details,orient="vertical",command=self.commission_table.yview)
        self.commission_table.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right",fill="y")
        self.commission_table.pack(fill="both",expand=True)
        self.refresh()

    def toggle_commission_details(self):
        if self.commission_details.winfo_manager():
            self.commission_details.pack_forget()
            self.commission_toggle.configure(text="抽水日期明细 ▸")
        else:
            self.commission_details.pack(fill="x")
            self.commission_toggle.configure(text="抽水日期明细 ▾")
            self.refresh_commission()

    def observe_commission(self):
        a=self.app
        if not getattr(a,"view",None) or a.busy:
            return
        try:
            changed=self.auto_close.observe(a.view)
            self.auto_close_error=""
            if changed:
                self.refresh()
                self.refresh_capital_curves()
        except (OSError,ValueError,KeyError,TypeError,ArithmeticError) as exc:
            self.auto_close_error="自动收盘未保存："+str(exc)
        self.refresh_live_line()
        self.refresh_commission()

    def refresh_live_line(self):
        """213: keep the open window's live asset line current after each hand.
        Only this one text line is updated, so a note being typed is kept."""
        if self.window is None or not self.window.winfo_exists() or self.store.load_error:
            return
        view=getattr(self.app,"view",None)
        if not view or not hasattr(self,"current"):
            return
        try:
            stats=view["modification"]["current"]
            self.current.set("当前真实资产：" + shown(view["funds"]) +
                             "　" + wind(stats["diff"]) +
                             "　当前加权均负：" + str(stats["average"]))
        except (KeyError,TypeError,ValueError):
            pass

    def refresh_commission(self):
        if self.window is None or not self.window.winfo_exists() or not hasattr(self,"commission_today"):
            return
        from commission_stats_164 import now_local, Totals
        stats=getattr(self.app,"view",{}).get("commission",{})
        if not stats or stats.get("error"):
            self.commission_status.set("抽水统计暂不可用")
            return
        day=now_local().date().isoformat()
        today=stats["days"].get(day,Totals().view())
        def line(title,v):
            return f"{title}｜{v['count']}口｜抽水 ${v['amount']}｜口均 ${v['average']}"
        self.commission_today.set(line("当天抽水 "+day,today))
        self.commission_total.set(line("历史累计抽水",stats["total"]))
        unknown=stats["undated"]
        self.commission_status.set(getattr(self,"auto_close_error","") or
            (line("旧记录日期未核实（已计入历史总额）",unknown) if unknown["count"] else ""))
        if self.commission_details.winfo_manager():
            rows=list(stats["days"].items())
            if unknown["count"]:rows.append(("日期未记录",unknown))
            signature=repr(rows)
            if getattr(self,"_commission_signature",None)!=signature:
                self.commission_table.delete(*self.commission_table.get_children())
                for date,v in rows:
                    self.commission_table.insert("","end",values=(date,v["count"],v["amount"],v["average"]))
                self._commission_signature=signature

    def refresh(self):
        if self.window is None or not self.window.winfo_exists():return
        self.refresh_commission()
        if self.store.load_error:
            self.current.set(self.store.load_error)
            self.summary.set("读取有误，原文件不会被覆盖。")
            return
        view = getattr(self.app, "view", None)
        if view:
            stats=view["modification"]["current"]
            self.current.set("当前真实资产：" + shown(view["funds"]) +
                             "　" + wind(stats["diff"]) +
                             "　当前加权均负：" + str(stats["average"]))
        selected = self.table.selection()
        selected = selected[0] if selected else None
        self.table.delete(*self.table.get_children())
        rows = self.store.history()
        for row in rows:
            change=row["hand_change"]
            word="—" if change is None else ("改善+"+str(change) if change>0 else
                  "恶化"+str(change) if change<0 else "不变0")
            self.table.insert("","end",iid=row["day"],values=(
                row["day"],row["previous_balance"] or "—",row["balance"],
                row["balance_change"] if row["balance_change"] is not None else "—",
                row["previous_wind"] or "—",wind(row["diff"]),word,
                row["per_hand"] or "—",
                row["weighted_average"] or "—",row["relation"]))
        selected=selected if selected and self.table.exists(selected) else (rows[-1]["day"] if rows else None)
        if selected:
            self.table.selection_set(selected)
            self.table.focus(selected)
            self.table.see(selected)
            self.selected()
        else:
            self.summary.set("第一次收盘会保存今天的真实资产、上下风和加权均负作为比较基准。")
            self.note.delete("1.0","end")

    def selected(self, event=None):
        selection=self.table.selection() if self.table else ()
        if not selection:return
        row=next((r for r in self.store.history() if r["day"]==selection[0]),None)
        if row is None:return
        self.summary.set(row["explanation"])
        self.note.delete("1.0","end")
        self.note.insert("1.0",row.get("note",""))

    def record(self):
        a=self.app
        if a.busy or not getattr(a,"view",None):
            messagebox.showwarning("收盘日志","正在处理账目，请操作完成后再收盘。",parent=self.window)
            return
        c=a.view["modification"]["current"]
        info=("确认今天工作已结束并手动收盘？\n\n真实赌场资产：" +
              shown(a.view["funds"]) + "\n当前：" + wind(c["diff"]) +
              "\n当前加权均负：" + str(c["average"]) +
              "\n\n收盘只存入独立日志，不修改下注、资金和回合。")
        if not messagebox.askyesno("确认已收盘",info,parent=self.window):return
        try:
            saved=self.store.close(a.view)
        except (OSError,ValueError) as exc:
            messagebox.showerror("收盘失败",str(exc),parent=self.window);return
        self.refresh()
        self.refresh_capital_curves()
        self.table.selection_set(saved["day"])
        self.table.see(saved["day"])
        self.selected()
        messagebox.showinfo("收盘成功","日期："+saved["day"]+"\n"+saved["explanation"],parent=self.window)

    def record_now(self):
        a=self.app
        if a.busy or not getattr(a,"view",None):
            # 213: say why the click did nothing instead of ignoring it.
            if getattr(a,"notice",None) is not None:
                a.notice.set("正在保存账目，请稍候再点“手动收盘”。")
            return
        try:
            saved=self.store.close(a.view)
        except (OSError,ValueError) as exc:
            messagebox.showerror("收盘失败",str(exc),parent=a.root)
            return
        self.refresh()
        self.refresh_capital_curves()
        a.notice.set("已保存收盘日志 " + saved["day"])

    def refresh_capital_curves(self):
        curves = getattr(self.app, "daily_capital_curves", None)
        if curves is not None:
            curves.refresh_open_windows()

    def save_note(self):
        selected=self.table.selection() if self.table else ()
        if not selected:
            messagebox.showwarning("收盘日志","请先选择已经收盘的日期。",parent=self.window);return
        try:
            self.store.save_note(selected[0],self.note.get("1.0","end-1c"))
        except (OSError,ValueError) as exc:
            messagebox.showerror("保存备注失败",str(exc),parent=self.window);return
        messagebox.showinfo("保存成功","当天备注已保存，真实账户和任何计算没有变化。",parent=self.window)
