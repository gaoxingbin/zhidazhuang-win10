"""81858-56: two numbered, foldable feature hubs. Presentation only.

Every action delegates to an existing 41 controller/UI method. This module never
writes accounting data directly, recalculates a stake, or modifies a round boundary.
"""
from tkinter import ttk, simpledialog
from decimal import Decimal
from display_rounding import whole
from rebate_panel import build_rebate_panel
from edition import NAME

from feature_hubs_42 import CURRENT as SOURCE_CURRENT_42, HISTORY as SOURCE_HISTORY_42

def combine(*detail_groups):
    """Deduplicate real action entries without losing any original 42 action."""
    result = []
    seen = set()
    for group in detail_groups:
        for title,action in group:
            title = title.replace("历史集锦第7项","历史集锦第3项")
            key = action if action is not None else title
            if key in seen:
                continue
            seen.add(key)
            result.append((title,action))
    return result

# 207: one clickable button per function. Explanatory text lines and
# duplicate entries were removed; every remaining action still calls the
# same existing method, so no calculation or ledger rule changes.
REBATE = "返水资金转出"
CURRENT = [
 ("资金回合与资产", [
  ("本回合资产窗口", "assets"),
  ("结束本资金回合", "money_end"),
  ("资金存入／取出", "cash"),
  ("调整初始资金", "initial"),
  ("收盘日志", "daily_close"),
  ("可动用注码设置", "reserve")]),
 ("平均负与注码", [
  ("注码动态六档", "count_dynamic"),
  ("资金动态十三档", "amount_dynamic"),
  ("保存四档注码", "save_tiers"),
  ("下一口输赢预览", "preview")]),
 ("虚拟追加", [
  ("修改手动追加（0为清零）", "virtual_edit_total"),
  ("修改自动追加（0为清零）", "virtual_edit_auto"),
  ("虚拟利润自动追加：开／关", "virtual_auto_switch"),
  ("逐笔追加记录", "virtual_history")]),
 ("预盈与B9", [
  ("设置预盈目标", "goal"),
  ("B9比例追加与节点记录", "b9")]),
 ("庄闲录入与计时", [
  ("和局T", "tie"),
  ("下一口重开回合", "next_round"),
  ("设置每小时口数", "clock_rate"),
  ("结束计时回合", "clock_end"),
  ("时薪统计口速", "wage_rate")]),
 ("定盘令与系统", [
  ("编辑定盘令", "discipline"),
  ("窗口放大／还原", "zoom"),
  ("运行状态", "status")]),
 (REBATE, [])
]

HISTORY = [
 ("资金回合与庄闲回合", [
  ("资金回合明细表", "money_table"),
  ("最大平均负历史", "average"),
  ("普通庄闲回合", "rounds"),
  ("庄闲回归50%／100%", "recovery"),
  ("历史统计总览", "overview")]),
 ("逐口记录与区间查询", [
  ("批次查询", "batch"),
  ("全选当前记录", "select_all"),
  ("区间真实盈亏", "interval")]),
 ("流水、时薪与曲线图", [
  ("日期分期流水", "turnover"),
  ("计时与时薪明细", "details"),
  ("全部曲线图表", "charts")]),
 ("更正与撤销", [
  ("按口号更正", "correct"),
  ("修改选中记录", "edit"),
  ("删除选中记录", "delete"),
  ("撤销最近N口", "undo")]),
 ("导入、导出与备份", [
  ("导出完整历史", "export"),
  ("自动导入旧账本", "import_auto"),
  ("选择文件导入", "import_file"),
  ("完整备份", "backup"),
  ("恢复备份", "restore"),
  ("自检", "check"),
  ("重试失败备份", "retry")])
]

def unique_actions(groups):
    actions=[action for _,details in groups for _,action in details]
    assert all(actions), "Every menu line must be a working button"
    assert len(actions)==len(set(actions)), "Same operation duplicated in one hub"
    return set(actions)
unique_actions(CURRENT);unique_actions(HISTORY)

