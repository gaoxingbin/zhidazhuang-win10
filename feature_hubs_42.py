"""81858-42: two numbered, foldable feature hubs. Presentation only.

Every action delegates to an existing 41 controller/UI method. This module never
writes accounting data directly, recalculates a stake, or modifies a round boundary.
"""
from tkinter import ttk, simpledialog
from decimal import Decimal
from display_rounding import whole

CURRENT = [
 ("当前资金回合总览", [
  ("资金回合编号、状态、起始口号和有效口数", None),
  ("普通庄闲回合与资金回合分别计数", None),
  ("手动结束当前资金回合（先确认）", "money_end")]),
 ("B/P录入与本口操作", [
  ("庄B、闲P及下一注继续在主界面录入", None),
  ("和局T：不计有效口数", "tie"),
  ("下一口重开普通回合（切换开关）", "next_round"),
  ("保存四档手动注码", "save_tiers")]),
 ("庄闲统计与胜率", [
  ("当前庄口数、闲口数、庄闲差与胜率", None),
  ("本资金回合最大下风和最大上风（分别记录）", None)]),
 ("真实盈亏与做盘盈亏", [
  ("真实下注盈亏、做盘虚拟盈亏分别显示", None),
  ("虚拟追加绝不进入真实资金余额", None)]),
 ("当前账户资产与资金操作", [
  ("本回合资产、初始账户资产及已借备忘", "assets"),
  ("真实资金存入／取出", "cash"),
  ("调整初始账户资金（保留历史盈亏）", "initial")]),
 ("本回合最大动用资产", [
  ("本资金回合最高实际占用资金", None),
  ("虚拟追加不计入真实动用资产", None)]),
 ("可动用注码数", [
  ("剩余真实资产、真实平均输及可动用注数", None),
  ("本回合最大可动用注数和峰值真实平均输", None),
  ("设置真实总资产与可动用注数", "reserve")]),
 ("加权平均负", [
  ("当前加权平均负和本回合最大值", None),
  ("查看均负历史与四档注码保存", "average")]),
 ("动态下注", [
  ("注码动态六档：90%／80%／70%／60%／50%／40%", "count_dynamic"),
  ("资金动态十三档：×1.3至×2.5", "amount_dynamic"),
  ("可选择模式与档位；主界面显示相邻三档", None)]),
 ("虚拟追加管理", [
  ("自动累计、手动累计及合计（各算一次）", None),
  ("新增一笔手动虚拟追加", "virtual_add"),
  ("修改当前手动累计追加", "virtual_edit_total"),
  ("清零手动虚拟追加", "virtual_zero"),
  ("修改当前自动累计追加", "virtual_edit_auto"),
  ("清零自动虚拟追加", "virtual_zero_auto"),
  ("重新做盘（仅虚拟）", "virtual_reset"),
  ("逐笔查询／修改／删除移至历史集锦第7项", None)]),
 ("预盈设置与B9比例追加", [
  ("前20口预盈分档与自动累计追加", None),
  ("调整当前预盈目标", "goal"),
  ("B9比例追加、各节点记录及起始注", "b9")]),
 ("本回合待追回目标", [
  ("资金目标、真实已实现盈亏、剩余待追回目标", None),
  ("按第41版实际结算规则显示，不改动结算", None)]),
 ("下一口输赢预览", [
  ("假如下一口赢／输后的金额及平均负", None),
  ("计算预览（不记录真实下注）", "preview")]),
 ("本回合计时与时薪", [
  ("每小时有效口数、折算时间及真实时薪", None),
  ("设置每小时口数", "clock_rate"),
  ("结束普通计时回合", "clock_end"),
  ("设置时薪统计阶段口速", "wage_rate")]),
 ("当前庄闲回归进度", [
  ("当前回归峰值、有效口数及回归进展", None),
  ("完整50%／100%回归明细在历史集锦第4项", None)]),
 ("定盘令、界面与运行状态", [
  ("编辑／保存三条定盘令", "discipline"),
  ("窗口放大／还原", "zoom"),
  ("查看当前备份及运行状态", "status")])
]
HISTORY = [
 ("历史资金回合总表", [
  ("按资金回合查询结束口号、结束类型、总口数与结算", None),
  ("资金回合历史综合明细表", "money_table")]),
 ("历史资金回合极值记录", [
  ("最大下风／上风、最大动用资产、最大加权平均负", None),
  ("最大可动用注数及当时的真实平均输依据", None),
  ("这些值随每次资金回合结束保存在历史中", None)]),
 ("历史动态下注与注码档位", [
  ("历史所选资金动态、注码动态时间线", None),
  ("历史四档手动注码与最大均负记录", "average"),
  ("旧版缺失的选择时间线标为未记录", None)]),
 ("历史庄闲回归50%及100%", [
  ("每轮峰值、到峰值口数和时间", None),
  ("峰值到50%及100%的口数与时间", None),
  ("查看排序、分页与完整回归明细", "recovery")]),
 ("已结算普通庄闲回合", [
  ("普通回合真实盈亏、结束类型、回合口数与结算资金", None),
  ("查看普通回合历史（与资金回合区别）", "rounds")]),
 ("历史累计统计总览", [
  ("历史总口数、庄闲比例、胜率、累计盈亏", None),
  ("零轴回归、已结算回合、账户资产", None),
  ("打开完整历史总览", "overview")]),
 ("历史虚拟追加逐笔记录", [
  ("逐笔追加编号、归属回合、原始回合、会话、金额、登记时间", None),
  ("查询全部历史、修改所选单笔、删除所选记录", "virtual_history")]),
 ("历史自动虚拟追加与预盈", [
  ("原有20口追加节点、B9比例补差与历史虚拟目标", None),
  ("不反推旧版未记录的逐笔时间线", None)]),
 ("历史计时与时薪", [
  ("时薪阶段、综合时薪和已结束计时回合", None),
  ("查看所有原有计时与时薪详细统计", "details")]),
 ("历史真实资金与结算", [
  ("累计存取、历史账户余额、结算资金", None),
  ("原有资金回合结算不因改界面而改变", None)]),
 ("B/P逐口历史与批次查询", [
  ("按批次定位历史记录", "batch"),
  ("选择全部当前显示的B/P记录", "select_all"),
  ("原始逐口记录继续在主界面下方列表显示", None)]),
 ("历史区间真实盈亏查询", [
  ("指定起止口号，查询真实净盈亏及每口平均", "interval"),
  ("下方B/P表拖选并右键，可查询盈亏与平均赢输", None)]),
 ("日期流水与分期统计", [
  ("按日期、流水期查询逐口流水与每日流水", "turnover"),
  ("原有结束旧期、开始新期、导出明细功能全部保留", None)]),
 ("历史曲线与图表", [
  ("历史资金、回合盈亏、庄闲差、胜率与最近30局曲线", "charts"),
  ("资金回合最大动用和时薪曲线沿用原统计窗口", None)]),
 ("历史记录更正与撤销", [
  ("按全局口号更正牌面／注额（先备份）", "correct"),
  ("修改选中的B/P记录", "edit"),
  ("删除选中的B/P记录", "delete"),
  ("撤销最近N口", "undo")]),
 ("历史导入、导出、备份与安全", [
  ("导出完整历史记录", "export"),
  ("自动导入旧版完整账本", "import_auto"),
  ("选择旧版数据文件导入", "import_file"),
  ("完整导出／备份", "backup"),
  ("恢复备份", "restore"),
  ("自动自检", "check"),
  ("重试失败备份", "retry"),
  ("兼容查看原25条详细说明与统计", "legacy")])
]
assert len(CURRENT) == len(HISTORY) == 16

