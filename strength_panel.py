"""Compact indicator in the desktop dashboard."""
from signal_mirror import mirror_text as M
from tkinter import BooleanVar, Canvas, Menu, StringVar, Toplevel, messagebox
from tkinter import ttk
from baccarat_long_indicators import chop20_from_symbols, chop_color, chop_label, RollingLongIndicators, lsi_color, INDICATOR_RED, INDICATOR_BLUE
from math import isfinite


from flip_rate_160 import flip_rate, HELP


def fusion_watch_messages(state):
    """Return orange-only warnings on the 86 dashboard, sourced ONLY from 85."""
    messages = []
    new_signal = state.get("fusion_new_signal", 0)
    for side, name in ((1, "庄强"), (-1, "闲强")):
        misses = state["cycles"][side]["consecutive_wrong"]
        if misses < 5:
            continue
        suffix = ("｜新信号已出现，下一有效口待验证"
                  if new_signal == side else "｜等待下次新信号")
        messages.append(f"{name}连错{misses}次{suffix}")
    return messages


class StrengthPanel(ttk.Frame):
    def __init__(self, parent, chop_parent=None, lsi_parent=None):
        super().__init__(parent, padding=(1, 0))
        # Compact, single-line dashboard cell. The original 85/86 mode and
        # statistics actions remain available through the tiny options menu.
        self.columnconfigure(1, weight=1)
        self.status = StringVar(self, M("庄闲强弱"))
        self.context = StringVar(self)
        self.open_button = ttk.Button(self, text="强弱图", command=self.open_chart,
                                      style="AnalysisCompact.TButton")
        self.open_button.grid(row=0, column=0, sticky="ew", padx=(0, 1))
        self.signal_box = ttk.Label(self, text="", width=4, anchor="center",
                                    font=("Microsoft YaHei", 9, "bold"),
                                    padding=(1, 1), borderwidth=1, relief="solid")
        self.signal_box.grid(row=0, column=1, sticky="ew", padx=1)
        # Names retained for compatibility; there is only ONE displayed box.
        self.player_box = self.signal_box
        self.banker_box = self.signal_box
        self.mode = StringVar(self, "86版")
        self.mode_picker = ttk.Combobox(self, textvariable=self.mode, state="readonly",
                                        values=("86版", "85版"), width=4)
        self.mode_picker.bind("<<ComboboxSelected>>", self.change_mode)
        self.side_mark = ttk.Label(self, width=4, anchor="center")
        self.statistics_popup = None
        self.stats_toggle_button = ttk.Button(self, text="▸", width=2,
                                               command=self.toggle_statistics)
        self.options_button = ttk.Button(self, text="▾", width=1,
                                         command=self.show_options,
                                         style="AnalysisCompact.TButton")
        self.options_button.grid(row=0, column=2, sticky="e", padx=(1, 0))
        self.options_menu = Menu(self, tearoff=False)
        self.options_menu.add_radiobutton(label="86版主强弱", variable=self.mode,
                                          value="86版", command=self.change_mode)
        self.options_menu.add_radiobutton(label="85版融合", variable=self.mode,
                                          value="85版", command=self.change_mode)
        self.options_menu.add_separator()
        self.options_menu.add_command(label=M("庄闲强弱统计 ▸"), command=self.toggle_statistics)
        self.options_menu.add_command(label="翻牌率使用说明", command=self.show_flip_help)
        self.indicator_alerts_enabled = BooleanVar(self, value=True)
        self.bollinger_lower_enabled = BooleanVar(self, value=True)
        self.bollinger_upper_enabled = BooleanVar(self, value=True)
        self.entry_sound_enabled = BooleanVar(self, value=True)
        self.options_menu.add_checkbutton(label="买点到达提示音", variable=self.entry_sound_enabled)
        self.options_menu.add_checkbutton(label="指标切换提醒", variable=self.indicator_alerts_enabled)
        self.options_menu.add_checkbutton(label="布林线下轨超卖提醒", variable=self.bollinger_lower_enabled)
        self.options_menu.add_checkbutton(label="布林线上轨突破提醒", variable=self.bollinger_upper_enabled)
        self.options_menu.add_command(label="连错提醒（无）", state="disabled",
                                      command=self.show_warnings)
        self.warning_messages = []
        self.chop_compact = chop_parent is not None
        self.chop_mark = ttk.Label(chop_parent if chop_parent is not None else self,
                                   text=M("—" if self.chop_compact else "CHOP(20) —"),
                                   anchor="center", font=("Microsoft YaHei", 9, "bold"),
                                   padding=(2, 1), borderwidth=1, relief="solid")
        if chop_parent is None:
            self.chop_mark.grid(row=1, column=0, columnspan=3, sticky="ew")
        else:
            chop_parent.columnconfigure(1, weight=1)
            self.chop_mark.grid(row=0, column=1, sticky="ew", padx=(2, 0))
        if chop_parent is not None:
            from upgrade_ui_181 import IndicatorDescriptions
            self.indicator_descriptions = IndicatorDescriptions(chop_parent)
        self._lsi_history = b''
        self._lsi_model = RollingLongIndicators()
        self.lsi_mark = None
        if chop_parent is not None:
            lsi_parent = lsi_parent if lsi_parent is not None else chop_parent
            ttk.Label(lsi_parent, text="LSI60", font=("Microsoft YaHei",8,"bold")).grid(row=1,column=0,sticky="w")
            self.lsi_mark = ttk.Label(lsi_parent, text="—", anchor="center", width=6,
                                      font=("Microsoft YaHei",9,"bold"), padding=(2,1), borderwidth=1, relief="solid")
            self.lsi_mark.grid(row=1,column=1,sticky="ew",padx=(2,0))
            # Both numeric boxes use the same grid column and requested width.
            self.chop_mark.configure(width=6)
            self.chop_graph = Canvas(chop_parent,width=42,height=16,background="#f3f4f6",highlightthickness=0)
            self.chop_graph.grid(row=0,column=2,sticky="ew",padx=(2,0))
            self.lsi_graph = Canvas(lsi_parent,width=42,height=16,background="#f3f4f6",highlightthickness=0)
            self.lsi_graph.grid(row=1,column=2,sticky="ew",padx=(2,0))
        self.cycles_frame = None
        self.chart_window = None
        self.state = None
        self.transition_alerts = None
        if lsi_parent is not None:
            from indicator_alerts_205 import IndicatorAlerts
            self.transition_alerts = IndicatorAlerts(self)
        # 85 fusion warning flags only: Banker orange, Player yellow.
        # Two separate labels preserve their distinct indicator colors.
        self.fusion_banker_alert = ttk.Label(self, anchor="w", foreground="#E8791A")
        self.fusion_banker_alert.grid(row=2, column=0, columnspan=4, sticky="ew")
        self.fusion_banker_alert.grid_remove()
        self.fusion_player_alert = ttk.Label(self, anchor="w", foreground="#B47D00")
        self.fusion_player_alert.grid(row=3, column=0, columnspan=4, sticky="ew")
        self.fusion_player_alert.grid_remove()

    def show_flip_help(self):
        messagebox.showinfo("翻牌率使用说明", M(HELP), parent=self)

    def show_options(self):
        """Keep both existing signal engines and statistics dialog accessible."""
        try:
            self.options_menu.tk_popup(self.options_button.winfo_rootx(),
                                       self.options_button.winfo_rooty() +
                                       self.options_button.winfo_height())
        finally:
            self.options_menu.grab_release()

    def show_warnings(self):
        if self.warning_messages:
            messagebox.showinfo(M("庄闲强弱连错提醒"),
                                "\\n".join(self.warning_messages), parent=self)

    def change_mode(self, _event=None):
        """Switch only the displayed signal; both underlying engines keep running."""
        if self.state is not None:
            self.render(self.state)
        if self.chart_window is not None and self.chart_window.winfo_exists():
            self.chart_window.title(M(self.mode.get() + "庄闲强弱（85/86独立统计）"))
            self.draw()

    def toggle_statistics(self):
        """Triangle next to the grey Banker/Player strength indicator."""
        if self.statistics_popup is not None and self.statistics_popup.winfo_exists():
            self.statistics_popup.close()
            return
        from strength_statistics_ui import StrengthStatisticsWindow
        self.statistics_popup = StrengthStatisticsWindow(self, self._statistics_closed)
        self.stats_toggle_button.configure(text="▾")
        if self.state is not None:
            self.statistics_popup.update_state(self.state)

    def _statistics_closed(self):
        self.stats_toggle_button.configure(text="▸")
        self.statistics_popup = None

    def toggle_details(self):
        if self.details.winfo_manager():
            self.details.pack_forget()
            self.details_button.configure(text="▸ 说明")
        else:
            self.details.pack(fill="x", padx=12, before=self.chart)
            self.details_button.configure(text="▾ 说明")

    def toggle_cycles(self):
        frame = self.cycles_frame
        if frame.winfo_manager():
            frame.pack_forget()
            self.cycles_button.configure(text="▸ 周期统计")
        else:
            frame.pack(side="bottom", fill="x", padx=8, pady=(0, 6), before=self.chart)
            self.cycles_button.configure(text="▾ 周期统计")
            self.draw_cycles()

    def build_cycles(self, window):
        frame = self.cycles_frame = ttk.Frame(window)
        ttk.Label(frame, text="下一有效口判对错。连错后判对才结算该档；0次表示直接判对。",
                  wraplength=460, padding=4).pack(anchor="w")
        tabs = ttk.Notebook(frame)
        tabs.pack(fill="x")
        self.cycle_views = {}
        for side, name in ((1, "庄转强"), (-1, "闲转强")):
            tab = ttk.Frame(tabs, padding=5)
            tabs.add(tab, text=M(name))
            label = StringVar(tab)
            ttk.Label(tab, textvariable=label, justify="left").pack(anchor="w")
            columns = ("错几次后对", "发生次数", "占比", "累计占比")
            table = ttk.Treeview(tab, columns=columns, show="headings", height=4)
            for key in columns:
                table.heading(key, text=M(key))
                table.column(key, width=84, minwidth=63, anchor="center")
            scroll = ttk.Scrollbar(tab, orient="vertical", command=table.yview)
            table.configure(yscrollcommand=scroll.set)
            scroll.pack(side="right", fill="y")
            table.pack(side="left", fill="both", expand=True)
            self.cycle_views[side] = (label, table)
        self.draw_cycles()

    def draw_cycles(self):
        if (self.cycles_frame is None or not self.cycles_frame.winfo_exists()
                or not self.cycles_frame.winfo_manager() or self.state is None):
            return
        for side, data in self.state["double_cycles"].items():
            right, wrong = data["right"], data["wrong"]
            label, table = self.cycle_views[side]
            label.set(M(f"已判 {right+wrong} 次｜对 {right}｜错 {wrong}｜待转对连错 {data['pending']} 次\n"
                      f"已结束顺向段：最短 {data['shortest'] or '—'} 口｜最长 {data['longest'] or '—'} 口\n"
                      f"进行中最长 {data['live']} 口"))
            children = table.get_children()
            if children:
                table.delete(*children)
            running = 0
            histogram = data["histogram"]
            for misses in range(max(histogram, default=-1) + 1):
                count = histogram.get(misses, 0)
                running += count
                table.insert("", "end", values=(misses, count, f"{count/right:.2%}", f"{running/right:.2%}"))

    def open_chart(self):
        if self.chart_window is not None and self.chart_window.winfo_exists():
            self.chart_window.deiconify()
            self.chart_window.lift()
            return
        window = self.chart_window = Toplevel(self)
        window.title(M(self.mode.get() + "庄闲强弱（85/86独立统计）"))
        window.transient(self.winfo_toplevel())
        window.geometry("730x540")
        window.minsize(390, 430)
        self.first = None
        self.selected = None
        self.chart_status = StringVar(window)
        header = ttk.Frame(window)
        header.pack(fill="x", padx=8)
        ttk.Label(header, textvariable=self.status).pack(side="left")
        self.details_button = ttk.Button(header, text="▸ 说明", command=self.toggle_details)
        self.details_button.pack(side="right")
        ttk.Label(window, textvariable=self.context, padding=(12, 0)).pack(anchor="w")
        ttk.Label(window, textvariable=self.chart_status, padding=(12, 6)).pack(anchor="w")
        self.details = ttk.Label(window, justify="left", wraplength=480,
            text=M("主强弱：最近10口至少6庄、最近20口至少11庄，同时达标显示庄强；"
                 "闲强对称。条件失效即退出，重新满足才算新信号。"
                 "85融合版保持原三道条件及延迟退出，只在主界面显示橙色错5次提醒。和牌不计。"))
        navigation = ttk.Frame(window)
        navigation.pack(side="bottom", fill="x", padx=8, pady=(0, 8))
        ttk.Button(navigation, text="最新", command=self.show_latest).pack(side="right")
        self.cycles_button = ttk.Button(navigation, text="▸ 周期统计", command=self.toggle_cycles)
        self.cycles_button.pack(side="right", padx=4)
        self.build_cycles(window)
        self.scrollbar = ttk.Scrollbar(navigation, orient="horizontal", command=self.scroll)
        self.scrollbar.pack(side="left", fill="x", expand=True)
        self.selection_text = StringVar(window, M("点一根K线查看那一口的庄闲净差"))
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
            self.selection_text.set(M("点一根K线查看那一口的庄闲净差"))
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
        marks = (state["double_markers"] if self.mode.get() == "86版"
                 else state["markers"])[first:last]
        step = (right - left) / len(points)
        body_width = max(2, min(12, step * 0.62))
        x = lambda i: left + (i + 0.5) * step
        y = lambda net: mid - net * (mid - 23) / 10
        canvas.create_line(left, mid, right, mid, fill="#80868b")
        for level in (10, 0, -10):
            canvas.create_text(left - 7, y(level), anchor="e", text=M(f"{level:g}"), fill="#383838")
        canvas.create_text(left, height - 4, anchor="sw", text=M(f"第{first+1}口"))
        if len(points) > 1:
            canvas.create_text(right, height - 4, anchor="se", text=M(f"第{last}口"))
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
                mark_y = max(8, top - 8) if marker == 1 else min(height - 20, bottom + 8)
                canvas.create_text(center, mark_y, text=M("庄强" if marker == 1 else "闲强"),
                                   fill=INDICATOR_RED if marker == 1 else INDICATOR_BLUE,
                                   font=("Microsoft YaHei", 8, "bold"))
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
                M(f"第{index+1}口｜近{size}口 {banker}庄{size-banker}闲｜{difference}｜{opening} → {closing}"))
        else:
            self.selection_text.set(M("点一根K线查看那一口的庄闲净差"))
        marker = marks[-1]
        label = "庄强" if marker == 1 else "闲强" if marker == -1 else ""
        self.chart_status.set(M(f"共{count}口 · {self.mode.get()} · 红色庄强、蓝色闲强为首次出现位置" + (f"｜{label}" if label else "")))

    def _render_lsi60(self, results):
        if getattr(self,'lsi_mark',None) is None:
            return
        raw = results.encode("ascii") if isinstance(results,str) else bytes(results)
        if not raw.startswith(self._lsi_history):
            self._lsi_history = b""
            self._lsi_model = RollingLongIndicators()
        for symbol in raw[len(self._lsi_history):]:
            self._lsi_model.append(chr(symbol))
        self._lsi_history = raw
        model = self._lsi_model
        self._render_chop_curve(model.chop)
        canvas = self.lsi_graph
        canvas.delete("all")
        if len(raw)<60:
            self.lsi_mark.configure(text=M(f"{len(raw)}/60"),foreground="#374151")
            return
        colors={side:lsi_color(side) for side in (-1,0,1)}
        side=model.lsi60_states[-1]
        self.lsi_mark.configure(text=M(f"{model.lsi60[-1]:+.1f}"),foreground=colors[side])
        values=list(model.lsi60[-32:]); states=model.lsi60_states[-32:]
        scale=max(8.0,max((abs(v) for v in values if isfinite(v)),default=0.0))
        canvas.create_line(0,8,42,8,fill="#cbd5e1")
        previous=None
        for i,v in enumerate(values):
            if not isfinite(v):
                previous=None
                continue
            x=1+i*40/max(1,len(values)-1); y=8-v*7/scale
            if previous is not None:
                canvas.create_line(*previous,x,y,fill=colors[states[i]],width=1.6,tags=("lsi60_curve",))
            previous=(x,y)
        if previous is not None:
            x,y=previous
            canvas.create_oval(x-1,y-1,x+1,y+1,fill=colors[side],outline="",tags=("lsi60_curve",))

    def _render_chop_curve(self, history):
        canvas = getattr(self, 'chop_graph', None)
        if canvas is None:
            return
        canvas.delete("all")
        values = list(history[-32:])
        previous = None
        for i, v in enumerate(values):
            if not isfinite(v):
                previous = None
                continue
            x=1+i*40/max(1,len(values)-1)
            y=15-v*14/100
            if previous is not None:
                px, pv = previous
                cuts = [0.,1.]
                if v != pv:
                    for level in (30.,45.):
                        t=(level-pv)/(v-pv)
                        if 0<t<1:cuts.append(t)
                cuts.sort()
                for a,b in zip(cuts,cuts[1:]):
                    va,vb=pv+(v-pv)*a,pv+(v-pv)*b
                    canvas.create_line(px+(x-px)*a,15-va*14/100,
                                       px+(x-px)*b,15-vb*14/100,
                                       fill=chop_color((va+vb)/2),width=1.6,tags=("chop_curve",))
            previous=(x,v)
        if previous is not None:
            x,v=previous
            y=15-v*14/100
            canvas.create_oval(x-1,y-1,x+1,y+1,fill=chop_color(v),outline="",tags=("chop_curve",))

    def render(self, state):
        self.state = state
        marker = getattr(self, "flip_mark", None)
        if marker is not None:
            reading = flip_rate(state["results"])
            if reading is None:
                marker.configure(text="翻牌率：等待", foreground="#64748b")
            else:
                _, percent, shape, color = reading
                marker.configure(text=M(f"翻牌率：{percent}%｜{shape}"), foreground=color)
        if self.statistics_popup is not None and self.statistics_popup.winfo_exists():
            self.statistics_popup.update_state(state)
        self.draw_cycles()
        count, recent = state["count"], state["recent"]
        mode86 = self.mode.get() == "86版"
        signal = state["double_signal"] if mode86 else state["fusion_signal"]
        # 86/85 underlying signals are untouched; only their presentation moves.
        self.signal_box.configure(text=M({1: "庄强", -1: "闲强"}.get(signal, "")),
                                  foreground=INDICATOR_RED if signal == 1 else INDICATOR_BLUE)
        self.open_button.configure(text="强弱图")
        indicator = "86主强弱" if mode86 else "85融合"
        if count < 20:
            self.status.set(M(f"{indicator}强弱｜有效口 {count}/20"))
        else:
            label = {1: "庄强", -1: "闲强"}.get(signal, "")
            total = state["total"]
            summary = f"最近10口 {recent}庄{10-recent}闲｜最近20口 {total}庄{20-total}闲"
            self.status.set(M(f"{indicator} {label}｜{summary}" if label else f"{indicator}强弱｜{summary}"))
        # Dashboard value uses exactly the same formula and colors as the K-line
        # CHOP subchart; source is existing read-only effective B/P history.
        chop = chop20_from_symbols(state["results"][-20:])
        if chop != chop:
            progress = f"{min(count,20)}/20"
            self.chop_mark.configure(
                text=M(progress if self.chop_compact else "CHOP(20) " + progress),
                foreground="#94a3b8")
        else:
            value = str(int(chop + 0.5))
            self.chop_mark.configure(
                text=M(value if self.chop_compact else f"CHOP(20) {value} · {chop_label(chop)}"),
                foreground=chop_color(chop))
        self._render_lsi60(state["results"])
        if self.transition_alerts is not None:
            road = bytes(state['results'], 'ascii') if isinstance(state['results'], str) else bytes(state['results'])
            flip = flip_rate(state['results'])
            self.transition_alerts.update(road, self.mode.get(), (
                signal if count >= 20 else 0,
                self._lsi_model.lsi60_states[-1] if len(road) >= 60 else 0,
                1 if chop_color(chop) == INDICATOR_RED else -1 if chop_color(chop) == INDICATOR_BLUE else 0,
                1 if flip and flip[2] == '长路' else -1 if flip and flip[2] == '短路' else 0,
            ), (self.bollinger_lower_enabled.get(), self.bollinger_upper_enabled.get()),
                self.indicator_alerts_enabled.get())
        if hasattr(self,"indicator_descriptions"):
            self.indicator_descriptions.render(chop,self._lsi_model,len(state["results"]))
        short = state["short"]
        parts = [f"近5口 {short}庄{5-short}闲"] if count >= 5 else ["近5口待满"]
        wave = state["wave"]
        if wave:
            peak = state["peak"]
            current = wave * state["points"][count - 1]
            label = "庄" if wave == 1 else "闲"
            parts.append(f"{label}波 峰{peak}／现{current}／回落{peak-current}")
        self.context.set("｜".join(parts))
        # Two independent 85-side losing streaks. Never combine Banker and Player.
        notices = fusion_watch_messages(state)
        for prefix, widget in (("庄强", self.fusion_banker_alert),
                               ("闲强", self.fusion_player_alert)):
            matching = next((m for m in notices if m.startswith(prefix)), None)
            if matching:
                widget.configure(text=M("● " + matching + "（仅提醒）"))
            widget.grid_remove()
        self.warning_messages = notices
        self.options_button.configure(
            text=M("!" if notices else "▾"),
            style="AnalysisWarning.TButton" if notices
                  else "AnalysisCompact.TButton")
        self.options_menu.entryconfigure("end",
            label=M("连错提醒（点击查看）" if notices else "连错提醒（无）"),
            state="normal" if notices else "disabled")
        self.draw()