class FeatureHubs43:
    def __init__(self, app, left, right):
        self.app = app
        self.windows = {}
        self.groups = {}
        self.summary_vars = {}
        self.buttons = {}
        style = ttk.Style(app.root)
        style.configure("Feature43.TButton", font=("Microsoft YaHei", 10, "bold"), padding=(5, 2))
        # Apply enlarged fonts only inside the two feature popup windows.
        # Feature43.TButton stays small so the main dashboard does not change.
        style.configure("FeatureHubToolbarLarge.TButton",
                        font=("Microsoft YaHei", 12, "bold"), padding=(8, 3))
        style.configure("FeatureHubRebate.Treeview",
                        font=("Microsoft YaHei", 13), rowheight=30)
        style.configure("FeatureHubRebate.Treeview.Heading",
                        font=("Microsoft YaHei", 13, "bold"))
        for side, parent, title in (
            ("current", left, "当前回合指标与功能集锦"),
            ("history", right, "历史回合指标与功能集锦"),
        ):
            button = ttk.Button(parent, text=title+" ▸", style="Feature43.TButton",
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
        win.title(NAME + '｜' + title)
        screen_w=a.root.winfo_screenwidth()
        screen_h=a.root.winfo_screenheight()
        popup_w=min(1180,max(640,screen_w-100))
        popup_h=min(900,max(520,screen_h-110))
        win.geometry(f"{popup_w}x{popup_h}")
        win.minsize(min(600,popup_w),min(420,popup_h))
        win.transient(a.root)
        win.protocol("WM_DELETE_WINDOW",lambda:self.toggle(side))
        outer=ttk.Frame(win,padding=8)
        outer.pack(fill="both",expand=True)
        top=ttk.Frame(outer)
        top.pack(fill="x",pady=(0,6))
        ttk.Label(top,text=title,font=("Microsoft YaHei",17,"bold")).pack(
            side="top",anchor="w",fill="x")
        toolbar=ttk.Frame(top)
        toolbar.pack(side="top",fill="x",pady=(4,2))
        ttk.Button(toolbar,text="全部收起",style="FeatureHubToolbarLarge.TButton",
                   command=lambda:self._expand_all(side,False)).pack(side="right",padx=4)
        ttk.Button(toolbar,text="全部展开",style="FeatureHubToolbarLarge.TButton",
                   command=lambda:self._expand_all(side,True)).pack(side="right",padx=4)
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
            row.pack(fill="x",pady=1)
            line=ttk.Frame(row)
            line.pack(fill="x")
            heading=a.tk.Button(
                line,text=f"{i+1:02d}. {name} ▸",
                font=("Microsoft YaHei",14,"bold"),
                anchor="w",justify="left",padx=8,pady=4,
                relief="raised",bd=1)
            heading.pack(side="left")
            var=a.tk.StringVar(value="—")
            rebate = side == "current" and name == REBATE
            # One summary line, on the same row and to the right of the title.
            summary=ttk.Label(
                line,textvariable=var,foreground="#56616b",
                font=("Microsoft YaHei",13),justify="left",
                anchor="w",wraplength=popup_w-330,
                relief="solid" if rebate else "flat",
                padding=4 if rebate else 2)
            summary.pack(side="left",fill="x",expand=True,padx=(12,4))
            self.summary_vars[side,i]=var
            detail_frame=ttk.Frame(row,padding=(28,4,8,8))
            if rebate:
                self.refresh_rebates = build_rebate_panel(a, win, detail_frame, var)
                # The rebate table and its buttons belong to this popup and
                # must be legible at the same enlarged type scale.
                for child in detail_frame.winfo_children():
                    if isinstance(child,ttk.Treeview):
                        child.configure(style="FeatureHubRebate.Treeview")
                    elif isinstance(child,ttk.Frame):
                        for control in child.winfo_children():
                            if isinstance(control,ttk.Button):
                                control.configure(style="FeatureHubToolbarLarge.TButton")
            # Buttons in three equal columns: aligned top-to-bottom and
            # left-to-right, one button per function.
            columns=3
            for column in range(columns):
                detail_frame.columnconfigure(column,weight=1,uniform="hub-buttons")
            for n,(desc,action) in enumerate(details):
                btn=a.tk.Button(
                    detail_frame,text=desc,
                    font=("Microsoft YaHei",13),
                    anchor="w",justify="left",padx=8,pady=4,
                    command=lambda key=action:self._run(key))
                btn.grid(row=n//columns,column=n%columns,sticky="ew",padx=3,pady=2)
                a.action_widgets.append(btn)
            # Deliberately avoid per-row <Configure> callbacks: resizing a
            # wrapped label inside the handler recursively changes row geometry.
            # Popup-width-based wraplength above gives readable, stable text.
            def fold(frame=detail_frame,button=heading,prefix=f"{i+1:02d}. {name}"):
                if frame.winfo_manager():
                    frame.pack_forget()
                    button.configure(text=prefix+" ▸")
                else:
                    frame.pack(fill="x",pady=(1,3))
                    button.configure(text=prefix+" ▾")
            heading.configure(command=fold)
            ttk.Separator(row,orient="horizontal").pack(fill="x",pady=(3,0))
            self.groups[side].append((detail_frame,heading,name))
        def wheel(e):
            delta=getattr(e,"delta",0)
            if delta:
                canvas.yview_scroll(-3 if delta>0 else 3,"units")
            elif getattr(e,"num",None) in (4,5):
                canvas.yview_scroll(-3 if e.num==4 else 3,"units")
            return "break"
        def bind_wheel(widget):
            if not isinstance(widget,ttk.Scrollbar):
                widget.bind("<MouseWheel>",wheel,add="+")
                widget.bind("<Button-4>",wheel,add="+")
                widget.bind("<Button-5>",wheel,add="+")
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
        if hasattr(self, "refresh_rebates"):
            root = self.app.controller.workspace.root if self.app.controller else None
            if root != getattr(self, "rebate_root", None) or not getattr(self, "rebates_loaded", False):
                self.refresh_rebates()
                self.rebate_root = root
                self.rebates_loaded = True
        view=self.app.view
        mod=view["modification"]
        cur=mod["current"]
        state=view["state"]
        virtual=view["virtual"]
        selected=getattr(getattr(self.app.modification_ui,"dynamic_panel",None),"selected",{}) or {}
        def m(value):return whole(value)
        b9=cur.get("b9") or {}
        current_summary=[
            f'第{cur["money_number"]}资金回合｜{cur["money_hands"]}口｜账户{m(view["funds"])}｜最高动用{m(cur["max_assets"])}',
            f'均负{m(cur["average"])}｜所选注额{m(selected.get("stake"))}',
            f'自动{m(virtual["auto_added"])}｜手动{m(virtual["manual_added"])}｜合计{m(virtual["combined_added"])}',
            f'预盈{m(mod["settings"]["current.goal"])}｜B9{"开" if b9.get("enabled") else "关"}',
            f'庄闲差{cur["diff"]}｜最大下风{abs(cur["money_max_downwind"])}口｜每小时{mod["settings"]["clock.rate"] or "—"}口',
            '',
        ]
        history_summary=[
            f'完成{len(cur["money_rounds"])}个资金回合｜{len(mod["recovery"]["rows"])}轮庄闲回归',
            f'历史总有效{state["S"]}口',
            f'综合时薪{m(mod["wage_total"]["hourly"])}',
            '',
            '',
        ]
        for side,values in (("current",current_summary),("history",history_summary)):
            for i,value in enumerate(values):
                field=self.summary_vars.get((side,i))
                if field is not None:
                    field.set(str(value))

    def _run(self,code):
        a=self.app
        if not a.controller or a.busy:
            return
        ui=a.modification_ui
        direct={
            "money_end":a.manual_finish_money_round,"tie":lambda:a.record("T"),
            "daily_close":a.daily_close_ui.open,
            "save_tiers":a.save_tiers,"cash":a.cash,"initial":a.initial,
            "reserve":ui.toggle_reserve,"average":ui.toggle_average_history,
            "count_dynamic":ui.dynamic_panel.toggle_count,
            "amount_dynamic":ui.dynamic_panel.toggle_amount,
            "virtual_add":a.quick_add_virtual,"virtual_edit_total":a.edit_virtual_total,
            "virtual_zero":a.zero_virtual_total,"virtual_reset":a.reset_virtual,
            "virtual_edit_auto":a.edit_auto_virtual_total,"virtual_zero_auto":a.zero_auto_virtual_total,
            "virtual_auto_switch":a.toggle_auto_virtual,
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
        rows=[]
        win=a.tk.Toplevel(a.root)
        win.title("历史资金回合综合明细｜81858-56")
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
        def render_rows():
            selection=tree.selection()
            top=tree.yview()[0] if tree.get_children() else 0
            tree.delete(*tree.get_children())
            for index,row in enumerate(rows):
                values=[]
                for key in keys:
                    value=row.get(key)
                    if key=="type":value="手动" if value=="manual" else "自动"
                    elif key in ("real_profit","virtual_goal","unrecovered_goal","max_assets","max_average"):value=whole(value)
                    elif value is None:value="未记录"
                    values.append(value)
                tree.insert("","end",iid=str(index),values=values)
            keep=[iid for iid in selection if tree.exists(iid)]
            if keep:tree.selection_set(keep)
            tree.yview_moveto(top)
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
                f'最大平均负（升级前为加权）：{whole(row.get("max_average"))}',
                f'最大可动用注码数：{row.get("max_capacity") if row.get("max_capacity") is not None else "未记录"}',
                f'峰值计算依据：{"真实平均输" if info.get("basis")=="real_average" else info.get("choice","未记录")}',
                f'峰值计算分母：{whole(info.get("stake"))}',
                f'峰值剩余资产：{whole(info.get("remaining"))}',
                f'峰值口号：{info.get("count","未记录")}',
                f'部分时段缺少总资产：{"是" if row.get("capacity_partial") else "否"}',
                f'真实净盈亏：{whole(row.get("real_profit"))}',
                f'虚拟目标：{whole(row.get("virtual_goal"))}',
                f'结束时未追回：{whole(row.get("unrecovered_goal"))}'
            ]
            a.messagebox.showinfo("资金回合完整指标","\n".join(lines),parent=win)
        tree.bind("<Double-1>",details)
        ttk.Button(frame,text="查看选中回合完整指标",command=details).pack(anchor="e",pady=6)
        footer=ttk.Label(frame,foreground="#5f6774")
        footer.pack(anchor="w")
        def refresh_rows():
            # Read the latest completed main snapshot; never create another ledger.
            if not win.winfo_exists():return
            latest=list(a.view["modification"]["current"]["money_rounds"])
            # Deep copy: the projection can reuse and mutate its row dictionaries.
            import copy
            latest=copy.deepcopy(latest)
            if latest!=rows or not tree.get_children() and latest:
                rows[:]=latest
                render_rows()
            footer.configure(text=f"已保存{len(rows)}个历史资金回合；可动用注数按真实平均输计算，缺少总资产的时段不推算。")
        if not hasattr(a,"summary_windows"):a.summary_windows=[]
        a.summary_windows.append((win,refresh_rows))
        refresh_rows()