class FeatureHubs42:
    def __init__(self, app, left, right):
        self.app = app
        self.windows = {}
        self.groups = {}
        self.summary_vars = {}
        self.buttons = {}
        style = ttk.Style(app.root)
        style.configure("Feature42.TButton", font=("Microsoft YaHei", 10, "bold"), padding=(5, 2))
        for side, parent, title in (
            ("current", left, "当前回合指标与功能集锦"),
            ("history", right, "历史回合指标与功能集锦"),
        ):
            button = ttk.Button(parent, text=title+" ▸", style="Feature42.TButton",
                                command=lambda key=side:self.toggle(key))
            button.pack(side="left" if side == "current" else "right", padx=2)
            self.buttons[side] = button
            app.action_widgets.append(button)

    def toggle(self, side):
        window = self.windows.get(side)
        if window and window.winfo_exists():
            if window.state() != "withdrawn":
                window.withdraw()
                self.buttons[side].configure(text=("当前回合指标与功能集锦" if side=="current" else "历史回合指标与功能集锦")+" ▸")
            else:
                window.deiconify()
                window.lift()
                self.buttons[side].configure(text=("当前回合指标与功能集锦" if side=="current" else "历史回合指标与功能集锦")+" ▾")
                self.refresh()
            return
        self._build(side)
        self.refresh()

    def _build(self, side):
        a = self.app
        title = "当前回合指标与功能集锦" if side=="current" else "历史回合指标与功能集锦"
        win = a.tk.Toplevel(a.root)
        self.windows[side] = win
        win.title("只打庄81858-42｜"+title if __import__("edition").DIRECTION=="B" else "只打闲81858-42｜"+title)
        win.geometry("820x690")
        win.minsize(525,420)
        win.transient(a.root)
        win.protocol("WM_DELETE_WINDOW",lambda:self.toggle(side))
        outer=ttk.Frame(win,padding=8)
        outer.pack(fill="both",expand=True)
        top=ttk.Frame(outer)
        top.pack(fill="x",pady=(0,6))
        ttk.Label(top,text=title,font=("Microsoft YaHei",14,"bold")).pack(side="left")
        ttk.Button(top,text="全部收起",command=lambda:self._expand_all(side,False)).pack(side="right",padx=4)
        ttk.Button(top,text="全部展开",command=lambda:self._expand_all(side,True)).pack(side="right",padx=4)
        ttk.Label(outer,text="点击每项前的三角形展开子指标或操作。资金与历史的计算口径保持第41版不变。",
                  foreground="#586474").pack(anchor="w",pady=(0,5))
        body_frame=ttk.Frame(outer)
        body_frame.pack(fill="both",expand=True)
        canvas=a.tk.Canvas(body_frame,highlightthickness=0)
        scroller=ttk.Scrollbar(body_frame,orient="vertical",command=canvas.yview)
        canvas.configure(yscrollcommand=scroller.set)
        canvas.pack(side="left",fill="both",expand=True)
        scroller.pack(side="right",fill="y")
        body=ttk.Frame(canvas,padding=(2,2))
        item=canvas.create_window((0,0),window=body,anchor="nw")
        body.bind("<Configure>",lambda _:canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>",lambda e:canvas.itemconfigure(item,width=e.width))
        self.groups[side]=[]
        data=CURRENT if side=="current" else HISTORY
        for i,(name,details) in enumerate(data):
            row=ttk.Frame(body)
            row.pack(fill="x",pady=2)
            line=ttk.Frame(row)
            line.pack(fill="x")
            heading=ttk.Button(line,text=f"{i+1:02d}. {name} ▸",style="Feature42.TButton")
            heading.pack(side="left",anchor="w")
            var=a.tk.StringVar(value="—")
            ttk.Label(line,textvariable=var,foreground="#56616b",font=("Microsoft YaHei",9),
                      anchor="e").pack(side="right",padx=5)
            self.summary_vars[side,i]=var
            detail_frame=ttk.Frame(row,padding=(26,5,5,6))
            for n,(desc,action) in enumerate(details,1):
                text=f"{n}）{desc}"
                if action:
                    btn=ttk.Button(detail_frame,text=text,
                                   command=lambda key=action:self._run(key))
                    btn.pack(anchor="w",fill="x",pady=2)
                    a.action_widgets.append(btn)
                else:
                    ttk.Label(detail_frame,text=text,wraplength=715,
                              foreground="#475569").pack(anchor="w",fill="x",pady=2)
            def fold(frame=detail_frame,button=heading,prefix=f"{i+1:02d}. {name}"):
                if frame.winfo_manager():
                    frame.pack_forget()
                    button.configure(text=prefix+" ▸")
                else:
                    frame.pack(fill="x",pady=(1,3))
                    button.configure(text=prefix+" ▾")
            heading.configure(command=fold)
            ttk.Separator(row,orient="horizontal").pack(fill="x",pady=(4,0))
            self.groups[side].append((detail_frame,heading,name))
        def wheel(e):
            if e.delta:
                canvas.yview_scroll(-1 if e.delta>0 else 1,"units")
            return "break"
        def bind_wheel(widget):
            if not isinstance(widget,ttk.Scrollbar):
                widget.bind("<MouseWheel>",wheel,add="+")
            for child in widget.winfo_children():
                bind_wheel(child)
        bind_wheel(body)
        win.deiconify()
        win.lift()
        self.buttons[side].configure(text=title+" ▾")

    def _expand_all(self,side,expand):
        for i,(frame,button,name) in enumerate(self.groups.get(side,[]),1):
            if expand and not frame.winfo_manager():
                frame.pack(fill="x",pady=(1,3))
            elif not expand and frame.winfo_manager():
                frame.pack_forget()
            button.configure(text=f"{i:02d}. {name} "+("▾" if expand else "▸"))

    def refresh(self):
        if not hasattr(self.app,"view"):
            return
        v=self.app.view
        mod=v["modification"]
        c=mod["current"]
        h=mod["history"]
        s=v["state"]
        virtual=v["virtual"]
        reserve=c["reserve"]
        selected=getattr(getattr(self.app.modification_ui,"dynamic_panel",None),"selected",{}) or {}
        def m(x):return whole(x)
        pending=max(Decimal("0"),Decimal(c["money_goal"])-Decimal(c["money_profit"]))
        cp=[
          f'第{c["money_number"]}资金回合｜{c["money_hands"]}口',
          f'总有效{s["S"]}口｜主界面录牌',
          f'当前差{c["diff"]}｜下风峰值{abs(c["money_max_downwind"])}口',
          f'真实{m(c["money_profit"])}｜做盘{m(virtual["combined_profit"])}',
          f'真实资产{m(v["funds"])}',
          f'最高动用{m(c["max_assets"])}',
          f'剩余{m(reserve["remaining"])}｜{selected.get("capacity","—")}注',
          f'均负{m(c["average"])}｜峰值{m(c["max_average"])}',
          f'所选注额{m(selected.get("stake"))}',
          f'手动{m(virtual["manual_added"])}／自动{m(virtual["auto_added"])}',
          f'自动追加{len(c["b9"]["rows"])}个B9节点',
          f'尚待追回{m(pending)}',
          '输赢模拟，不计真实口数',
          f'每小时{mod["settings"]["clock.rate"]}口',
          f'回归峰值{c["return_current"]["peak"]}口',
          '当前运行状态及界面设置'
        ]
        hp=[
          f'已结束{len(c["money_rounds"])}个资金回合',
          '历史资金极值可按回合核对',
          '历史选择档位按原记录保存',
          f'庄闲回归{len(mod["recovery"]["rows"])}轮',
          '普通庄闲回合查询',
          f'历史总有效{s["S"]}口',
          '逐笔虚拟追加可查询及更正',
          'B9节点及历史目标',
          f'综合时薪{m(mod["wage_total"]["hourly"])}',
          f'当前真实资金{m(v["funds"])}',
          f'当前批次{v["input_batch"]}',
          '仅使用真实已结算下注',
          '历史流水、日期及分期',
          '历史资金与统计曲线',
          '修改前备份并重算',
          '完整数据备份与自检'
        ]
        for side,values in (("current",cp),("history",hp)):
            for i,value in enumerate(values):
                var=self.summary_vars.get((side,i))
                if var:var.set(str(value))

    def _run(self,code):
        a=self.app
        if not a.controller or a.busy:
            return
        ui=a.modification_ui
        direct={
            "money_end":a.manual_finish_money_round,"tie":lambda:a.record("T"),
            "save_tiers":a.save_tiers,"cash":a.cash,"initial":a.initial,
            "reserve":ui.toggle_reserve,"average":ui.toggle_average_history,
            "count_dynamic":ui.dynamic_panel.toggle_count,
            "amount_dynamic":ui.dynamic_panel.toggle_amount,
            "virtual_add":a.quick_add_virtual,"virtual_edit_total":a.edit_virtual_total,
            "virtual_zero":a.zero_virtual_total,"virtual_reset":a.reset_virtual,
            "virtual_edit_auto":a.edit_auto_virtual_total,"virtual_zero_auto":a.zero_auto_virtual_total,
            "b9":ui.open_b9,"preview":a.preview,"clock_end":ui.end_clock,
            "wage_rate":ui.wage_rate,"discipline":ui.toggle_discipline,
            "rounds":a.rounds,"overview":a.overview,"recovery":ui.open_recovery,
            "virtual_history":a.virtual_history,"turnover":a.turnover,
            "charts":a.graph,"correct":a.correct_history,
            "edit":a.edit_selected,"delete":a.delete_selected,"undo":a.undo_recent,
            "select_all":a.select_all,"export":a.export,
            "import_auto":a.import_complete,"import_file":lambda:a.import_complete(True),
            "backup":a.backup,"restore":a.restore_backup,
            "check":a.check,"retry":a.retry,
            "details":ui.open_details
        }
        if code in direct:
            direct[code]()
        elif code=="assets":
            if a.current_assets_window.state()=="withdrawn":
                a.current_assets_button.invoke()
            else:
                a.current_assets_window.lift()
        elif code=="zoom":
            a.zoom_button.invoke()
        elif code=="next_round":
            a.manual.set(not a.manual.get())
            a.messagebox.showinfo("下一口重开回合",
                "已启用：下一口将重开普通回合。" if a.manual.get() else "已关闭：下一口不主动重开普通回合。")
        elif code=="goal":
            value=simpledialog.askstring("设置预盈目标","请输入当前系统预盈目标：",
                    initialvalue=a.view["modification"]["settings"]["current.goal"],
                    parent=self.windows.get("current"))
            if value is not None:
                ui.save_setting("current.goal",value)
        elif code=="clock_rate":
            value=simpledialog.askstring("回合计时","一小时等于多少有效口：",
                    initialvalue=ui.clock_rate.get(),parent=self.windows.get("current"))
            if value is not None:
                ui.clock_rate.set(value)
                ui.save_setting("clock.rate",value)
        elif code=="status":
            a.messagebox.showinfo("运行状态",a.notice.get(),parent=self.windows.get("current"))
        elif code=="batch":
            value=simpledialog.askinteger("历史批次查询","输入批次编号：",minvalue=1,
                        initialvalue=int(a.batch.get()),parent=self.windows.get("history"))
            if value is not None:
                a.batch.set(str(value))
                a.query_batch()
                a.root.lift()
        elif code=="interval":
            start=simpledialog.askinteger("历史区间查询","请输入起始全局口号：",minvalue=1,
                                         parent=self.windows.get("history"))
            if start is None:return
            end=simpledialog.askinteger("历史区间查询","请输入结束全局口号：",
                                       minvalue=start,parent=self.windows.get("history"))
            if end is None:return
            def done(data):
                a.messagebox.showinfo("真实盈亏区间",
                    f'第{data["start"]}—{data["end"]}口｜实际{data["count"]}口\n'
                    f'真实净盈亏：{whole(data["profit"])}\n'
                    f'每口平均：{whole(data["average"])}',parent=self.windows.get("history"))
            a.submit(lambda:a.controller.modification.interval(start,end),done,"正在查询真实盈亏区间……")
        elif code=="money_table":
            self._money_table()
        elif code=="legacy":
            old=a.tools_popup
            old.deiconify()
            old.lift()
            a.more_canvas.yview_moveto(0)
        self.refresh()

    def _money_table(self):
        a=self.app
        rows=list(a.view["modification"]["current"]["money_rounds"])
        win=a.tk.Toplevel(a.root)
        win.title("历史资金回合综合明细｜81858-42")
        win.geometry("1120x620")
        frame=ttk.Frame(win,padding=8)
        frame.pack(fill="both",expand=True)
        ttk.Label(frame,text="资金回合历史（不同于庄闲归零回合）。双击一行看完整极值。",
                  font=("Microsoft YaHei",11,"bold")).pack(anchor="w",pady=5)
        keys=("number","type","hands","end","real_profit","virtual_goal","unrecovered_goal","max_downwind","max_upwind","max_assets","max_average","max_capacity")
        headers=("资金回合","结束类型","有效口数","结束口号","真实净盈亏","虚拟目标","未追回","最大下风","最大上风","最大动用资产","最大均负","最大可动用注数")
        pane=ttk.Frame(frame)
        pane.pack(fill="both",expand=True)
        tree=ttk.Treeview(pane,columns=keys,show="headings")
        for k,name in zip(keys,headers):
            tree.heading(k,text=name)
            tree.column(k,width=100,anchor="e",stretch=False)
        for index,row in enumerate(rows):
            values=[]
            for key in keys:
                value=row.get(key)
                if key=="type":value="手动" if value=="manual" else "自动"
                elif key in ("real_profit","virtual_goal","unrecovered_goal","max_assets","max_average"):value=whole(value)
                elif value is None:value="未记录"
                values.append(value)
            tree.insert("","end",iid=str(index),values=values)
        tree.grid(row=0,column=0,sticky="nsew")
        scroll=ttk.Scrollbar(pane,orient="vertical",command=tree.yview)
        scroll.grid(row=0,column=1,sticky="ns")
        hscroll=ttk.Scrollbar(pane,orient="horizontal",command=tree.xview)
        hscroll.grid(row=1,column=0,sticky="ew")
        tree.configure(yscrollcommand=scroll.set,xscrollcommand=hscroll.set)
        pane.rowconfigure(0,weight=1)
        pane.columnconfigure(0,weight=1)
        def details(event=None):
            picked=tree.selection()
            if not picked:return
            row=rows[int(picked[0])]
            info=row.get("max_capacity_details") or {}
            lines=[
                f'第{row["number"]}资金回合',
                f'结束口号：{row.get("end","—")}',
                f'有效口数：{row.get("hands","—")}',
                f'最大下风：{row.get("max_downwind","—")}口',
                f'最大上风：{row.get("max_upwind","—")}口',
                f'结束时庄闲差：{row.get("end_diff","—")}',
                f'最大动用资产：{whole(row.get("max_assets"))}',
                f'最大加权平均负：{whole(row.get("max_average"))}',
                f'最大可动用注码数：{row.get("max_capacity") if row.get("max_capacity") is not None else "未记录"}',
                f'峰值动态选择：{info.get("choice","未记录")}',
                f'峰值注额：{whole(info.get("stake"))}',
                f'峰值剩余资产：{whole(info.get("remaining"))}',
                f'峰值口号：{info.get("count","未记录")}',
                f'仅已知档位期间：{"是" if row.get("capacity_partial") else "否"}',
                f'真实净盈亏：{whole(row.get("real_profit"))}',
                f'虚拟目标：{whole(row.get("virtual_goal"))}',
                f'结束时未追回：{whole(row.get("unrecovered_goal"))}'
            ]
            a.messagebox.showinfo("资金回合完整指标","\n".join(lines),parent=win)
        tree.bind("<Double-1>",details)
        ttk.Button(frame,text="查看选中回合完整指标",command=details).pack(anchor="e",pady=6)
        ttk.Label(frame,text=f"已保存{len(rows)}个历史资金回合；未记录的历史档位保持未知，不按当前档位倒推。",
                  foreground="#5f6774").pack(anchor="w")

