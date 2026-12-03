"""81858-63: six-pattern signals with fixed-triple bead road in settings.

No duplicate recording system or secondary alert window. The main-screen stake box
stays visible but EMPTY whenever there is no completed, eligible three-hand signal.
"""
from six_model_61 import validate_stakes
from three_bead_road_ui_63 import ThreeBeadRoad


def format_four_entry_source(state):
    """Read-only explanation of the currently suggested shared wager.

    Multiple simultaneous four-style triggers are displayed together, but
    still correspond to just one shared stake. Never infer a source from the
    previous settled bet or from the independent graph-model display.
    """
    if not state or not state.get("active") or not state.get("pattern"):
        return ""
    models = tuple(state.get("models") or ())
    stake = state.get("stake", "")
    if not models or stake in (None, ""):
        return ""
    return " / ".join(models) + " " + str(stake)


class SixModelUI:
    def __init__(self, app, core):
        tk, ttk = app.tk, app.ttk
        self.app = app
        self.text = tk.StringVar(value="")
        self.compact_amount = tk.StringVar(value="")  # Display-only numeric stake
        self.compact_bank_caption = tk.StringVar(value="")
        self.compact_player_caption = tk.StringVar(value="")
        self.compact_source = tk.StringVar(value="")  # One currently selected seven-mode source
        self.selected_source = ""
        self.selected_entry = None
        self._last_signal_signature = None
        from entry_switches_134 import load as load_switches
        self.switch_directory = getattr(app, "entry_switch_directory", None)
        self.enabled = load_switches(self.switch_directory)
        from casino_road_141 import load as load_casino
        self.casino_amount, self.casino_enabled = load_casino(self.switch_directory)
        from entry_amounts_153 import load as load_entry_amounts
        self.entry_amounts = load_entry_amounts(self.switch_directory)
        from all_board_three_133 import load as load_full
        self.full_board_manual_stake = (load_full(self.switch_directory, default='')
                                        if self.switch_directory is not None else '')
        from upgrade_ui_181 import Preferences
        self.upgrade_preferences = Preferences(self.switch_directory)
        self.unified_amounts = self.upgrade_preferences.data.get("unified_amounts", {})
        self.third_banker_amount = self.upgrade_preferences.data.get("third_banker_amount", "")
        from edition import DIRECTION
        self.rules_206 = DIRECTION == 'B'
        self.player_enabled = self.upgrade_preferences.data.get('player_enabled_206') is True
        self._last_auto_amount = None
        from player_entry_165 import load as load_player_amounts
        self.player_amounts = load_player_amounts(self.switch_directory)
        from entry_ratio_154 import load as load_entry_ratio
        self.ratio_percent = load_entry_ratio(self.switch_directory)
        self.ratio_average = '—'
        from entry_source_155 import load as load_source
        self.ratio_source = load_source(self.switch_directory)
        self.ratio_sources = {'amount':'—','count':'—'}
        self.ratio_panel = None
        self._ratio_inputs = None
        self._ratio_refreshing = False
        self.pat_count_label = tk.StringVar(value="05. 拍拍庄")
        self.frame = ttk.Frame(core)
        self.frame.grid(row=3, column=0, sticky="ew", pady=(0, 1))
        self.frame.columnconfigure(2, weight=1)
        ttk.Label(self.frame, text="四式买点",
                  font=("Microsoft YaHei", 9, "bold")).grid(
                      row=0, column=0, sticky="w", padx=(2, 5))
        # Real fixed-size, bordered display. No signal -> blank (not last bet).
        self.inline = tk.Label(self.frame, textvariable=self.text,
                               bg="#ffffff", fg="#bd1935",
                               relief="solid", bd=1, anchor="center",
                               font=("Microsoft YaHei", 11, "bold"),
                               width=8, padx=2, pady=2)
        self.inline.grid(row=0, column=1, sticky="ew", padx=2)
        ttk.Button(self.frame, text="设置注码", command=self.settings,
                   width=8).grid(row=0, column=3, sticky="e", padx=(5, 2))
        self.stakes = ("10", "20", "40")
        self.settings_window = None
        self.road = None
        self.signal_label = None

    def source_basis(self):
        source=getattr(self,'ratio_source','average')
        if source=='average':return getattr(self,'ratio_average','—')
        return getattr(self,'ratio_sources',{}).get(source,'—')

    def set_dynamic_sources(self, values, refresh=True):
        before=self.source_basis()
        self.ratio_sources=dict(getattr(self,'ratio_sources',{}),**values)
        panel=getattr(self,'ratio_panel',None)
        if panel and panel.frame.winfo_exists():panel.refresh()
        if refresh and before!=self.source_basis() and getattr(self,'ratio_percent',None) is not None:
            self.refresh_ratio_selection()

    def set_link_source(self, source, sync_dynamic=True):
        from edition import DIRECTION
        if DIRECTION == 'B' and source != 'average':
            return False   # 241: 资金动态、注码动态只作观察，不参与下注金额（只打庄）
        from entry_source_155 import save as save_source
        previous=getattr(self,'ratio_source','average')
        try:
            self.ratio_source=save_source(self.switch_directory,source)
        except (OSError,ValueError,TypeError) as exc:
            panel=getattr(self,'ratio_panel',None)
            if panel and panel.frame.winfo_exists():panel.refresh()
            self.app.messagebox.showerror('联动来源保存失败',str(exc),parent=self.app.root)
            return False
        dynamic=getattr(getattr(self.app,'modification_ui',None),'dynamic_panel',None)
        if sync_dynamic and dynamic and source!='average' and dynamic.mode.get()!=source:
            dynamic.mode.set(source);dynamic.select(sync_link=False)
        panel=getattr(self,'ratio_panel',None)
        if panel and panel.frame.winfo_exists():panel.refresh()
        if source!=previous and getattr(self,'ratio_percent',None) is not None:
            self.refresh_ratio_selection()
        return True

    def set_weighted_average(self, value, refresh=True):
        value = str(value) if value is not None else '—'
        changed = value != getattr(self, 'ratio_average', '—')
        self.ratio_average = value
        panel = getattr(self, 'ratio_panel', None)
        if panel and panel.frame.winfo_exists():
            panel.refresh()
        if changed and refresh and getattr(self, 'ratio_percent', None) is not None and getattr(self,'ratio_source','average')=='average':
            self.refresh_ratio_selection()

    def refresh_ratio_selection(self):
        if getattr(self, '_ratio_refreshing', False):
            return
        cached = getattr(self, '_ratio_inputs', None)
        if cached is None:
            return
        self._ratio_refreshing = True
        try:
            state, road = cached
            self._last_signal_signature = None
            self.update(state, None, road)
        finally:
            self._ratio_refreshing = False

    def attach_signal_label(self, parent):
        self.signal_label = self.app.tk.Label(
            parent, text="等待信号", anchor="center", background="#ffffff",
            foreground="#586474", relief="solid", borderwidth=1, padx=4, pady=1)
        self.signal_label.grid(row=0, column=1, padx=(3, 0))

    def settings(self):
        from edition import DIRECTION
        tk, ttk = self.app.tk, self.app.ttk
        if self.settings_window is not None and self.settings_window.winfo_exists():
            self.settings_window.deiconify()
            self.settings_window.lift()
            return
        w = tk.Toplevel(self.app.root)
        self.settings_window = w
        w.title("买点")
        w.transient(self.app.root)
        w.geometry("{}x{}".format(min(1120, w.winfo_screenwidth()-40), min(820, w.winfo_screenheight()-70)))
        w.minsize(900,600)
        w.resizable(True,True)
        outer = ttk.Frame(w)
        outer.pack(fill="both", expand=True)
        canvas = tk.Canvas(outer, highlightthickness=0)
        scrollbar = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        content = ttk.Frame(canvas)
        content_id = canvas.create_window((0, 0), window=content, anchor="nw")
        content.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda e: canvas.itemconfigure(content_id, width=e.width))
        canvas.configure(yscrollincrement=20)

        def scroll_settings(event):
            if getattr(event, 'num', None) in (4, 5):
                units = -3 if event.num == 4 else 3
            elif event.delta:
                magnitude = max(1, abs(event.delta) // 120) * 3
                units = -magnitude if event.delta > 0 else magnitude
            else:
                return
            canvas.yview_scroll(units, 'units')
            return 'break'

        # The window binding also receives wheel events over its controls.
        w.bind('<MouseWheel>', scroll_settings, add='+')
        if w.tk.call('tk', 'windowingsystem') == 'x11':
            w.bind('<Button-4>', scroll_settings, add='+')
            w.bind('<Button-5>', scroll_settings, add='+')
        self.settings_canvas = canvas
        self.player_setting_widgets = []
        if self.rules_206:
            player_toggle = tk.BooleanVar(content, value=self.player_enabled)

            def toggle_player():
                previous = self.player_enabled
                requested = bool(player_toggle.get())
                try:
                    self.upgrade_preferences.save(player_enabled_206=requested)
                except OSError as error:
                    player_toggle.set(previous)
                    self.app.messagebox.showerror('买闲总开关', str(error), parent=w)
                    return
                self.player_enabled = requested
                self.show_player_settings()
                if getattr(self.app, 'view', None):
                    view = self.app.view
                    self.update(view['six_model'], view['modification']['current'], view['three_bead_road'])

            self.player_master_switch = ttk.Checkbutton(content, text='买闲总开关',
                                                        variable=player_toggle, command=toggle_player)
            self.player_master_switch.pack(anchor='w', padx=16, pady=6)
        from upgrade_ui_181 import add_unified_amounts
        add_unified_amounts(self, content)
        panel = ttk.Frame(content, padding=(12,8,12,4))
        panel.pack(fill="x")
        ttk.Label(panel, textvariable=self.text, foreground="#bd1935").grid(
            row=2, column=0, columnspan=6, sticky="w", padx=7)
        ttk.Label(panel, text='共用胜进注码', font=('Microsoft YaHei', 9, 'bold')).grid(
            row=0, column=0, columnspan=6, sticky='w', padx=7)
        inputs = []
        for i, amount in enumerate(self.stakes):
            ttk.Label(panel, text="第{}档".format(i+1)).grid(
                row=1, column=i*2, padx=(7,1), pady=4)
            var = tk.StringVar(value=amount)
            ttk.Entry(panel, textvariable=var, width=5,justify="center").grid(
                row=1, column=i*2+1,padx=(0,8),pady=4)
            inputs.append(var)
        from edition import DIRECTION
        if DIRECTION == 'B':
            progression = ttk.Frame(panel)
            progression.grid(row=6, column=0, columnspan=7, sticky='w', padx=7, pady=4)
            ttk.Label(progression, text='胜进金额（两连庄后的买庄切入点）').pack(side='left')
            progression_value = tk.StringVar(progression, value=self.third_banker_amount)
            progression_entry = ttk.Entry(progression, textvariable=progression_value, width=9)
            progression_entry.pack(side='left', padx=4)

            def save_progression(_event=None):
                raw = progression_value.get().strip()
                try:
                    from app_controller import amount as validate_amount
                    if raw:
                        validate_amount(raw, positive=True)
                    self.upgrade_preferences.save(third_banker_amount=raw)
                except (ValueError, OSError, ArithmeticError) as error:
                    self.app.messagebox.showerror('胜进金额', str(error), parent=w)
                    return
                self.third_banker_amount = raw
                self._last_signal_signature = None
                if getattr(self.app, 'view', None):
                    view = self.app.view
                    self.update(view['six_model'], view['modification']['current'], view['three_bead_road'])

            ttk.Button(progression, text='保存胜进金额', command=save_progression).pack(side='left')
            progression_entry.bind('<Return>', save_progression)
        from pattern_entry_121 import NAMES as GRAPH_NAMES, validate as graph_validate
        graph_ui = getattr(self.app, "pattern_entry_ui", None)
        graph_inputs = {}
        ttk.Label(panel, text="图形买点独立注码", font=("Microsoft YaHei", 9, "bold")).grid(
            row=4, column=0, columnspan=7, sticky="w", padx=7, pady=(6, 0))
        configurable_graphs = tuple(name for name in GRAPH_NAMES
                                    if not self.rules_206 or name != '单拍连')
        for i, name in enumerate(configurable_graphs):
            ttk.Label(panel, text=name.replace("拍拍连", "拍拍庄")).grid(row=5, column=2*i, sticky="w", padx=(7,1), pady=3)
            var = tk.StringVar(value=(graph_ui.values.get(name, "") if graph_ui else ""))
            ttk.Entry(panel, textvariable=var, width=7, justify="center").grid(
                row=5, column=2*i+1, sticky="ew", padx=(0,8), pady=3)
            graph_inputs[name] = var

        # B133 eighth overlay does NOT reuse / alter the original four-style
        # shared progression or the three existing graph stake files.
        from all_board_three_133 import DEFAULT_AMOUNT as FULL_DEFAULT
        full_var = tk.StringVar(
            value=getattr(self.app, "full_board_amount", FULL_DEFAULT))
        if not self.rules_206:
            ttk.Label(panel, text="第八式：全盘三珠路（独立注码）",
                      font=("Microsoft YaHei", 9, "bold")).grid(
                row=6, column=0, columnspan=3, sticky="w", padx=7, pady=(7, 1))
            ttk.Entry(panel, textvariable=full_var, width=12, justify="center").grid(
                row=6, column=3, sticky="w", pady=(7, 1))

        # B141: separate advisory settings; never save to a ledger or legacy tier.
        casino_var = tk.StringVar(value=self.casino_amount)
        casino_on = tk.BooleanVar(value=self.casino_enabled)
        ttk.Label(panel, text="赌场图形（共用开关与注码）",
                  font=("Microsoft YaHei", 9, "bold")).grid(
                      row=7, column=0, columnspan=3, sticky="w", padx=7, pady=3)
        ttk.Entry(panel, textvariable=casino_var, width=12, justify="center").grid(
            row=7, column=3, sticky="w", pady=3)
        ttk.Checkbutton(panel, text="开启", variable=casino_on).grid(row=7, column=4)
        def save_casino():
            from casino_road_141 import save as save_advisory
            try:
                self.casino_amount, self.casino_enabled = save_advisory(
                    self.switch_directory, casino_var.get(), casino_on.get())
            except (OSError, ValueError, TypeError) as exc:
                self.app.messagebox.showerror("赌场图形保存失败", str(exc), parent=w)
                return
            if hasattr(self.app, "view"):
                view = self.app.view
                self.update(view.get("six_model"), view["modification"]["current"],
                            view.get("three_bead_road"))
        ttk.Button(panel, text="保存赌场图形", command=save_casino).grid(
            row=7, column=6, padx=3)
        player_help = ttk.Label(panel, text="买闲提示包含拍拍闲、突破打单跳及庄庄闲闲买点。",
                                foreground="#1558bb", wraplength=340, justify="left")
        player_help.grid(row=8, column=0, columnspan=7, sticky="w", padx=7)
        self.player_setting_widgets.append(player_help)

        # B134: all eight switch rows together; checkbox checked=ON,
        # unchecked=OFF. This NEVER alters stake tiers, history or money.
        from eight_entry_133 import EIGHT_NAMES
        from entry_switches_134 import save as save_switches
        def switch_one(name, var):
            previous = self.enabled[name]
            updated = dict(self.enabled)
            updated[name] = bool(var.get())
            try:
                self.enabled = save_switches(self.switch_directory, updated)
            except (OSError, ValueError, TypeError) as exc:
                var.set(previous)
                self.app.messagebox.showerror("开关保存失败", str(exc), parent=w)
                return
            self._last_signal_signature = None
            if hasattr(self.app, "view"):
                view = self.app.view
                self.update(view.get("six_model"), view["modification"]["current"],
                            view.get("three_bead_road"))

        from entry_catalog_ui_153 import build_catalogue
        self.entry_catalogue, self.switch_vars, self.entry_cells, self.entry_amount_vars = build_catalogue(
            self.app, content, self.enabled, switch_one, self.pat_count_label, self.entry_amounts,
            banker_only=DIRECTION == 'B',
            player_widgets=self.player_setting_widgets if self.rules_206 else None)

        def save_entry_amounts():
            from entry_amounts_153 import save as save_amounts
            try:
                self.entry_amounts = save_amounts(
                    self.switch_directory,
                    {**self.entry_amounts, **{name: var.get() for name, var in self.entry_amount_vars.items()}})
            except (OSError, ValueError, TypeError) as exc:
                self.app.messagebox.showerror("注码保存失败", str(exc), parent=w)
                return
            self._last_signal_signature = None
            if hasattr(self.app, "view"):
                view = self.app.view
                self.update(view.get("six_model"), view["modification"]["current"],
                            view.get("three_bead_road"))
        from player_entry_165 import settings as player_settings
        player_row = 1 + max((int(cell.grid_info()['row']) for cell in self.entry_cells
                              if int(cell.grid_info()['column']) == 2), default=0)
        player_slot = ttk.Frame(self.entry_catalogue)
        player_slot.grid(row=player_row, column=2, sticky='ew')
        self.player_settings = player_settings(self, player_slot, w, pat_only=DIRECTION == 'B')
        self.player_setting_widgets.append(player_slot)
        self.show_player_settings()
        ttk.Button(self.entry_catalogue, text="保存买点注码", command=save_entry_amounts).grid(
            row=self.entry_catalogue.grid_size()[1], column=0, columnspan=3, pady=(5, 0))
        self.entry_catalogue.pack_configure(before=panel)
        from entry_ratio_154 import RatioPanel
        shared = ttk.LabelFrame(content, text="共用设置", padding=(8, 6))
        shared.pack(fill="x", padx=12, pady=(4, 4))
        shared.columnconfigure(0, weight=1)
        shared.columnconfigure(2, weight=1)
        stake_group = ttk.Frame(shared)
        stake_group.grid(row=0, column=0, sticky="new")
        ttk.Separator(shared, orient="vertical").grid(row=0, column=1, sticky="ns", padx=8)
        ratio_group = ttk.Frame(shared)
        ratio_group.grid(row=0, column=2, sticky="new")
        self.ratio_panel = RatioPanel(self, ratio_group)
        panel.pack_configure(in_=stake_group, fill="x")


        def save():
            try:
                values = validate_stakes([v.get() for v in inputs])
                graph_values = {name: graph_validate(var.get())
                                for name, var in graph_inputs.items()}
                full_amount = graph_validate(full_var.get())
            except ValueError as exc:
                self.app.messagebox.showerror("注码无效", str(exc), parent=w)
                return
            if self.app.controller:
                # Preserve original INDEPENDENT stores. Never mix graph
                # amounts into the four-mode victory/progression sequence.
                def task():
                    from pattern_entry_121 import save as save_graph
                    from all_board_three_133 import save as save_full
                    view = self.app.controller.set_six_model_stakes(values)
                    saved = save_graph(graph_ui.directory, {**graph_ui.values, **graph_values})
                    new_full = full_amount if self.rules_206 else save_full(graph_ui.directory, full_amount)
                    return saved, new_full, view
                def done(result):
                    graph_ui.values = result[0]
                    self.app.full_board_amount = result[1]
                    self.full_board_manual_stake = result[1]
                    graph_ui.update(self.visible_graph_models(result[2].get("six_model"), result[2].get("pattern_entry", ())))
                    self._last_signal_signature = None
                    self.app.render(result[2])
                self.app.submit(task, done, "正在分别保存八式买点注码……")
        ttk.Button(panel, text="保存共用注码",command=save).grid(
            row=2,column=6,padx=(4,3))
        ttk.Label(panel,text=("三珠路、打不同和二加一共用1～3档胜进注码。输或末档赢后回首档。"
                  if self.rules_206 else "前四式可填1～3档。后三式和全盘三珠路注码各自独立。"),
                  font=("Microsoft YaHei",9), wraplength=340, justify="left").grid(
            row=3,column=0,columnspan=7,sticky="w",padx=7,pady=(0,3))
        explanation = ttk.Frame(content, padding=(12,0,12,4))
        explanation.pack(fill="x")
        body = ttk.Frame(explanation)
        lines = (
            "单跳：闲闲、庄、闲、庄、闲后买下一口庄；只要庄闲交替，遇闲继续提示；两连庄或两连闲结束。",
            "打不同：单庄＋一组或多组至少两连庄建立参照（可跨越拍拍庄）；随后单庄＋新庄，提示该新庄的第二口；每组一次。",
            "二加一：两个单庄＋一组或多组至少两连庄建立参照；随后两个单庄＋新庄，买该新庄的第二口；每组一次。",
            "打不同、二加一的庄组间至少一口闲，数量不限；相同组合可重复，三个新模式自动切换。",
            "四式共用胜进注码：四式买点实际被选中并下注时，赢升档；输或末档赢回首档。",
            "拍拍庄：先确认至少两组连续庄，随后单庄后出闲确认历史参照；之后按原模型滚动识别。",
            "单拍连：先确认单庄、多庄、单庄，再匹配后续同类模型；首次只建立参照。",
            "闲转庄：先确认单闲、多闲、单闲，再匹配后续同类模型；首次只建立参照。",
            "全盘三珠路：保留BBP/BPB/BPP/PBP/PPB/PPP六种公式，每新增一口庄或闲都用最近连续3口检查；不限一庄二庄区间、不要求三口整除；匹配后下一口买庄。原三珠路仍按旧条件。",
            "实际注码及账本保持原样；庄闲冲突时优先强弱图与翻牌率同色，否则翻牌率、CHOP、LSI60三取二；黄色不投票，无多数保留冲突；仅改变字幕，不代表胜率优势。",
            "赌场图形及其他买点逐口独立检查。重复命中重复提示，和牌不计；不自动下注。",
            "突破打单跳：前三个单庄建立条件，从第四个庄组的第一口起提示下一口买闲；间隔闲口数不限，两连庄清零。",
            "下注框可随时手动更改，结算按框内实际数额；和牌不新增K线。"
        )
        if self.rules_206:
            lines = (
                "赌场图形第一式：每录一口有效牌滚动检查闲庄闲，符合时提示下一口买庄。",
                "打不同、二加一、拍拍庄、闲转庄和单闲买庄沿用原有识别条件。",
                "三珠路买庄：从第一口起每三口固定分组，和牌不计。BBP／BPB／BPP／PBP／PPB／PPP六种图形按组完成后判断。",
                "任意买庄买点遇连续三闲及以上统一屏蔽。庄出现后恢复识别。",
                "买闲总开关关闭时，多项同时命中会逐条显示。请手动填写实际注码。",
                "二加一突破（突破打单跳）：连续三个单庄后，第四个单庄出现，下一口反手买闲；两连庄清零。买闲总开关关闭时仍单独提示，是只打庄里唯一的买闲。",
            )
        for line in lines:
            ttk.Label(body, text=line, wraplength=790, justify="left").pack(anchor="w", pady=1)
        def toggle_help():
            if body.winfo_manager():
                body.pack_forget()
                help_button.configure(text="▸ 买点与注码说明")
            else:
                body.pack(fill="x")
                help_button.configure(text="▾ 买点与注码说明")
        help_button = ttk.Button(explanation, text="▸ 买点与注码说明", command=toggle_help)
        help_button.pack(anchor="w")
        # A read-only road in the HIDDEN stake editor, not on the main screen.
        self.road = ThreeBeadRoad(self.app,content)
        if hasattr(self.app,"view"):
            self.road.accept_live(self.app.view.get("three_bead_road"))
        ttk.Label(content,text="此图只读取当前主账本；删除／更正／导入／新录入均自动同步。可保持窗口打开继续记录。",
                  font=("Microsoft YaHei",8)).pack(anchor="w",padx=14,pady=(2,5))
        def hide():
            if self.road:
                self.road.closed()
            self.road=None
            self.settings_window=None
            self.ratio_panel=None
            w.destroy()
        w.protocol("WM_DELETE_WINDOW",hide)
        # Deliberately NO grab_set: the main B/P panel must remain clickable
        # while this settings window is open for live three-bead updates.

    def show_player_settings(self):
        if self.rules_206:
            for widget in self.player_setting_widgets:
                if self.player_enabled:
                    widget.grid()
                else:
                    widget.grid_remove()

    def visible_graph_models(self, state, previous):
        if not self.rules_206:
            return previous
        from entry_rules_206 import banker_state
        return (banker_state(state) or {}).get('graph_models', ())

    def _sync_original_bet(self, state, road=None):
        """Recompute nineteen-mode suggestion for the NEXT hand only.

        An unchanged snapshot/preview may refresh the screen, but must not
        discard a manually edited current-hand wager. A fresh B/P candle or
        changed configuration resets to that hand's new recommended amount.
        """
        if getattr(self, "disable_autofill_for_legacy_smoke", False):
            return None
        from edition import DIRECTION
        from pattern_entry_121 import NAMES as GRAPH_NAMES
        from rolling_entry_143 import proposal, input_amount, ledger_source
        graph_ui = getattr(self.app, "pattern_entry_ui", None)
        amounts = graph_ui.values if graph_ui else {}
        from all_board_three_133 import DEFAULT_AMOUNT as FULL_DEFAULT
        full_amount = getattr(self.app, "full_board_amount", FULL_DEFAULT)
        casino_amount = getattr(self, "casino_amount", "")
        casino_enabled = getattr(self, "casino_enabled", True)
        ratio_basis = (getattr(self, 'ratio_percent', None), getattr(self, 'ratio_source', 'average'), self.source_basis())
        from entry_ratio_154 import proposal as ratio_proposal
        from player_entry_165 import banker_state, pat_quotes, pair_quotes, quotes as player_quotes
        average = getattr(self, 'ratio_average', '—')
        player_amounts = getattr(self, 'player_amounts', {})
        unified = getattr(self, 'unified_amounts', {})
        rules_206 = getattr(self, 'rules_206', False)
        player_enabled = not rules_206 or self.player_enabled
        if rules_206 and not player_enabled:
            # B219: 二加一突破 (突破打单跳) is the one Player hint kept even
            # when the 买闲总开关 is off; every other Player hint stays hidden.
            breakthrough = {'reverse_single_signal': bool((state or {}).get('reverse_single_signal'))}
            self._player_quotes = player_quotes(
                breakthrough, average, getattr(self, 'entry_amounts', {}), player_amounts,
                casino_enabled=False, reverse_enabled=self.enabled,
                linked_basis=ratio_basis[2], linked_percent=ratio_basis[0], unified=unified.get('P', ''))
        elif DIRECTION == 'B':
            breakthrough = {'reverse_single_signal': bool((state or {}).get('reverse_single_signal'))}
            self._player_quotes = pat_quotes(state, average, player_amounts, unified.get('P', '')) + player_quotes(
                breakthrough, average, getattr(self, 'entry_amounts', {}), player_amounts,
                casino_enabled=False, reverse_enabled=self.enabled,
                linked_basis=ratio_basis[2], linked_percent=ratio_basis[0], unified=unified.get('P', '')) + pair_quotes(
                state, average, getattr(self, 'entry_amounts', {}), unified.get('P', ''), casino_enabled)
        else:
            self._player_quotes = player_quotes(
                state, average, getattr(self, 'entry_amounts', {}), player_amounts,
                casino_enabled, self.enabled.get('布林线买点', False), self.enabled,
                self.source_basis(), getattr(self, 'ratio_percent', None), unified.get('P', ''))
        bank_state = banker_state(state)
        if rules_206:
            # 221: Banker view of the latest hand only; 打不同 is withheld
            # while 二加一突破 makes the next hand 买闲.
            from entry_audit_221 import current_banker_state
            bank_state = current_banker_state(state, self.enabled)
        manual_amounts = getattr(self, 'entry_amounts', {})
        full_manual = getattr(self, 'full_board_manual_stake', '')
        if full_manual and not rules_206:
            from all_board_three_133 import NAME as FULL
            if not manual_amounts.get(FULL):
                manual_amounts = dict(manual_amounts, **{FULL: full_manual})
        selected = ratio_proposal(bank_state, amounts, full_amount, self.enabled, road,
                                  casino_amount, casino_enabled,
                                  manual_amounts,
                                  self.source_basis(),
                                  getattr(self, "ratio_percent", None))
        from single_player_entry_193 import NAME as SINGLE_PLAYER, signal as single_player_signal
        self._single_player_signal = (DIRECTION == 'B' and self.enabled.get(SINGLE_PLAYER, True)
                                      and single_player_signal(road))
        manual = getattr(self, 'entry_amounts', {}).get(SINGLE_PLAYER, '')
        if self._single_player_signal:
            from entry_ratio_154 import amount as linked_amount
            linked = linked_amount(ratio_basis[2], ratio_basis[0])
            selected = dict(name=SINGLE_PLAYER, direction='B', count=1 + (selected or {}).get('count', 0),
                            amount=manual or linked or '', entry_amount_override=True,
                            manual_stake=bool(manual))
        from boll_entry_161 import quote as boll_quote, label as boll_label
        boll_state = state
        if rules_206:
            from entry_rules_206 import bollinger_state
            boll_state = bollinger_state(state, player_enabled)
        self._boll_quote = boll_quote(boll_state, self.enabled, getattr(self, "entry_amounts", {}),
                                      self.source_basis(), getattr(self, "ratio_percent", None))
        if DIRECTION == 'B' and self._boll_quote and self._boll_quote["direction"] == "P":
            if rules_206 and player_enabled:
                from player_entry_165 import stake
                explicit = manual_amounts.get('布林线买点', '') or unified.get('P', '')
                tracks = '／'.join(self._boll_quote['boll_tracks'])
                self._player_quotes += (('布林线'+tracks, stake(average, explicit)),)
            self._boll_quote = None
        if selected and selected.get("direction") == "P":
            selected = None
        # Keep old priority, and never insert a Player quote into a Banker-only ledger.
        if selected is None and self._boll_quote and self._boll_quote["direction"] == DIRECTION:
            selected = self._boll_quote
        from upgrade_ui_181 import apply_unified
        selected, self._player_quotes, self._boll_quote = apply_unified(
            selected, self._player_quotes, self._boll_quote,
            {'B': unified['B']} if 'B' in unified else {})
        from banker_rules_205 import banker_offer, trailing_effective_road
        recent = ((state or {}).get('casino_rolling_tail', '')[-3:].encode('ascii')
                  if rules_206 else trailing_effective_road(self.app, state))
        self._banker_filtered = DIRECTION == 'B' and recent.endswith(b'PPP')
        if DIRECTION == 'B':
            progression = getattr(self, 'third_banker_amount', '')
            selected = banker_offer(selected, recent, progression)
            self._boll_quote = banker_offer(self._boll_quote, recent, progression)
            if self._banker_filtered:
                self._single_player_signal = False
        self._banker_quotes = ()
        if rules_206:
            from entry_rules_206 import banker_quotes
            self._banker_quotes = banker_quotes(
                bank_state, self.enabled, amounts, manual_amounts, casino_amount, casino_enabled,
                ratio_basis[2], ratio_basis[0], unified.get('B'), recent,
                getattr(self, 'third_banker_amount', ''), self._single_player_signal, self._boll_quote)
        # 221: every Banker buy point is re-audited against this hand; a
        # suggestion broken by the new hand is void, never carried over.
        self._breakthrough_221 = None
        if rules_206 and DIRECTION == 'B':
            from entry_audit_221 import audit
            selected, self._banker_quotes, self._breakthrough_221 = audit(
                state, bank_state, selected, self._banker_quotes, self._player_quotes, self.enabled)
        breakthrough = self._breakthrough_221
        manual_choice = (rules_206 and not player_enabled and not breakthrough
                         and len(self._banker_quotes) > 1)
        signature = (
            manual_choice,
            boll_label(self._boll_quote) if self._boll_quote and self._boll_quote["direction"] == "B" else "",
            getattr(self, "ratio_percent", None),
            getattr(self, 'ratio_source', 'average') if getattr(self, "ratio_percent", None) else None,
            self.source_basis() if getattr(self, "ratio_percent", None) else None,
            state.get("count") if state else None,
            tuple(state.get("models") or ()) if state else (),
            tuple(state.get("graph_models") or ()) if state else (),
            str(state.get("full_board_pattern") or "") if state else "",
            str(state.get("stake") or "") if state else "",
            str(full_amount),
            tuple((name, amounts.get(name, "")) for name in GRAPH_NAMES),
            tuple(self.enabled.items()),
            tuple((bank_state or {}).get("casino_rolling_matches") or ()),
            bool((state or {}).get("reverse_single_signal")),
            bool((state or {}).get("reverse_double_signal")),
            str(casino_amount), casino_enabled,
            tuple(sorted(selected.items())) if selected else (),
            tuple(sorted(breakthrough.items())) if breakthrough else (),
            tuple(quote.get('name') for quote in self._banker_quotes),
        )
        hand = state.get("count") if state else None
        new_hand = hand != getattr(self, '_audited_hand_221', None)
        self._audited_hand_221 = hand
        if self._last_signal_signature != signature:
            self._last_signal_signature = signature
            if manual_choice:
                # 221: a new hand never inherits the previous hand's 下一注.
                if new_hand or self.app.bet.get() == self._last_auto_amount:
                    self.app.bet.set('')
                self._last_auto_amount = None
            elif breakthrough:
                suggested = input_amount(breakthrough)
                self.app.bet.set(suggested)
                self._last_auto_amount = suggested
            else:
                suggested = input_amount(selected)
                if not selected and not self._banker_quotes:
                    # 239: 无信号买庄 fills its small-round amount into 下一注.
                    self.selected_entry = None
                    from nosignal_238 import NAME
                    hint = self.no_signal_label(state)
                    if hint.startswith(NAME + ' '):
                        suggested = hint[len(NAME) + 1:]
                self.app.bet.set(suggested)
                if rules_206:
                    self._last_auto_amount = suggested
        self.selected_entry = selected
        self.selected_source = ledger_source(selected)
        self.app.direction.set("闲" if DIRECTION == "P" or breakthrough else "庄")
        # A Tk wager trace may refresh the live average while this presenter
        # is still running. Return the latest quote so an older outer render
        # cannot overwrite the grey caption after the wager has updated.
        if getattr(self, 'ratio_percent', None) is not None and ratio_basis != (
                self.ratio_percent, getattr(self,'ratio_source','average'), self.source_basis()):
            return self._sync_original_bet(state, road)
        return selected

    def refresh_dual_caption(self, *_):
        from dual_caption_173 import bank_signals, captions
        state = getattr(self, '_caption_state', None)
        if state is None:
            return
        selected = getattr(self, 'selected_entry', None) if state else None
        boll = getattr(self, '_boll_quote', None) if state else None
        players = getattr(self, '_player_quotes', ()) if state else ()
        names = () if getattr(self, '_banker_filtered', False) else bank_signals(
            state, self.enabled, getattr(self, 'casino_enabled', True), boll)
        if getattr(self, 'rules_206', False):
            from entry_rules_206 import detail_rows
            quotes = getattr(self, '_banker_quotes', ())
            details = getattr(self.app, 'banker_details_206', None)
            if details is not None and not _:
                details.update(detail_rows(quotes, players), state.get('count'))
            if not self.player_enabled:
                labels = [quote['name']+' '+(quote.get('amount') or '未设注码')+
                          ('（自动胜进）' if quote.get('automatic_progression') else '') for quote in quotes]
                self.compact_bank_caption.set(' / '.join(labels))
                from player_entry_165 import label as player_label
                self.compact_player_caption.set(player_label(players) if players else '')
                return
        if getattr(self, '_single_player_signal', False):
            from single_player_entry_193 import NAME as SINGLE_PLAYER
            names += (SINGLE_PLAYER,)
        bank, player = captions(selected, players, names, self.app.bet.get())
        if selected and selected.get('automatic_progression'):
            bank += '｜自动胜进'
        # B179: resolve only the visible advice, never the actual bet/direction.
        from conflict_vote_179 import ConflictVotes, resolved_captions, PREFIX
        if bank.startswith(PREFIX) and player:
            strength = (getattr(self.app, 'view', {}) or {}).get('strength')
            if strength and strength.get('count') == state.get('count'):
                if not hasattr(self, '_conflict_votes'):
                    self._conflict_votes = ConflictVotes()
                panel = getattr(self.app, 'strength_panel', None)
                mode = panel.mode.get() if panel is not None else '86版'
                bank, player = resolved_captions(
                    bank, player, self._conflict_votes.read(strength, mode))
        # Retain the restored signal as a reference even if conflict voting selects Banker.
        from player_entry_165 import label as player_label
        pair = tuple(item for item in players if item[0] == '闲图形2')
        if pair and not player:
            player = '冲突参考：' + player_label(pair)
        from entry_details_174 import detail_rows
        details = getattr(self.app, 'entry_details', None)
        if details is not None and not _:
            details.update(detail_rows(state, selected, names, players),
                           (state.get('count'), tuple(state.get('casino_rolling_matches') or ()),
                            state.get('casino_rolling_tail'), state.get('full_board_pattern')))
        for key, value in (('compact_bank_caption', bank), ('compact_player_caption', player)):
            var = getattr(self, key, None)
            if getattr(self, 'rules_206', False) and key == 'compact_bank_caption':
                value = value.replace('三珠路', '三珠路买庄')
            value = value.replace('拍拍连', '拍拍庄')
            if var is not None and var.get() != value:
                var.set(value)

    def stake_combo(self):
        combo = getattr(self, '_stake_combo', None)
        if combo is None:
            from stake_combo_241 import StakeComboWindow
            combo = self._stake_combo = StakeComboWindow(self.app, self.switch_directory, self.combo_changed)
        return combo

    def combo_basis(self, current):
        from edition import DIRECTION
        from stake_combo_241 import values, total
        combo = self.stake_combo()
        small = (getattr(self.app, 'view', None) or {}).get('small_round')
        base = ''
        sr = getattr(self.app, 'small_round_ui', None)
        if sr is not None and hasattr(sr, 'code_hole_base'):
            try:
                base = sr.code_hole_base.get()
            except Exception:
                base = ''
        items = values(current, small, base, combo.settings['increment'])
        combo.last_items = items
        combo.refresh(items)
        if DIRECTION == 'B':
            self.ratio_source = 'average'
            self.ratio_percent = 100
        return total(items, combo.settings['checks'])

    def combo_changed(self):
        current = getattr(self, '_last_current', None)
        if current is not None:
            self.set_weighted_average(self.combo_basis(current), refresh=True)

    def no_signal_label(self, state):
        """238: '无信号买庄' when the next hand has no formal Banker buy point."""
        from edition import DIRECTION
        if not (state and getattr(self, 'rules_206', False) and DIRECTION == 'B'):
            return ''
        if getattr(self, '_breakthrough_221', None) or getattr(self, '_banker_quotes', ()):
            return ''
        if getattr(self, 'selected_entry', None):
            return ''
        # 239: shown whenever the hand just recorded in the 本回合 road is 庄.
        tail = ''.join(c for c in (state.get('casino_rolling_tail') or '') if c in ('B', 'P'))
        from nosignal_238 import label
        return label((getattr(self.app, 'view', None) or {}).get('small_round'), tail.endswith('B'))

    def update(self, state, current=None, road=None):
        self._ratio_inputs = (state, road)
        if current is not None:
            # 240: the linked source is the 注码组合 total (ticked items added),
            # linked 1:1 — 资金动态／注码动态 coefficients are no longer applied.
            if 'manual_average' in current:
                self._last_current = current
                self.set_weighted_average(self.combo_basis(current), refresh=False)
            else:
                # Pre-240 view shape (regression fixtures): original 1:1 average path.
                self.set_weighted_average(current.get('average'), refresh=False)
            from entry_source_155 import dynamic_values
            panel=getattr(getattr(self.app,'modification_ui',None),'dynamic_panel',None)
            if panel:
                self.set_dynamic_sources(dynamic_values(current.get('count_dynamic',[]),
                    current.get('dynamic',[]),panel.rate.get(),panel.amount.get()),refresh=False)
        pat_count = int((state or {}).get("pat_success_count") or 0)
        self.pat_count_label.set("05. 拍拍庄" + (str(pat_count) if pat_count else ""))
        selected = self._sync_original_bet(state, road)
        from rolling_entry_143 import input_amount
        from entry_amounts_153 import display as entry_display
        from boll_entry_161 import label as boll_label, NAME as BOLL
        from player_entry_165 import label as player_label
        player_text = player_label(getattr(self, '_player_quotes', ()))
        boll = getattr(self, '_boll_quote', None)
        boll_text = boll_label(boll) if boll and boll['direction'] == 'B' else ''
        from pair_entry_204 import bank_reference
        reference_text = ('' if getattr(self, '_banker_filtered', False)
                          else bank_reference(entry_display(selected), selected, state))
        if boll_text:
            reference_text = boll_text if not selected or selected['name'] == BOLL else reference_text + ' / ' + boll_text
        # B173: show both directions without changing actual wager arbitration.
        self._caption_state = state or {}
        if getattr(self, 'rules_206', False):
            from entry_audit_221 import current_banker_state
            self._caption_state = current_banker_state(state, self.enabled) or {}
        self.refresh_dual_caption()
        if player_text:
            reference_text = ' / '.join(x for x in (reference_text, player_text) if x)
        if self.road is not None:
            self.road.accept_live(road)
        if state is not None:
            self.stakes = tuple(state["stakes"])
        # Preserve the old numeric presenter for regressions; the one VISIBLE
        # seven-style amount field is now editable, bound directly to app.bet.
        legacy_test_signal = bool(not getattr(self, 'rules_206', False) and state and "models" not in state
                                  and state.get("active") and state.get("pattern"))
        if not selected and not legacy_test_signal:
            chart = getattr(self.app, 'stock_kline_window', None)
            if chart is not None and chart.alive():
                chart.request_draw()
            # 238: no formal Banker buy point -> 无信号买庄 (display only).
            no_signal = self.no_signal_label(state)
            self.text.set(no_signal)
            self.compact_amount.set("")
            self.compact_source.set(no_signal or reference_text)
            if self.signal_label is not None:
                if no_signal:
                    self.signal_label.configure(text=no_signal, foreground="#bd1935")
                else:
                    self.signal_label.configure(text=reference_text or "等待信号", foreground="#1558bb" if reference_text else "#586474")
            return
        stake = input_amount(selected) if selected else state.get("stake", "")
        direction = ("闲" if selected["direction"] == "P" else "庄") if selected else (state.get("direction", "庄") or "庄")
        color = "#bd1935" if direction == "庄" else "#1558bb"
        if self.signal_label is not None:
            caption = "买入·庄" if direction == "庄" else "买入·闲"
            tier = state.get("tier_index", 0) + 1
            self.signal_label.configure(text=reference_text if selected and selected.get('pat_priority') else f"{caption}｜{tier}档 {stake}", foreground=color)
        self.inline.configure(fg=color)
        names = state.get("models") or ()
        if getattr(self, 'rules_206', False):
            self.text.set(' / '.join(filter(None, (self.compact_bank_caption.get(), self.compact_player_caption.get()))))
        elif selected and selected.get('pat_priority'):
            self.text.set(reference_text)
        else:
            self.text.set((" / ".join(names) + "｜" if names else "") +
                          ("下{}  {}".format(direction, stake) if stake else ""))
        self.compact_amount.set(str(stake) if stake else "")
        self.compact_source.set(reference_text)
        chart = getattr(self.app, 'stock_kline_window', None)
        if chart is not None and chart.alive():
            chart.request_draw()
        if hasattr(self, "compact_amount_label"):
            self.compact_amount_label.configure(fg=color)
