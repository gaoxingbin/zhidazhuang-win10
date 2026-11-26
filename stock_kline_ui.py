"""Independent visual-only stock-style K-line viewer for 81858.

Drawings are stored in their own JSON file. The original ledger is read only.
No chart signal or drawing ever enters a betting or accounting path.
"""
import json
import math
from pathlib import Path
import tkinter as tk
from tkinter import ttk, simpledialog, messagebox

from stock_kline_engine import StockKLine, MA_HOURS, MA_PERIODS, HANDS_PER_HOUR
from baccarat_long_indicators import chop_color, chop_label, lsi_color, INDICATOR_RED, INDICATOR_BLUE, INDICATOR_YELLOW
from boll_double60_90 import nearest_fib_levels, fibonacci_local_reference
from boll_mid_frame_137 import frame_levels, position_hint
from fibonacci_wave_92 import levels_for_wave, retracement_measure, visible_wave_reference
from auto_wave_fib_96 import ranked_fibonacci_levels, rolling_three_levels
from fibonacci_extensions_98 import BASE_RATIOS, ratio_levels, nearest_three
from wave_channel_ui_97 import WaveChannelOverlay97
from wave_explanations_99 import wave_detail, level_side
from manual_stake_board import ManualStakeBoard

RED = "#c92336"
BLUE = "#1558bb"
CONFLUENCE_PURPLE = "#b3233c"  # deep red Banker arrow; red K-line unchanged
CONFLUENCE_GREEN = "#16b96b"   # vivid dark green on a navy background
# B138 direction markers use the SAME banker/player palette as the K-lines.
# Shape, not new colours, distinguishes the BOLL direction-start signal.
DIRECTION_UP_RED = RED
DIRECTION_DOWN_BLUE = BLUE
BOLL_OUTER_WIDTH = 2.8
BOLL_MIDDLE_WIDTH = 3.2
# B137: gray dashed 0.25/0.75 frame edges + gray solid 0.50 midline.
MID_FRAME_EDGE_COLOR = "#00B7C7"  # B141 deeper cyan dashed 0.25/0.75 levels
MID_FRAME_MIDDLE_COLOR = "#cbd5e1"
BG = "#111827"
GRID = "#334155"
WHITE = "#dde5f0"
COLORS = ("#ffd166", "#4ecdc4", "#ff9f1c", "#b99af7", "#f77fbe",
          "#80ed99", "#87cefa", "#e9c46a")
FIBS = BASE_RATIOS
MODES = ("查看/移动", "趋势线", "水平支撑/压力", "垂直时间线", "射线",
         "箱体矩形", "平行通道", "水平通道", "三角整理", "黄金分割", "波段对比",
         "波浪1-5", "箭头", "测距", "文字标注", "删除标注")
POINTS = {"趋势线": 2, "水平支撑/压力": 1, "垂直时间线": 1, "射线": 2,
          "箱体矩形": 2, "平行通道": 3, "水平通道": 2, "三角整理": 3,
          "黄金分割": 2, "波段对比": 3, "波浪1-5": 6, "箭头": 2, "测距": 2, "文字标注": 1}


class StockKLineWindow(WaveChannelOverlay97):
    def __init__(self, app):
        self.app = app
        self.model = StockKLine()
        self.last_id = 0
        self.history_revision = None
        self.loading = False
        self.requested = False
        self._redraw_after_id = None
        self._refresh_after_id = None
        self._refresh_force = False
        self._refresh_requested = False
        self.start = None
        self.bars = 180
        self.selected = None
        # Independent read-only two-click K-line interval measurement (B114).
        self.range_first = None
        self.range_last = None
        self.range_choosing = False
        self._cursor_drag = False
        self._cursor_pixel = None  # move at pixel resolution, select discrete hands
        self.cursor_visible = True
        self._cursor_grabbed = False
        self._cursor_grab_x = None
        self._cursor_grab_y = None
        self._cursor_level = None
        self._cursor_moved = False
        self._fib_anchor_drag = None  # (annotation_index, endpoint_index)
        self._right_pan_start = None
        self._edge_direction = 0
        self._edge_timer = None
        self.pending = []
        self.annotations = []
        self.moving = None
        self.pan_start = None
        self.axis = None
        self.plot = None
        self._drawing_file = Path(app.controller.workspace.root) / "stock_kline_annotations.json"
        self._pane_file = Path(app.controller.workspace.root) / "stock_kline_panes_88.json"
        self.pane_ratios = [0.70, 0.15, 0.15]
        self.maximized_pane = None
        self._drag_divider = None
        self._pane_dividers = ()
        self._pane_spans = ()
        self._read_pane_prefs()
        self._read_drawings()

        self.window = tk.Toplevel(app.root)
        self.window.title("百家乐K线图｜独立股票技术分析（只读）")
        screen_w = self.window.winfo_screenwidth()
        screen_h = self.window.winfo_screenheight()
        self.window.geometry(f"{min(1380, screen_w - 30)}x{min(880, screen_h - 75)}+10+10")
        self.window.minsize(740, 540)
        self.window.protocol("WM_DELETE_WINDOW", self.close)

        left = ttk.Frame(self.window, padding=5)
        self.tools_panel = left
        ttk.Label(left, text="百家乐K线图", font=("Microsoft YaHei", 13, "bold")).pack(pady=(5, 8))
        self.mode = tk.StringVar(value=MODES[0])
        self.show_drawings = tk.BooleanVar(value=False)
        self.show_all_fib = tk.BooleanVar(value=False)  # default two; toggle now shows only three
        self.drawing_controls = ttk.Frame(left)
        self.drawing_button = ttk.Button(left, text="▸ 画线工具", command=self.toggle_tools)
        self.drawing_button.pack(fill="x", pady=2)
        mode_menu = ttk.Combobox(self.drawing_controls, textvariable=self.mode, values=MODES,
                                 state="readonly", width=18)
        mode_menu.pack(fill="x", pady=4)
        mode_menu.bind("<<ComboboxSelected>>", self.choose_tool)
        self.wave_button = ttk.Button(self.drawing_controls, text="波浪线（1–5浪）",
                                      command=lambda: self.activate_tool("波浪1-5"))
        self.wave_button.pack(fill="x", pady=2)
        self.fibonacci_button = ttk.Button(self.drawing_controls, text="黄金分割（百分比）",
                                           command=lambda: self.activate_tool("黄金分割"))
        self.fibonacci_button.pack(fill="x", pady=2)
        self.fib_display_button = ttk.Button(
            self.drawing_controls, text="显示附近三根黄金分割线",
            command=self.toggle_fibonacci_levels)
        self.fib_display_button.pack(fill="x", pady=2)
        self.wave_compare_button = ttk.Button(
            self.drawing_controls, text="波段对比（三点）",
            command=lambda: self.activate_tool("波段对比"))
        self.wave_compare_button.pack(fill="x", pady=2)
        ttk.Checkbutton(self.drawing_controls, text="显示已画线", variable=self.show_drawings,
                        command=self.toggle_drawings).pack(anchor="w")
        self.undo_button = ttk.Button(self.drawing_controls, text="撤销上一条画线", command=self.undo)
        self.undo_button.pack(fill="x", pady=2)
        self.clear_button = ttk.Button(self.drawing_controls, text="清除全部画线", command=self.clear_drawings)
        self.clear_button.pack(fill="x", pady=2)

        self.indicator_controls = ttk.Frame(left)
        self.indicator_button = ttk.Button(left, text="▸ 指标", command=self.toggle_indicators)
        self.indicator_button.pack(fill="x", pady=2)
        self.show_ma = {period: tk.BooleanVar(value=False) for period in MA_PERIODS}
        self.show_boll = tk.BooleanVar(value=True)
        self.show_trade_signals = tk.BooleanVar(value=False)
        ttk.Checkbutton(left, text="买卖信号", variable=self.show_trade_signals,
                        command=self.draw).pack(fill="x", pady=2)
        self.show_sideways_frame = tk.BooleanVar(value=False)  # within BOLL; display-only
        self.boll_sideways_hands = tk.StringVar(value="5")  # B135 user-toggle: 3/4/5, default 5
        self.show_auto_wave = tk.BooleanVar(value=False)  # 5-unit major
        self.show_minor_wave = tk.BooleanVar(value=True)  # 3-unit minor
        self.show_rebound_channel = tk.BooleanVar(value=True)  # independent support/resistance overlay
        self.wave_explanation_visible = False
        self.show_subpanes = tk.BooleanVar(value=False)  # CHOP only
        self.show_lsi = tk.BooleanVar(value=True)
        self.show_macd = tk.BooleanVar(value=False)
        self.show_kdj = tk.BooleanVar(value=False)
        self.show_rsi = tk.BooleanVar(value=False)
        self.lsi_period = tk.StringVar(value="120")
        self.show_strength = tk.BooleanVar(value=False)  # v90: keep legacy text off by default; arrows are separate
        # Permanently visible controls: hiding the "指标" section must NOT
        # hide these direct wave switches (a frequent v98 usability issue).
        self.minor_wave_button = ttk.Button(left, text="隐藏蓝色小浪（3格）",
                                            command=lambda: self.toggle_wave_line("minor"))
        self.minor_wave_button.pack(fill="x", pady=(5, 2))
        self.major_wave_button = ttk.Button(left, text="显示黄色大浪（5格）",
                                            command=lambda: self.toggle_wave_line("major"))
        self.major_wave_button.pack(fill="x", pady=2)
        self.wave_explanation_button = ttk.Button(left, text="显示波浪说明",
                                                  command=self.toggle_wave_explanation)
        self.wave_explanation_button.pack(fill="x", pady=2)
        ttk.Label(self.indicator_controls, text="小时均线").pack(anchor="w")
        averages = ttk.Frame(self.indicator_controls)
        averages.pack(fill="x")
        for i, (hours, period) in enumerate(zip(MA_HOURS, MA_PERIODS)):
            ttk.Checkbutton(averages, text=f"{hours}h", variable=self.show_ma[period],
                            command=self.draw).grid(row=i // 2, column=i % 2, sticky="w")
        for title, var in (("3格小浪黄金分割", self.show_minor_wave),
                           ("5格大浪黄金分割", self.show_auto_wave),
                           ("支撑／压力四线", self.show_rebound_channel),
                           ("BOLL(20,2)", self.show_boll), ("MACD(12,26,9)", self.show_macd),
                           ("KDJ(9,3,3)", self.show_kdj), ("RSI(14)", self.show_rsi),
                           ("庄闲强弱", self.show_strength),
                           ("CHOP 副图", self.show_subpanes), ("LSI 副图", self.show_lsi)):
            command = self.draw
            if var is self.show_minor_wave:
                command = lambda: self._apply_wave_choice("minor", self.show_minor_wave.get())
            elif var is self.show_auto_wave:
                command = lambda: self._apply_wave_choice("major", self.show_auto_wave.get())
            ttk.Checkbutton(self.indicator_controls, text=title, variable=var,
                            command=command).pack(anchor="w")
        ttk.Checkbutton(self.indicator_controls,
                        text="中轨参考框（青虚线.25/.75，灰实线.50）",
                        variable=self.show_sideways_frame,
                        command=self.draw).pack(anchor="w")
        direction_controls = ttk.Frame(self.indicator_controls)
        direction_controls.pack(fill="x", pady=2)
        ttk.Label(direction_controls, text="方向启动：横盘口数").pack(side="left")
        ttk.Combobox(direction_controls, textvariable=self.boll_sideways_hands,
                     values=("3", "4", "5"), state="readonly", width=3).pack(side="left", padx=4)
        self.boll_sideways_hands.trace_add("write", lambda *_: self.draw())
        lsi_switch = ttk.Frame(self.indicator_controls)
        lsi_switch.pack(fill="x", pady=2)
        ttk.Label(lsi_switch, text="LSI 周期 ▾").pack(side="left")
        ttk.Combobox(lsi_switch, textvariable=self.lsi_period, values=("120", "60"),
                     state="readonly", width=5).pack(side="left", padx=4)
        self.lsi_period.trace_add("write", lambda *_: self.draw())
        # Hidden on startup: detailed direction guidance never overlays the candles.
        self.boll_help_expanded = False
        self.boll_help_button = ttk.Button(self.indicator_controls, text="▸ 布林线使用说明",
                                           command=self.toggle_boll_help)
        self.boll_help_button.pack(fill="x", pady=(4, 0))
        self.boll_help_frame = ttk.Frame(self.indicator_controls, padding=(5, 3))
        ttk.Label(self.boll_help_frame,
                  text=("深红色↑：双六成庄强＋K线沿上轨，或下轨反弹两口并转为庄强。"
                        "\n深绿色↓：双六成闲强＋K线沿下轨，或上轨回落两口并转为闲强。"
                        "\n沿轨：最近5口至少3口接近对应轨道；反转追溯最多20口。"
                        "\n中轨反复震荡、指标方向相反时不出箭头。"
                        "\n只有当根K线结束才确认，只作观察，不自动下注；"
                        "百家乐历史走势不保证下一口结果。"
                        "\n方向启动：先连续3/4/5口 %B 在0.25～0.75，"
                        "本口 >0.75 红色◆向上启动，<0.25 蓝色◆向下启动。"
                        "\n方向信号只画红/蓝菱形，不画上下文字；原庄闲箭头保留。"
                        "\nB138青色虚线框：上限%B=0.75、灰色实线中线0.50、下限0.25；"
                        "灰线随布林带移动，显示横盘K线在框内的位置。"
                        "\n只有越界且满足横盘口数才画菱形；不再叠加重复箭头。"
                        "\n布林线上下轨与中轨已加粗，信号仅供观察。"
                        "这是横盘脱离标记，不是后续趋势保证。"),
                  justify="left", wraplength=165, font=("Microsoft YaHei", 9)).pack(fill="x")
        self.hide_indicators_button = ttk.Button(self.indicator_controls, text="关闭全部指标",
                                                 command=self.hide_indicators)
        self.hide_indicators_button.pack(fill="x", pady=2)
        ttk.Separator(left).pack(fill="x", pady=10)
        ttk.Button(left, text="放大 +", command=lambda: self.zoom(.7)).pack(fill="x", pady=2)
        ttk.Button(left, text="缩小 -", command=lambda: self.zoom(1.4)).pack(fill="x", pady=2)
        ttk.Button(left, text="回到最新", command=self.latest).pack(fill="x", pady=2)
        self.cursor_button = ttk.Button(
            left, text="隐藏十字光标", command=self.toggle_cursor_visibility)
        self.cursor_button.pack(fill="x", pady=2)
        self.range_button = ttk.Button(
            left, text="区间统计：选两根K线", command=self.begin_range_selection)
        self.range_button.pack(fill="x", pady=2)
        ttk.Button(left, text="清除区间统计",
                   command=self.clear_range_selection).pack(fill="x", pady=2)
        ttk.Button(left, text="刷新庄闲历史", command=lambda: self.refresh(force=True)).pack(fill="x", pady=2)
        ttk.Label(left, text="滚轮缩放｜中键左右平移\n选“查看/移动”可拖动线条\n右键取消当前画线\n每110有效口 = 1小时\n和牌不产生K线", justify="left",
                  foreground="#626a75").pack(anchor="w", pady=(14, 0))

        right = ttk.Frame(self.window)
        right.pack(side="left", fill="both", expand=True)
        header = ttk.Frame(right)
        header.pack(fill="x")
        self.tools_toggle = ttk.Button(header, text="工具 ▸", width=7,
                                       command=self.toggle_tools_panel)
        self.tools_toggle.pack(side="left", padx=(4, 2))
        self.stats_toggle = ttk.Button(header, text="统计 ▸", width=7,
                                       command=self.toggle_stats_panel)
        self.stats_toggle.pack(side="left", padx=(2, 4))
        self.manual_stake_board = ManualStakeBoard(header, app.controller.workspace.root)
        self.manual_stake_board.pack(side="left", fill="x", expand=True)

        self.stats_panel = ttk.Frame(right)
        self.status = tk.StringVar(value="正在读取历史庄闲……")
        ttk.Label(self.stats_panel, textvariable=self.status, padding=(8, 1)).pack(anchor="w")
        self.direction_start_status = tk.StringVar(value="BOLL方向启动：等待已完成K线")
        self.direction_start_label = ttk.Label(self.stats_panel, textvariable=self.direction_start_status, padding=(8, 1),
                  font=("Microsoft YaHei", 10, "bold"))
        self.detail = tk.StringVar(value="庄红涨1点，闲蓝跌1点；所有指标按股票公式，绝不参与资金计算。")
        self.detail_label = ttk.Label(self.stats_panel, textvariable=self.detail, padding=(8, 0))
        self.detail_label.pack(anchor="w")
        self.range_status = tk.StringVar(
            value="区间统计：点击左侧按钮，再用鼠标依次点击两根K线（含两端）。")
        ttk.Label(self.stats_panel, textvariable=self.range_status, padding=(8, 2),
                  font=("Microsoft YaHei", 11, "bold")).pack(anchor="w")
        self.drawing_status = tk.StringVar()
        ttk.Label(self.stats_panel, textvariable=self.drawing_status, padding=(8, 0)).pack(anchor="w")
        self.wave_explanation_frame = ttk.Frame(right, padding=(8, 4))
        self.wave_explanation_text = tk.StringVar(value="尚未加载波浪计算。")
        ttk.Label(self.wave_explanation_frame, textvariable=self.wave_explanation_text,
                  justify="left", wraplength=950, font=("Microsoft YaHei", 9),
                  padding=(5, 3)).pack(fill="x")
        self.canvas = tk.Canvas(right, background=BG, highlightthickness=0, takefocus=1)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", self.request_draw)
        self.canvas.bind("<Button-1>", self.click)
        self.canvas.bind("<B1-Motion>", self.drag_selected)
        self.canvas.bind("<ButtonRelease-1>", self.end_drag)
        self.canvas.bind("<ButtonPress-3>", self.right_click_or_cancel)
        self.canvas.bind("<B3-Motion>", self.right_drag_pan)
        self.canvas.bind("<ButtonRelease-3>", self.right_pan_end)
        self.window.bind("<Left>", self.key_left)
        self.window.bind("<Right>", self.key_right)
        self.window.bind("<Up>", self.key_up)
        self.window.bind("<Down>", self.key_down)
        self.window.bind("<Home>", self.key_home)
        self.window.bind("<End>", self.key_end)
        self.canvas.bind("<MouseWheel>", self.mousewheel)
        self.canvas.bind("<ButtonPress-2>", self.pan_begin)
        self.canvas.bind("<B2-Motion>", self.pan_move)
        self.canvas.bind("<ButtonRelease-2>", self.pan_end)
        self.canvas.bind("<Double-Button-1>", self.toggle_pane_maximize)
        self.canvas.bind("<Motion>", self.pane_cursor)
        ttk.Label(left, text="↑放大  ↓缩小｜←左移  →右移\nCtrl+←/→逐口选择｜滚轮缩放\n鼠标拖白线跨窗连续滚动｜轻点白线隐藏\n隐藏后双击K线恢复｜右键拖动平移\nHome/End跳首尾｜双击放大/还原",
                  foreground="#626a75", justify="left", wraplength=155).pack(anchor="w", pady=(5, 0))
        self.scrollbar = ttk.Scrollbar(right, orient="horizontal", command=self.scroll)
        self.scrollbar.pack(fill="x", side="bottom")
        self._queue_refresh()

    def toggle_tools_panel(self):
        if self.tools_panel.winfo_manager():
            self.tools_panel.pack_forget()
            self.tools_toggle.configure(text="工具 ▸")
        else:
            self.tools_panel.pack(side="left", fill="y", before=self.canvas.master)
            self.tools_toggle.configure(text="工具 ▾")

    def toggle_stats_panel(self):
        if self.stats_panel.winfo_manager():
            self.stats_panel.pack_forget()
            self.stats_toggle.configure(text="统计 ▸")
        else:
            self.stats_panel.pack(fill="x", after=self.manual_stake_board.master)
            self.stats_toggle.configure(text="统计 ▾")

    def begin_range_selection(self):
        """Start a new independent two-click interval; no bet data is changed."""
        self.range_first = None
        self.range_last = None
        self.range_choosing = True
        self._cursor_drag = False
        self._cursor_grabbed = False
        self._fib_anchor_drag = None
        self.moving = None
        self.pending.clear()
        self.range_button.configure(text="区间统计：等待第1根K线")
        self.range_status.set("区间统计：请点击起点K线，再点击终点K线。")
        self.draw()

    def clear_range_selection(self):
        """Clear only measurement marks; never delete other chart drawings."""
        self.range_choosing = False
        self.range_first = None
        self.range_last = None
        self.range_button.configure(text="区间统计：选两根K线")
        self.range_status.set("区间统计已清除；点击左侧按钮可重新选择。")
        self.draw()

    def _pick_range_hand(self, index):
        """Record one clicked candle; either chronological order is allowed."""
        if not self.range_choosing or not (0 <= index < self.model.count):
            return
        if self.range_first is None:
            self.range_first = index
            self.range_button.configure(text="区间统计：等待第2根K线")
            self.range_status.set(f"已选第{index+1:,}口为起点；请点击终点K线。")
        else:
            self.range_last = index
            self.range_choosing = False
            self.range_button.configure(text="重新选择区间")
            self._update_range_stats()
        self._select_hand(index)
        self.draw()

    def _update_range_stats(self):
        if self.range_first is None or self.range_last is None:
            return
        if max(self.range_first, self.range_last) >= self.model.count:
            self.range_first = self.range_last = None
            self.range_choosing = False
            self.range_button.configure(text="区间统计：选两根K线")
            self.range_status.set("庄闲历史已缩短，原区间已失效；请重新选择。")
            return
        result = self.model.range_summary(self.range_first, self.range_last)
        diff = result["difference"]
        lead = (f"庄比闲多{diff:,}口" if diff > 0
                else f"闲比庄多{-diff:,}口" if diff < 0 else "庄闲相同")
        self.range_status.set(
            f'区间第{result["start"]:,}—{result["end"]:,}口（含两端）｜'
            f'共{result["hands"]:,}口｜庄{result["banker"]:,}｜'
            f'闲{result["player"]:,}｜{lead}')

    def _draw_range_overlay(self, first, last):
        """Thin boundary guides on the main pane; candles remain unobscured."""
        if self.axis is None or self.range_first is None:
            return
        top, bottom = self.axis["top"], self.axis["bottom"]
        selections = (("起", self.range_first), ("终", self.range_last))
        coords = []
        for label, index in selections:
            if index is None or not first <= index < last:
                continue
            x = self._x(index)
            coords.append(x)
            self.canvas.create_line(x, top+2, x, bottom-2,
                                    fill="#ffe08a", dash=(5, 4), width=2,
                                    tags=("kline_range_114",))
            self.canvas.create_text(x+4, top+25, text=label, anchor="w",
                                    fill="#ffe08a", font=("Microsoft YaHei", 10, "bold"),
                                    tags=("kline_range_114",))
        if len(coords) == 2:
            self.canvas.create_line(coords[0], top+12, coords[1], top+12,
                                    fill="#ffe08a", dash=(3, 3), width=2,
                                    tags=("kline_range_114",))

    def toggle_cursor_visibility(self, visible=None):
        """Hide/show the cursor without changing its saved selection."""
        self.cursor_visible = (not self.cursor_visible if visible is None
                               else bool(visible))
        self._cursor_drag = False
        self._cursor_grabbed = False
        self._cursor_pixel = None
        self._stop_edge_timer()
        self.cursor_button.configure(
            text="隐藏十字光标" if self.cursor_visible else "显示十字光标")
        if self.cursor_visible and self.selected is None and self.model.count:
            self.selected = self.visible()[1] - 1
        self.draw()

    def toggle_wave_line(self, which):
        """Show one wave model and its corresponding Fibonacci levels."""
        if which == "minor":
            var = self.show_minor_wave
        elif which == "major":
            var = self.show_auto_wave
        else:
            raise ValueError("unknown wave line")
        self._apply_wave_choice(which, not var.get())

    def _apply_wave_choice(self, which, enable):
        self.show_minor_wave.set(enable and which == "minor")
        self.show_auto_wave.set(enable and which == "major")
        self.draw()

    def toggle_wave_explanation(self):
        """One click opens/closes textual wave measurements above the plot."""
        self.wave_explanation_visible = not self.wave_explanation_visible
        if self.wave_explanation_visible:
            self.wave_explanation_frame.pack(fill="x", before=self.canvas)
            self.wave_explanation_button.configure(text="隐藏波浪说明")
            self._update_wave_explanation()
        else:
            self.wave_explanation_frame.pack_forget()
            self.wave_explanation_button.configure(text="显示波浪说明")

    def _update_wave_explanation(self, index=None):
        if not self.wave_explanation_visible:
            return
        if index is None:
            index = self.visible()[1] - 1
        if not 0 <= index < self.model.count:
            self.wave_explanation_text.set("尚无有效庄闲K线，无法计算波浪。")
            return
        entries = []
        for threshold, enabled, title in ((3, self.show_minor_wave.get(), "蓝色3格小浪"),
                                           (5, self.show_auto_wave.get(), "黄色5格大浪")):
            if enabled:
                entries.append(wave_detail(self.model, threshold, index, title))
            else:
                entries.append(f"{title}：已隐藏（点击左侧按钮可重新显示）。")
        entries.append("以上是历史波段及其黄金比例参考位置；不是实际支撑，也不预测下一口。")
        self.wave_explanation_text.set("\n\n".join(entries))

    def toggle_boll_help(self):
        self.boll_help_expanded = not self.boll_help_expanded
        if self.boll_help_expanded:
            self.boll_help_frame.pack(fill="x", pady=(0, 4))
            self.boll_help_button.configure(text="▾ 布林线使用说明")
        else:
            self.boll_help_frame.pack_forget()
            self.boll_help_button.configure(text="▸ 布林线使用说明")

    def toggle_tools(self):
        self.toggle_section(self.drawing_controls, self.drawing_button, "画线工具")

    def toggle_indicators(self):
        self.toggle_section(self.indicator_controls, self.indicator_button, "指标")

    @staticmethod
    def toggle_section(frame, button, label):
        if frame.winfo_manager():
            frame.pack_forget()
            button.configure(text="▸ " + label)
        else:
            frame.pack(fill="x", after=button)
            button.configure(text="▾ " + label)

    def activate_tool(self, tool):
        self.mode.set(tool)
        self.choose_tool()

    def choose_tool(self, _event=None):
        self.pending.clear()
        self.moving = None
        tool = self.mode.get()
        if tool != MODES[0]:
            self.show_drawings.set(True)
        hint = {
            "波浪1-5": "波浪线：依次点击起点和第1至第5浪终点，共6点。",
            "黄金分割": "普通黄金分割：点击同一波的高点和低点两次。",
            "波段对比": "前一波 A起点→B终点→后一波 C终点，依次点击三次；对比两波的黄金分割比例。",
        }.get(tool, "")
        self.drawing_status.set(hint)
        self.draw()

    def cancel_pending(self, _event=None):
        if self.pending:
            self.pending.clear()
            self.drawing_status.set("已取消本次未完成的画线。")
            self.draw()

    def hide_indicators(self):
        for var in (*self.show_ma.values(), self.show_boll, self.show_sideways_frame, self.show_auto_wave,
                    self.show_minor_wave, self.show_rebound_channel, self.show_macd,
                    self.show_kdj, self.show_rsi, self.show_strength,
                    self.show_trade_signals, self.show_subpanes, self.show_lsi):
            var.set(False)
        self.minor_wave_button.configure(text="显示蓝色小浪（3格）")
        self.major_wave_button.configure(text="显示黄色大浪（5格）")
        self.drawing_status.set("均线、布林线及其他技术指标已关闭。")
        self.draw()

    def toggle_drawings(self):
        self.pending.clear()
        self.moving = None
        if not self.show_drawings.get():
            self.mode.set(MODES[0])
        self.draw()

    def toggle_fibonacci_levels(self):
        """102: replace excessive all-lines display with three adjacent lines."""
        self.show_all_fib.set(not self.show_all_fib.get())
        self.fib_display_button.configure(
            text=("切回附近两根黄金分割线" if self.show_all_fib.get()
                  else "显示附近三根黄金分割线"))
        self.show_drawings.set(True)
        self.drawing_status.set(
            "黄金分割：只显示下方、当前、上方相邻三根线。" if self.show_all_fib.get()
            else "黄金分割：恢复当前档与下一档两根线。")
        self.draw()

    def alive(self):
        return self.window is not None and self.window.winfo_exists()

    def request_draw(self, event=None):
        """Coalesce rapid resize, pan and zoom events into one redraw."""
        if self.alive() and self._redraw_after_id is None:
            self._redraw_after_id = self.window.after(32, self._run_queued_draw)

    def _run_queued_draw(self):
        self._redraw_after_id = None
        if self.alive():
            self.draw()

    def _queue_refresh(self, force=False, delay=60):
        """One queued history refresh, even under repeated account updates."""
        if not self.alive():
            return
        self._refresh_force = self._refresh_force or bool(force)
        if self.loading:
            self._refresh_requested = True
            return
        if self._refresh_after_id is None:
            self._refresh_after_id = self.window.after(delay, self._run_queued_refresh)

    def _run_queued_refresh(self):
        self._refresh_after_id = None
        if not self.alive():
            return
        force = self._refresh_force
        self._refresh_force = False
        self.refresh(force=force)

    def close(self):
        for timer in (self._redraw_after_id, self._refresh_after_id):
            if timer is not None:
                try:
                    self.window.after_cancel(timer)
                except tk.TclError:
                    pass
        self._redraw_after_id = self._refresh_after_id = None
        self._stop_edge_timer()
        self.manual_stake_board.save_now()
        self._save_drawings()
        if self.alive():
            self.window.destroy()

    def _read_drawings(self):
        try:
            saved = json.loads(self._drawing_file.read_text(encoding="utf-8"))
            if isinstance(saved, list):
                self.annotations = [a for a in saved
                                    if a.get("tool") in POINTS and isinstance(a.get("points"), list)]
        except (OSError, ValueError, TypeError, AttributeError):
            self.annotations = []

    def _save_drawings(self):
        try:
            self._drawing_file.parent.mkdir(parents=True, exist_ok=True)
            scratch = self._drawing_file.with_suffix(".tmp")
            scratch.write_text(json.dumps(self.annotations, ensure_ascii=False), encoding="utf-8")
            scratch.replace(self._drawing_file)
            return True
        except OSError as error:
            if self.alive():
                self.drawing_status.set("画线保存失败：" + str(error))
            return False

    def on_main_refresh(self, view):
        if not self.alive():
            return
        data = view.get("three_bead_road") or {}
        expected = int(view["state"]["S"])
        recent_id = int(data.get("latest_event_id") or 0)
        # A middle-hand B/P or zero-stake correction preserves both the count
        # and the last event ID. The committed history revision is authoritative.
        if view.get("kline_revision") != self.history_revision:
            self._queue_refresh(force=True)
        elif expected != self.model.count or (recent_id and recent_id != self.last_id):
            self._queue_refresh()

    def refresh(self, force=False):
        if not self.alive():
            return
        if self.loading:
            self._refresh_requested = True
            self._refresh_force = self._refresh_force or bool(force)
            return
        if self.app.busy:
            self._queue_refresh(force=force, delay=180)
            return
        self.loading = True
        start = 0 if force else self.model.count
        anchor = None if start == 0 else self.last_id

        def task():
            try:
                data = self.app.controller.kline_read(start=start, expected_last_id=anchor)
                # Full historical replays stay on the controller's worker.
                if data["start"] == 0:
                    rebuilt = StockKLine()
                    rebuilt.extend(data.pop("symbols"))
                    data["rebuilt"] = rebuilt
                return data
            except Exception as error:
                # Always reach done() to release loading on read/compute errors.
                return {"read_error": str(error)}

        def done(data):
            self.loading = False
            if not self.alive():
                return
            if "read_error" in data:
                self.status.set("K线历史读取失败，可点刷新庄闲历史重试：" + data["read_error"])
            else:
                try:
                    if "rebuilt" in data:
                        self.model = data["rebuilt"]
                    else:
                        self.model.extend(data["symbols"])
                    self.last_id = data["last_id"]
                    self.history_revision = data.get("kline_revision")
                    if self.model.count != data["total"]:
                        self.status.set("记录数校验不一致，请重新载入（原账本未修改）")
                    else:
                        self.request_draw()
                except (KeyError, ValueError, IndexError, TypeError) as error:
                    self.status.set("K线处理失败，点击刷新庄闲历史重试：" + str(error))
            if self._refresh_requested:
                self._refresh_requested = False
                forced = self._refresh_force
                self._refresh_force = False
                self._queue_refresh(force=forced, delay=40)

        # Uses the existing controller worker thread; never touches Tk/SQLite
        # on a background thread other than through app.submit.
        ok = self.app.submit(task, done, "百家乐K线图正在只读读取庄闲……")
        if not ok:
            self.loading = False
            self._queue_refresh(force=force, delay=180)

    def visible(self):
        n = self.model.count
        if not n:
            return 0, 0
        span = min(self.bars, n)
        if self.start is None:
            return n - span, n
        start = min(max(0, self.start), n - span)
        return start, start + span

    def latest(self):
        self.start = None
        self.request_draw()

    def zoom(self, factor):
        first, last = self.visible()
        old_span = max(1, last - first)
        focus = self.selected if self.selected is not None and first <= self.selected < last else (first+last)//2
        anchor = (focus-first)/old_span
        old_bars = self.bars
        self.bars = max(8, min(5000, int(round(self.bars * factor))))
        if self.bars == old_bars:
            return
        span = min(self.bars, self.model.count)
        self.start = max(0, min(max(0, self.model.count-span), int(focus-anchor*span)))
        self.request_draw()

    def mousewheel(self, event):
        if event.state & 1:
            self.shift(-1 if event.delta > 0 else 1)
        else:
            self.zoom(.8 if event.delta > 0 else 1.25)

    def shift(self, steps):
        first, _ = self.visible()
        self.start = max(0, first + steps * max(1, self.bars // 6))
        self.request_draw()

    def scroll(self, action, value, units=None):
        total = self.model.count
        if not total:
            return
        if action == "moveto":
            self.start = int(float(value) * total)
        else:
            self.shift(int(value) * (self.bars if units == "pages" else max(1, self.bars // 8)))
            return
        self.request_draw()

    def pan_begin(self, event):
        self.canvas.focus_set()
        self.pan_start = (event.x, self.visible()[0])

    def pan_move(self, event):
        if self.pan_start and self.plot and self.model.count:
            _, _, width, _ = self.plot
            span = max(1, self.visible()[1] - self.visible()[0])
            pixels_per_candle = width / span
            new_start = self.pan_start[1] - int(round((event.x - self.pan_start[0]) / max(.01, pixels_per_candle)))
            self._pan_to(new_start)

    def pan_end(self, event):
        self.pan_start = None

    def _pan_to(self, index):
        span = min(self.bars, self.model.count)
        start = max(0, min(max(0, self.model.count-span), int(index)))
        if start != self.visible()[0]:
            self.start = start
            self.request_draw()
        return start

    def right_click_or_cancel(self, event):
        self.canvas.focus_set()
        if self.mode.get() != "查看/移动" or self.pending:
            self.cancel_pending(event)
            self._right_pan_start = None
            return
        self._right_pan_start = (event.x, self.visible()[0])

    def right_drag_pan(self, event):
        if self._right_pan_start is None:
            return
        span = max(1, self.visible()[1] - self.visible()[0])
        width = max(1, self.canvas.winfo_width()-136)
        delta = round((event.x-self._right_pan_start[0]) * span / width)
        self._pan_to(self._right_pan_start[1] - delta)

    def right_pan_end(self, event):
        self._right_pan_start = None

    @staticmethod
    def _editing_keyboard_widget(event):
        """Avoid stealing arrow keys from note editors and option selectors."""
        return event is not None and isinstance(
            event.widget, (tk.Entry, ttk.Entry, tk.Text, ttk.Combobox))

    def _keyboard_pan(self, direction):
        """Arrow keys move the visible chart, not the selected candle."""
        if not self.model.count:
            return
        first, last = self.visible()
        delta = max(1, (last - first) // 20)  # approx. 5% of current view
        self._pan_to(first + direction * delta)

    def key_left(self, event=None):
        if self._editing_keyboard_widget(event):
            return
        self._cursor_pixel = None
        if event is not None and event.state & 0x0004:
            # Preserve v89 per-hand crosshair navigation on Ctrl+arrows.
            self._key_step(-1, event)
        else:
            self._keyboard_pan(-1)
        return "break"

    def key_right(self, event=None):
        if self._editing_keyboard_widget(event):
            return
        self._cursor_pixel = None
        if event is not None and event.state & 0x0004:
            self._key_step(1, event)
        else:
            self._keyboard_pan(1)
        return "break"

    def key_up(self, event=None):
        if self._editing_keyboard_widget(event):
            return
        self.zoom(.8)  # fewer candles visible, larger candles
        return "break"

    def key_down(self, event=None):
        if self._editing_keyboard_widget(event):
            return
        self.zoom(1.25)  # more candles visible, smaller candles
        return "break"

    def _key_step(self, direction, event=None):
        self._cursor_level = None
        if not self.model.count:
            return
        step = 10 if event is not None and (event.state & 1) else 1
        initial = self.selected
        if initial is None:
            initial = self.visible()[1] if direction < 0 else self.visible()[0]-1
        self._select_hand(initial + direction*step)

    def key_home(self, event=None):
        if event is not None and isinstance(event.widget, (tk.Entry, ttk.Entry)):
            return  # Keep native caret navigation when editing manual notes.
        self._cursor_level = None
        self._cursor_pixel = None
        if self.model.count:
            self._select_hand(0)
        return "break"

    def key_end(self, event=None):
        if event is not None and isinstance(event.widget, (tk.Entry, ttk.Entry)):
            return  # Keep native caret navigation when editing manual notes.
        self._cursor_level = None
        self._cursor_pixel = None
        if self.model.count:
            self._select_hand(self.model.count-1)
        return "break"

    def _x(self, candle_index):
        first, last, left, width = self.axis["first"], self.axis["last"], self.axis["left"], self.axis["width"]
        return left + (candle_index - first + .5) * width / max(1, last - first)

    def _y(self, point):
        axis = self.axis
        return axis["bottom"] - (point - axis["low"]) / (axis["high"] - axis["low"]) * (axis["bottom"] - axis["top"])

    def _point(self, event):
        if not self.axis:
            return None
        a = self.axis
        index = a["first"] + int((event.x - a["left"]) / a["width"] * (a["last"] - a["first"]))
        # Clicks near the right chart edge must not jump into a hidden future
        # candle when the user is examining an older middle portion.
        index = max(a["first"], min(a["last"] - 1, index))
        value = a["low"] + (a["bottom"] - event.y) / (a["bottom"] - a["top"]) * (a["high"] - a["low"])
        value = max(a["low"], min(a["high"], value))
        return [index, round(value, 2)]

    def _on_selected_cursor(self, event):
        """Grab the white indicator line anywhere through all three panes."""
        line = self.canvas.find_withtag("kline_crosshair")
        if not line or self.selected is None:
            return False
        coords = self.canvas.coords(line[0])
        return bool(self.cursor_visible and coords and abs(event.x - coords[0]) <= 13 and
                    24 <= event.y <= self.canvas.winfo_height() - 25)

    def _nearest_fib_anchor(self, event):
        if not self.axis or not self.show_drawings.get():
            return None
        closest, distance = None, 13.0
        for index, entry in enumerate(self.annotations):
            if entry.get("tool") not in ("黄金分割", "波段对比"):
                continue
            for endpoint, point in enumerate(entry["points"][:3]):
                if not self.axis["first"] <= point[0] < self.axis["last"]:
                    continue
                d = math.hypot(self._x(point[0]) - event.x,
                               self._y(point[1]) - event.y)
                if d < distance:
                    closest, distance = (index, endpoint), d
        return closest

    def click(self, event):
        self.canvas.focus_set()
        self._stop_edge_timer()
        if self._drag_divider is not None:
            return
        if self._divider_near(event.y) is not None and self.maximized_pane is None:
            self._drag_divider = self._divider_near(event.y)
            self.moving = None
            return
        if not self.model.count:
            return
        # In measurement mode two clicks select B/P candles; regular tools
        # and the historical white crosshair are otherwise untouched.
        if self.range_choosing:
            axis = self.axis
            if (axis is not None and axis["top"] <= event.y <= axis["bottom"]
                    and axis["left"] <= event.x <= axis["right"]):
                point = self._point(event)
                if point is not None:
                    self._pick_range_hand(point[0])
            return "break"
        # Crosshair selection is valid over all three synchronized panes.
        # Drawing tools remain limited to the main OHLC pane.
        tool = self.mode.get()
        # Existing white line stays draggable even with a drawing tool active.
        if tool != "查看/移动" and self._on_selected_cursor(event):
            self._cursor_drag = True
            self._cursor_grabbed = True
            self._cursor_grab_x = float(event.x)
            self._cursor_grab_y = float(event.y)
            self._cursor_moved = False
            self._cursor_pixel = float(event.x)
            self._fib_anchor_drag = None
            self.moving = None
            self._move_crosshair(event.x, event.y)
            return
        # Native stock-style crosshair: select ANY candle from any of the
        # three vertically aligned panes, then drag smoothly without redrawing
        # hundreds of bars on every pointer-motion event.
        if tool == "查看/移动":
            first, last = self.visible()
            left, right = 64, self.canvas.winfo_width() - 72
            if not first < last or not left <= event.x <= right:
                return
            index = min(last - 1, max(first, first + int(
                (event.x - left) * (last-first) / max(1, right-left))))
            in_main = (self.axis is not None and
                       self.axis["top"] <= event.y <= self.axis["bottom"])
            # Priority: grab existing white cursor first. When moving a
            # Fibonacci endpoint, change ONLY that selected endpoint.
            grab_cursor = self._on_selected_cursor(event)
            self._cursor_grabbed = grab_cursor
            self._cursor_grab_x = float(event.x) if grab_cursor else None
            self._cursor_grab_y = float(event.y) if grab_cursor else None
            self._cursor_moved = False
            self._fib_anchor_drag = (
                None if grab_cursor or not in_main
                else self._nearest_fib_anchor(event))
            self.moving = (
                None if grab_cursor or self._fib_anchor_drag is not None
                else self.nearest(event) if in_main else None)
            self._cursor_drag = grab_cursor or (
                self.moving is None and self._fib_anchor_drag is None)
            self.drag_origin = self._point(event) if in_main else None
            if self._cursor_drag:
                self._cursor_pixel = float(event.x)
                self._set_cursor_level(event.y)
                self._select_hand(index)
                self._draw_crosshair_only()
            else:
                self._cursor_pixel = None
            return
        if (not self.axis or not self.axis["top"] <= event.y <= self.axis["bottom"]):
            return
        xy = self._point(event)
        if xy is None:
            return
        if tool in ("黄金分割", "波段对比"):
            # Magnetic capture of the tip of the selected historical candle,
            # allowing precise highs/lows without needing 1-pixel mouse clicks.
            candle_index = xy[0]
            high_y = self._y(self.model.highs[candle_index])
            low_y = self._y(self.model.lows[candle_index])
            if abs(event.y - high_y) <= 10:
                xy[1] = float(self.model.highs[candle_index])
            elif abs(event.y - low_y) <= 10:
                xy[1] = float(self.model.lows[candle_index])
        if tool == "删除标注":
            index = self.nearest(event)
            if index is not None:
                self.annotations.pop(index)
                self._save_drawings()
                self.draw()
            return
        if tool not in POINTS:
            return
        self.pending.append(xy)
        if tool == "波段对比" and len(self.pending) > 1:
            if self.pending[-1][0] <= self.pending[-2][0]:
                self.pending.pop()
                self.drawing_status.set("波段对比：按时间从左到右选择 A、B、C 三个点。")
                self.draw()
                return
        self.drawing_status.set(f"{tool}：已选 {len(self.pending)}/{POINTS[tool]} 点")
        if len(self.pending) >= POINTS[tool]:
            item = {"tool": tool, "points": self.pending[:]}
            if tool == "文字标注":
                label = simpledialog.askstring("文字标注", "输入图表上的文字：", parent=self.window)
                if not label:
                    self.pending = []
                    return
                item["label"] = label[:80]
            if tool == "波段对比":
                try:
                    result = retracement_measure(item["points"])
                except ValueError as exc:
                    self.pending = []
                    self.drawing_status.set(str(exc))
                    self.draw()
                    return
                self.drawing_status.set(
                    f"前波{result['previous_direction']}{result['previous_points']:g}点｜"
                    f"后波{result['following_direction']}{result['following_points']:g}点｜"
                    f"黄金分割比例 {result['ratio']:.1%}")
            self.annotations.append(item)
            self.pending = []
            if self._save_drawings():
                if tool != "波段对比":
                    self.drawing_status.set(f"已画好：{tool}。")
            else:
                self.annotations.pop()
        self.draw()

    def _indicator_texts(self, index):
        """Historical per-candle descriptions and colors; no future look-ahead."""
        indicator = self.model.long_indicators
        chop = indicator.chop[index]
        period = int(self.lsi_period.get())
        lsi = (indicator.lsi60 if period == 60 else indicator.lsi)[index]
        state = (indicator.lsi60_states if period == 60 else indicator.lsi_states)[index]
        chop_text = ("CHOP(20) 尚未满20口" if not math.isfinite(chop)
                     else f"CHOP(20) {int(chop + .5)} · {chop_label(chop)}")
        lsi_state = "庄偏强" if state == 1 else "闲偏强" if state == -1 else "中性"
        lsi_text = (f"LSI({period}) 尚未满{period}口" if not math.isfinite(lsi)
                    else f"LSI({period}) {lsi:+.1f} · {lsi_state}")
        lsi_col = lsi_color(state) if math.isfinite(lsi) else WHITE
        return (chop_text, chop_color(chop), lsi_text, lsi_col)

    def _show_selected_detail(self, index):
        op, high, low, close = self.model.candle(index)
        chop_text, chop_col, lsi_text, lsi_col = self._indicator_texts(index)
        pb = self.model.boll_percent_b[index]
        prior_pb = self.model.boll_percent_b[index-1] if index else float("nan")
        pb_detail = (f"｜%B={pb:.3f}｜{position_hint(pb, prior_pb)}"
                     if math.isfinite(pb) else "")
        self.detail.set(
            f"第{index+1}口｜{'庄' if close > op else '闲'}｜"
            f"开{op} 高{high} 低{low} 收{close}｜{chop_text}｜{lsi_text}{pb_detail}"
        )
        # Update both chart titles immediately even on fast cursor-only drags.
        canvas = self.canvas
        chop_items = canvas.find_withtag("selected_chop_title")
        if chop_items:
            canvas.itemconfigure(chop_items[0], text=chop_text, fill=chop_col)
        lsi_items = canvas.find_withtag("selected_lsi_title")
        if lsi_items:
            canvas.itemconfigure(lsi_items[0], text=lsi_text, fill=lsi_col)

    def _select_hand(self, index):
        """Select a global hand and auto-scroll when crossing either view edge."""
        if not self.model.count:
            return
        index = max(0, min(self.model.count-1, int(index)))
        first, last = self.visible()
        span = max(1, last-first)
        # Keep at least two candles of visual margin, but permit true ends.
        pad = min(3, max(0, (span-1)//4))
        if index < first:
            self.start = max(0, index-pad)
            self.selected = index
            self.draw()
        elif index >= last:
            self.start = min(max(0, self.model.count-span), index-span+1+pad)
            self.selected = index
            self.draw()
        elif index != self.selected:
            self.selected = index
        self._draw_crosshair_only()
        self._show_selected_detail(index)
        # The optional wave explanation follows the selected historical hand.
        # Past-only ZigZag segment_at(index) prevents future pivots leaking in.
        self._update_wave_explanation(index)
        # Re-evaluate the manually selected historical wave, without a costly
        # full redraw of the hundreds of main-chart K-line candles.
        self._refresh_fib_levels()

    def _draw_crosshair_only(self):
        """Fast pointer movement: do not repaint the main chart on each hand."""
        if not self.cursor_visible:
            self.canvas.delete("kline_crosshair", "kline_crosshair_level")
            return
        if self.selected is None:
            return
        first, last = self.visible()
        if not first <= self.selected < last:
            return
        left, right = 64, self.canvas.winfo_width() - 72
        px = left + (self.selected-first+.5) * (right-left)/max(1, last-first)
        if self._cursor_drag and self._cursor_pixel is not None:
            px = max(left, min(right, self._cursor_pixel))
        line = self.canvas.find_withtag("kline_crosshair")
        if line:
            self.canvas.coords(line[0], px, 24, px, self.canvas.winfo_height()-25)
        else:
            self.canvas.create_line(px, 24, px, self.canvas.winfo_height()-25,
                                    fill="#ffffff", dash=(2,4), width=1.5,
                                    tags=("kline_crosshair",))
        self._draw_cursor_level()
        self.canvas.tag_raise("kline_crosshair")
        self.canvas.tag_raise("kline_crosshair_level")

    def _set_cursor_level(self, y):
        axis = self.axis
        self._cursor_level = None
        if axis and y is not None and axis["top"] <= y <= axis["bottom"]:
            fraction = (axis["bottom"] - y) / (axis["bottom"] - axis["top"])
            self._cursor_level = axis["low"] + fraction * (axis["high"] - axis["low"])

    def _draw_cursor_level(self):
        axis = self.axis
        if not axis:
            self.canvas.delete("kline_crosshair_level")
            return
        level = self._cursor_level
        if level is None:
            level = self.model.closes[self.selected]
        if not axis["low"] <= level <= axis["high"]:
            self.canvas.delete("kline_crosshair_level")
            return
        x_right, y = axis["right"], self._y(level)
        canvas = self.canvas
        items = canvas.find_withtag("kline_crosshair_level")
        if items:
            line, box, label = items
            canvas.coords(line, axis["left"], y, x_right, y)
            canvas.coords(box, x_right + 1, y - 9, x_right + 65, y + 9)
            canvas.coords(label, x_right + 33, y)
            canvas.itemconfigure(label, text=f"{level:.1f}")
        else:
            tags = ("kline_crosshair_level",)
            canvas.create_line(axis["left"], y, x_right, y, fill="#ffffff",
                               dash=(2, 4), tags=tags)
            canvas.create_rectangle(x_right + 1, y - 9, x_right + 65, y + 9,
                                    fill="#edf3fa", outline="", tags=tags)
            canvas.create_text(x_right + 33, y, text=f"{level:.1f}", fill="#142739",
                               font=("Microsoft YaHei", 9, "bold"), tags=tags)

    def _move_crosshair(self, x, y=None):
        """Mouse drag across all three pane regions, including outside edges."""
        if not self.model.count:
            return
        if y is not None:
            self._set_cursor_level(y)
        first, last = self.visible()
        left, right = 64, self.canvas.winfo_width()-72
        if last <= first:
            return
        if x < left:
            self._cursor_pixel = float(left)
            self._edge_direction = -1
            self._select_hand((self.selected if self.selected is not None else first)-1)
            self._start_edge_timer()
        elif x >= right:
            self._cursor_pixel = float(right)
            self._edge_direction = 1
            self._select_hand((self.selected if self.selected is not None else last-1)+1)
            self._start_edge_timer()
        else:
            self._stop_edge_timer()
            self._cursor_pixel = float(x)
            self._select_hand(first + int((x-left)*(last-first)/max(1,right-left)))
        if self._cursor_drag:
            # Move the white line with every pixel of mouse movement. The
            # historical CHOP and LSI values remain tied to a real hand.
            self._draw_crosshair_only()

    def _start_edge_timer(self):
        if self._edge_timer is None and self._cursor_drag:
            self._edge_timer = self.window.after(70, self._edge_tick)

    def _edge_tick(self):
        self._edge_timer = None
        if not self._cursor_drag or not self._edge_direction or not self.alive():
            return
        previous = self.selected
        self._select_hand((previous if previous is not None else 0)+self._edge_direction)
        if self.selected != previous:
            self._start_edge_timer()

    def _stop_edge_timer(self):
        self._edge_direction = 0
        if self._edge_timer is not None:
            try:
                self.window.after_cancel(self._edge_timer)
            except tk.TclError:
                pass
            self._edge_timer = None

    def nearest(self, event):
        best, distance = None, 22.0
        if not self.axis or not self.show_drawings.get():
            return None
        for i, annotation in enumerate(self.annotations):
            for p in annotation["points"]:
                dx = self._x(p[0]) - event.x
                dy = self._y(p[1]) - event.y
                d = math.hypot(dx, dy)
                if d < distance:
                    best, distance = i, d
        return best

    def drag_selected(self, event):
        if self._drag_divider is not None:
            self.drag_pane_divider(event)
            return
        if self._cursor_drag:
            if (self._cursor_grabbed and self._cursor_grab_x is not None
                    and (abs(float(event.x) - self._cursor_grab_x) >= 4
                         or abs(float(event.y) - self._cursor_grab_y) >= 4)):
                self._cursor_moved = True
            self._move_crosshair(event.x, event.y)
            return
        if self._fib_anchor_drag is not None and self.axis:
            point = self._point(event)
            if point is not None:
                i, endpoint = self._fib_anchor_drag
                self.annotations[i]["points"][endpoint] = point
                self.draw()
            return
        if self.mode.get() != "查看/移动" or self.moving is None or not self.axis:
            return
        nxt = self._point(event)
        dx = nxt[0] - self.drag_origin[0]
        dy = nxt[1] - self.drag_origin[1]
        for point in self.annotations[self.moving]["points"]:
            point[0] = max(0, point[0] + dx)
            point[1] = round(point[1] + dy, 2)
        self.drag_origin = nxt
        self.draw()

    def end_drag(self, event):
        cursor_was_dragged = self._cursor_drag
        was_cursor_click = (cursor_was_dragged and self._cursor_grabbed
                            and not self._cursor_moved)
        self._cursor_drag = False
        self._cursor_grabbed = False
        self._cursor_grab_x = None
        self._cursor_moved = False
        self._cursor_pixel = None
        self._stop_edge_timer()
        if was_cursor_click:
            self.toggle_cursor_visibility(False)
            return
        if cursor_was_dragged:
            self._draw_crosshair_only()  # snap to the completed candle at rest
            self._refresh_fib_levels()
        if self._fib_anchor_drag is not None:
            self._fib_anchor_drag = None
            self._save_drawings()
            self.moving = None
            return
        if self._drag_divider is not None:
            self._drag_divider = None
            self._save_pane_prefs()
            self.canvas.configure(cursor="")
            self.draw()
            return
        if self.moving is not None:
            self._save_drawings()
        self.moving = None

    def undo(self):
        self.moving = None
        if self.pending:
            self.pending.pop()
            self.drawing_status.set("已撤销本次画线的最后一个选点。")
        elif self.annotations:
            previous = self.annotations.pop()
            if self._save_drawings():
                self.drawing_status.set("已撤销上一条手动画线。")
            else:
                self.annotations.append(previous)
        else:
            self.drawing_status.set("没有可撤销的手动画线。均线和布林线在「指标」里关闭。")
        self.draw()

    def clear_drawings(self):
        if not self.annotations:
            if self.pending:
                self.cancel_pending()
            else:
                self.drawing_status.set("没有手动画线可清除。均线和布林线在「指标」里关闭。")
            return
        if not messagebox.askyesno("清除全部画线",
                                   "确定清除全部手动画线？技术指标和庄闲账本将保留。",
                                   parent=self.window):
            return
        previous = self.annotations
        self.annotations = []
        if self._save_drawings():
            self.pending.clear()
            self.moving = None
            self.drawing_status.set("已清除全部手动画线。")
        else:
            self.annotations = previous
        self.draw()

    def _plot_series(self, series, first, last, color, line_width=1):
        points = []
        for i in range(first, last):
            val = series[i]
            if math.isfinite(val):
                points.extend((self._x(i), self._y(val)))
            else:
                if len(points) >= 4:
                    self.canvas.create_line(*points, fill=color, width=line_width, smooth=False)
                points = []
        if len(points) >= 4:
            self.canvas.create_line(*points, fill=color, width=line_width, smooth=False)

    def _subchart(self, name, top, bottom, first, last, traces, limits=None, histogram=None):
        width = self.canvas.winfo_width()
        left, right = 64, width - 72
        valid = [v for values, _ in traces for v in values[first:last] if math.isfinite(v)]
        if histogram is not None:
            valid += [v for v in histogram[first:last] if math.isfinite(v)]
        if limits:
            valid += list(limits)
        low, high = min(valid, default=0), max(valid, default=1)
        span = max(1e-5, high - low)
        low -= span * .08
        high += span * .12
        def y(v):
            return bottom - (v - low) / (high - low) * (bottom - top)
        self.canvas.create_rectangle(left, top, right, bottom, outline=GRID)
        self.canvas.create_text(left + 7, top + 12, text=name, anchor="w", fill=WHITE,
                                font=("Microsoft YaHei", 9, "bold"))
        if low <= 0 <= high:
            self.canvas.create_line(left, y(0), right, y(0), fill=GRID, dash=(3, 3))
        for level in limits or ():
            if low <= level <= high:
                self.canvas.create_line(left, y(level), right, y(level), fill=GRID, dash=(3, 5))
                self.canvas.create_text(right + 5, y(level), text=str(level), anchor="w", fill="#9ca3af")
        step = (right-left)/max(1, last-first)
        if histogram is not None:
            for i in range(first, last):
                v = histogram[i]
                if not math.isfinite(v):
                    continue
                x = left + (i-first+.5)*step
                self.canvas.create_line(x, y(0), x, y(v), fill=RED if v>=0 else BLUE,
                                        width=max(1, min(5, step*.5)))
        for values, color in traces:
            coords = []
            for i in range(first, last):
                v = values[i]
                if math.isfinite(v):
                    coords.extend((left+(i-first+.5)*step, y(v)))
                else:
                    if len(coords)>=4:
                        self.canvas.create_line(*coords, fill=color, width=1.2)
                    coords = []
            if len(coords)>=4:
                self.canvas.create_line(*coords, fill=color, width=1.2)


    def _auto_wave_segment(self, last):
        """Only show pivots that were confirmed before the displayed last hand."""
        if not self.show_auto_wave.get():
            return None
        tracker = getattr(self.model, "major_wave", None)
        return tracker.segment_at(last - 1) if tracker is not None and last else None

    def _auto_wave_levels(self, segment, last):
        if segment is None or last <= 0:
            return []
        return rolling_three_levels(segment, self.model.closes[last - 1])

    def _draw_wave_pivot_label(self, pivot, x, y, color, wave):
        name = "高点" if pivot.kind == "high" else "低点"
        hand = f"第{pivot.index + 1}口" if pivot.index >= 0 else "起始点"
        self.canvas.create_text(
            x, y + (-8 if pivot.kind == "high" else 8),
            text=f"{wave}{name} {pivot.price:g}点 · {hand}",
            anchor="s" if pivot.kind == "high" else "n",
            fill=color, font=("Microsoft YaHei", 9, "bold"))

    def _draw_wave_fibonacci(self, segment, levels, wave):
        right = self.axis["right"]
        left = max(self.axis["left"], min(right - 1, self._x(segment[1].index)))
        if wave == "小浪":
            level_tag, label_tag = "minor_fib_level_97", "minor_fib_label_97"
        else:
            level_tag, label_tag = "auto_fib_level_96", "auto_fib_label_96"
        styles = (("支撑", "#2dd4bf", (5, 4)), ("参考", "#ff9c62", (3, 5)),
                  ("压力", "#d6a2ff", (9, 4)))
        for (ratio, price), (name, color, dash) in zip(levels, styles):
            y = self._y(price)
            self.canvas.create_line(left, y, right, y, width=3, fill=color, dash=dash,
                                    tags=(level_tag,))
            self.canvas.create_text(
                right - 5, y - 4, text=f"{wave} {name} {price:.2f}（{ratio:g}）",
                anchor="se", fill=color, font=("Microsoft YaHei", 9, "bold"),
                tags=(label_tag,))

    def _draw_auto_wave(self, first, last, segment, levels):
        """One straight peak-to-trough line, ignoring all interim choppy bars."""
        if segment is None or self.axis is None:
            return
        c = self.canvas
        left, right = self.axis["left"], self.axis["right"]
        start, end = segment
        x1, x2 = self._x(start.index), self._x(end.index)
        if x1 < x2 and x2 >= left and x1 <= right:
            xa, xb = max(left, x1), min(right, x2)
            if xa < xb:
                # Clip the long wave to the visible chart, never draw tiny
                # horizontal zigzags for the interim B/P alternations.
                a, b = (xa - x1) / (x2 - x1), (xb - x1) / (x2 - x1)
                ya = self._y(start.price + (end.price - start.price) * a)
                yb = self._y(start.price + (end.price - start.price) * b)
                c.create_line(xa, ya, xb, yb, fill="#f0c66e", width=2.4,
                              dash=(8, 4), tags=("auto_wave_96",))
        for pivot in segment:
            if first <= pivot.index < last:
                x, y = self._x(pivot.index), self._y(pivot.price)
                c.create_oval(x-4, y-4, x+4, y+4, fill="#f0c66e",
                              outline="#111827", tags=("auto_wave_pivot_96",))
                self._draw_wave_pivot_label(pivot, x, y, "#f0c66e", "大浪")
        self._draw_wave_fibonacci(segment, levels, "大浪")

    def _fibonacci_values(self, entry):
        """Keep the stock Fibonacci math; filter only the displayed levels."""
        pts = entry["points"]
        if entry["tool"] == "波段对比":
            # An explicit third click C always wins over automatically inferred highs.
            if self.show_all_fib.get():
                # Explicit third anchor still determines the reference.
                complete = levels_for_wave(pts, show_all=True)
                span = pts[0][1] - pts[1][1]
                position = (pts[2][1] - pts[1][1]) / span if span else 0.0
                allowed = set(nearest_three(position))
                return [(r, value) for r, value in complete if r in allowed]
            return levels_for_wave(pts, show_all=False)
        current = visible_wave_reference(
            pts, self.model.highs, self.model.lows,
            self.visible(), selected=self.selected)
        span = pts[0][1] - pts[1][1]
        ratio = (current - pts[1][1]) / span if span else 0.0
        ratios = (nearest_three(ratio) if self.show_all_fib.get()
                  else nearest_fib_levels(pts[0][1], pts[1][1], current))
        return [(ratio, pts[1][1] + (pts[0][1] - pts[1][1]) * ratio)
                for ratio in ratios]

    def _draw_fibonacci_levels(self, entry):
        """102: display only two or three adjacent levels; calculations unchanged."""
        pts = entry["points"]
        if len(pts) < POINTS[entry["tool"]] or self.axis is None:
            return
        for ratio, value in self._fibonacci_values(entry):
            y = self._y(value)
            if not self.axis["top"] <= y <= self.axis["bottom"]:
                continue
            x_from = (max(self.axis["left"], self._x(pts[1][0]))
                      if entry["tool"] == "波段对比" else self.axis["left"])
            if x_from >= self.axis["right"]:
                continue
            self.canvas.create_line(
                x_from, y, self.axis["right"], y,
                fill="#c89b47", dash=(5, 3), width=2.0,
                tags=("fib90_level",))
            self.canvas.create_text(
                self.axis["right"] - 4, y - 4, anchor="se",
                text=f"{ratio:g}  {value:.1f}", fill="#f0cd79",
                font=("Microsoft YaHei", 9, "bold"), tags=("fib90_label",))

    def _refresh_fib_levels(self):
        """Refresh the two/three local lines while dragging the white cursor."""
        if self.axis is None or not self.show_drawings.get():
            return
        # A cursor moving across the next threshold can put the next line
        # outside the old plot scale. Expand only at that threshold, not at
        # every mouse pixel: the white crosshair otherwise stays smooth.
        first, last = self.visible()
        for entry in self.annotations:
            if (entry["tool"] in ("黄金分割", "波段对比")
                    and len(entry["points"]) >= POINTS[entry["tool"]]
                    and any(first <= p[0] < last for p in entry["points"])):
                if any(not self.axis["low"] <= value <= self.axis["high"]
                       for _, value in self._fibonacci_values(entry)):
                    self.draw()
                    return
        self.canvas.delete("fib90_level")
        self.canvas.delete("fib90_label")
        for entry in self.annotations:
            if entry["tool"] in ("黄金分割", "波段对比"):
                self._draw_fibonacci_levels(entry)
        self.canvas.tag_raise("kline_crosshair")

    def _draw_annotation(self, entry):
        pts = entry["points"]
        tool = entry["tool"]
        if not pts:
            return
        coords = [(self._x(p[0]), self._y(p[1])) for p in pts]
        c = self.canvas
        color = "#d6eaff"
        if tool == "水平支撑/压力":
            y = coords[0][1]
            c.create_line(self.axis["left"], y, self.axis["right"], y,
                          fill="#ffdb70", width=1.5, dash=(5, 3))
            c.create_text(self.axis["right"]-3, y-3, text=f"{pts[0][1]:g}",
                          anchor="se", fill="#ffdb70")
        elif tool == "垂直时间线":
            x = coords[0][0]
            c.create_line(x, self.axis["top"], x, self.axis["bottom"],
                          fill="#d6eaff", dash=(3, 3))
        elif tool in ("黄金分割", "波段对比") and len(pts) >= POINTS[tool]:
            self._draw_fibonacci_levels(entry)
        elif tool in ("箱体矩形", "水平通道") and len(coords)>=2:
            x1,y1 = coords[0]
            x2,y2 = coords[1]
            if tool == "水平通道":
                c.create_line(self.axis["left"], y1, self.axis["right"], y1, fill=color, dash=(4,3))
                c.create_line(self.axis["left"], y2, self.axis["right"], y2, fill=color, dash=(4,3))
            else:
                c.create_rectangle(x1,y1,x2,y2,outline="#e0bb72",width=1.4,dash=(5,3))
        elif tool == "平行通道" and len(coords)>=3:
            (x1,y1),(x2,y2),(x3,y3) = coords[:3]
            c.create_line(x1,y1,x2,y2,fill=color,width=1.5)
            shift = y3 - (y1+(y2-y1)*(x3-x1)/(x2-x1 if x2!=x1 else 1))
            c.create_line(x1,y1+shift,x2,y2+shift,fill=color,width=1.5)
        elif tool == "射线" and len(coords)>=2:
            (x1,y1),(x2,y2) = coords[:2]
            if x2 != x1:
                end = self.axis["right"] if x2>x1 else self.axis["left"]
                c.create_line(x1,y1,end,y1+(y2-y1)*(end-x1)/(x2-x1),fill=color,width=1.5)
        elif tool == "文字标注":
            c.create_text(*coords[0], text=entry.get("label","注释"), anchor="sw",
                          fill="#ffe3a2", font=("Microsoft YaHei", 10, "bold"))
        elif tool == "波浪1-5":
            if len(coords) >= 2:
                c.create_line(*[component for xy in coords for component in xy],
                              fill="#e7adff", width=2)
                for i, xy in enumerate(coords[1:],1):
                    c.create_text(xy[0]+8, xy[1]-9, text=str(i), fill="#e7adff")
        elif len(coords) >= 2:
            c.create_line(*[component for xy in coords for component in xy],
                          fill="#aaddff", width=1.6)
            if tool == "测距":
                delta = pts[-1][1]-pts[0][1]
                c.create_text(coords[-1][0]+3, coords[-1][1]-9,
                              text=f"{delta:+.1f}点 / {pts[-1][0]-pts[0][0]:+d}口",
                              fill="#ffe3a2", anchor="w")
        for x,y in coords:
            c.create_oval(x-3,y-3,x+3,y+3, fill="#e8efff", outline="")

    def draw_boll_mid_frame(self, first, last):
        """B137 dynamic %B 0.25/0.50/0.75 reference frame, chart-only.

        Every boundary follows the historical Bollinger band at that candle.
        Do not mistake 0.25/0.75 for the actual outer BOLL lines (0/1).
        """
        tracks = {key: [] for key in ("upper", "middle", "lower")}
        latest = {}
        for i in range(first, last):
            lower, middle, upper = frame_levels(
                self.model.bb_lower[i], self.model.bb_upper[i])
            vals = {"lower": lower, "middle": middle, "upper": upper}
            for key, val in vals.items():
                if math.isfinite(val):
                    tracks[key].extend((self._x(i), self._y(val)))
                    latest[key] = (i, val)
                else:
                    coords = tracks[key]
                    if len(coords) >= 4:
                        self._draw_mid_frame_segment(key, coords)
                    tracks[key] = []
        for key in ("upper", "middle", "lower"):
            coords = tracks[key]
            if len(coords) >= 4:
                self._draw_mid_frame_segment(key, coords)
        # Numeric limits on the latest visible candle; no future-data shift.
        legend = {"upper": "上限 .75", "middle": "中线 .50", "lower": "下限 .25"}
        for key in ("upper", "middle", "lower"):
            if key not in latest:
                continue
            _, val = latest[key]
            y = self._y(val)
            if self.axis["top"] + 7 <= y <= self.axis["bottom"] - 7:
                self.canvas.create_text(
                    self.axis["right"] - 6, y - 9, text=legend[key],
                    anchor="e", fill=MID_FRAME_MIDDLE_COLOR,
                    font=("Microsoft YaHei", 8, "bold"),
                    tags=("boll_mid_frame", "boll_mid_frame_label"))

    def _draw_mid_frame_segment(self, key, coords):
        attrs = dict(fill=(MID_FRAME_MIDDLE_COLOR if key == "middle"
                           else MID_FRAME_EDGE_COLOR),
                     width=(1.9 if key == "middle" else 2.6),
                     tags=("boll_mid_frame", "boll_mid_frame_line"))
        if key != "middle":
            attrs["dash"] = (5, 4)
        self.canvas.create_line(*coords, **attrs)

    def draw_boll_direction_starts(self, first, last):
        """B138 BOLL breakout: red/blue DIAMOND only; v90 arrows unchanged."""
        signs = self.model.boll_direction_signals[int(self.boll_sideways_hands.get())]
        for i in range(first, last):
            side = signs[i]
            if side == 0:
                continue
            x = self._x(i)
            if side == 1:
                # Red diamond above candle; original Banker arrow remains below.
                y = max(self.axis["top"] + 12, self._y(self.model.highs[i]) - 22)
                color = DIRECTION_UP_RED
            else:
                # Blue diamond below candle; original Player arrow remains above.
                y = min(self.axis["bottom"] - 12, self._y(self.model.lows[i]) + 22)
                color = DIRECTION_DOWN_BLUE
            size = 10
            self.canvas.create_polygon(
                x, y - size, x + size, y, x, y + size, x - size, y,
                fill=color, outline="#101827", width=1.5,
                tags=("boll_direction_start", "boll_direction_diamond"))

    def draw_confluence_arrows(self, first, last):
        """BOLL is ON: draw only fixed red↑ / blue↓ markers without text."""
        for i in range(first, last):
            side = self.model.confluence_markers[i]
            if not side:
                continue
            x = self._x(i)
            if side == 1:
                # A red upward arrow sits below the Banker signal candle.
                low = self._y(self.model.lows[i])
                end = min(self.axis["bottom"] - 5, low + 8)
                start = min(self.axis["bottom"] - 1, end + 13)
                color, tag = CONFLUENCE_PURPLE, "confluence_banker"
            else:
                # A blue downward arrow sits above the Player signal candle.
                high = self._y(self.model.highs[i])
                end = max(self.axis["top"] + 5, high - 8)
                start = max(self.axis["top"] + 1, end - 13)
                color, tag = CONFLUENCE_GREEN, "confluence_player"
            self.canvas.create_line(x, start, x, end, fill=color, width=3.0,
                                    arrow="last", arrowshape=(11, 13, 5),
                                    tags=("boll_confluence_arrow", tag))

    def draw_strength_markers(self, first, last):
        for index, marker in enumerate(self.model.strength.double_markers[first:last], first):
            if marker == 1:
                y = max(self.axis["top"] + 7, self._y(self.model.highs[index]) - 10)
                text, color = "庄强", INDICATOR_RED
            elif marker == -1:
                y = min(self.axis["bottom"] - 7, self._y(self.model.lows[index]) + 10)
                text, color = "闲强", INDICATOR_BLUE
            else:
                continue
            self.canvas.create_text(self._x(index), y, text=text, fill=color,
                                    font=("Microsoft YaHei", 9, "bold"), tags=("strength",))

    # v88 three-pane proportions and zoom state are UI-only preferences.
    def _read_pane_prefs(self):
        try:
            obj = json.loads(self._pane_file.read_text(encoding="utf-8"))
            r = [float(v) for v in obj["ratios"]]
            if (len(r) == 3 and all(math.isfinite(v) and v >= 0.08 for v in r)
                    and abs(sum(r) - 1) < 0.001):
                self.pane_ratios = r
        except (OSError, ValueError, TypeError, KeyError):
            pass

    def _save_pane_prefs(self):
        try:
            self._pane_file.parent.mkdir(parents=True, exist_ok=True)
            tmp = self._pane_file.with_suffix(".tmp")
            tmp.write_text(json.dumps({"ratios": self.pane_ratios}), encoding="utf-8")
            tmp.replace(self._pane_file)
        except OSError:
            self.drawing_status.set("副图比例保存失败；历史账本不受影响")

    def _layout_panes(self, height):
        top, bottom = 24, height - 25
        size = max(1, bottom - top)
        chop = getattr(self, "show_subpanes", None)
        lsi = getattr(self, "show_lsi", None)
        show_chop = chop is None or chop.get()
        show_lower = lsi is None or lsi.get() or self.show_macd.get() or self.show_kdj.get() or self.show_rsi.get()
        visible = [0] + ([1] if show_chop else []) + ([2] if show_lower else [])
        if self.maximized_pane not in visible:
            self.maximized_pane = None
        if self.maximized_pane is not None:
            self._pane_dividers = ()
            spans = [None, None, None]
            spans[self.maximized_pane] = (top, bottom)
            self._pane_spans = tuple(spans)
            return
        if len(visible) == 1:
            self._pane_dividers = ()
            self._pane_spans = ((top, bottom), None, None)
            return
        if len(visible) == 2:
            # Preserve the original visible subpane proportion and its controls.
            sub = visible[1]
            split = top + size * (1-self.pane_ratios[sub])
            spans = [(top, split-3), None, None]
            spans[sub] = (split+3, bottom)
            self._pane_dividers = (split,)
            self._pane_spans = tuple(spans)
            return
        top_end = top + size * self.pane_ratios[0]
        mid_end = top + size * (self.pane_ratios[0] + self.pane_ratios[1])
        self._pane_dividers = (top_end, mid_end)
        self._pane_spans = ((top, top_end - 3), (top_end + 3, mid_end - 3),
                            (mid_end + 3, bottom))

    def _divider_near(self, y):
        if self.maximized_pane is not None:
            return None
        for index, value in enumerate(self._pane_dividers):
            if abs(y - value) <= 7:
                return index
        return None

    def pane_cursor(self, event):
        if self._drag_divider is not None or self._divider_near(event.y) is not None:
            desired = "sb_v_double_arrow"
        elif self._on_selected_cursor(event):
            desired = "sb_h_double_arrow"
        else:
            desired = ""
        if self.canvas.cget("cursor") != desired:
            self.canvas.configure(cursor=desired)

    def drag_pane_divider(self, event):
        if self._drag_divider is None or self.maximized_pane is not None:
            return
        top, bottom = 24, self.canvas.winfo_height() - 25
        t = max(0, min(1, (event.y - top) / max(1, bottom - top)))
        one, two, three = self.pane_ratios
        if len(self._pane_dividers) == 1:
            sub = 1 if self._pane_spans[1] is not None else 2
            other = 2 if sub == 1 else 1
            ratio = max(.08, min(.75, 1-self.pane_ratios[other]-.12, 1-t))
            self.pane_ratios[sub] = ratio
            self.pane_ratios[0] = 1-ratio-self.pane_ratios[other]
            self.request_draw()
            return
        if self._drag_divider == 0:
            new_one = max(0.12, min(1 - three - 0.08, t))
            self.pane_ratios = [new_one, 1 - three - new_one, three]
        else:
            new_two = max(0.08, min(1 - one - 0.08, t - one))
            self.pane_ratios = [one, new_two, 1 - one - new_two]
        self.request_draw()

    def toggle_pane_maximize(self, event):
        """Double click restores a hidden cursor, otherwise maximizes panes."""
        self.pending.clear()  # A double-click must never place a drawing point.
        if not self.cursor_visible:
            self.toggle_cursor_visibility(True)
            return "break"
        self._cursor_drag = False
        self._stop_edge_timer()
        self.moving = None
        self._drag_divider = None
        if self.maximized_pane is not None:
            self.maximized_pane = None
        else:
            for index, span in enumerate(self._pane_spans):
                if span is not None and span[0] <= event.y <= span[1]:
                    self.maximized_pane = index
                    break
        self.draw()
        return "break"

    def _series_x(self, index, first, last, left, right):
        return left + (index - first + .5) * (right - left) / max(1, last - first)

    def _draw_chop_pane(self, first, last, top, bottom, left, right):
        c = self.canvas
        if bottom <= top:
            return
        y = lambda v: bottom - max(0, min(100, v)) * (bottom - top) / 100
        # Gentle two-half red/yellow shading within 30..45 is decorative.
        for lo, hi, fill in ((0, 30, "#381e2a"), (30, 37.5, "#38252b"),
                             (37.5, 45, "#383020"), (45, 100, "#192b49")):
            c.create_rectangle(left, y(hi), right, y(lo), fill=fill, outline="")
        c.create_rectangle(left, top, right, bottom, outline=GRID)
        for level, color in ((30, INDICATOR_RED), (45, INDICATOR_YELLOW)):
            c.create_line(left, y(level), right, y(level),
                          fill=color, width=1.5, dash=(5, 4))
            c.create_text(right + 6, y(level), text=str(level),
                          anchor="w", fill=color, font=("Microsoft YaHei", 9, "bold"))
        values = self.model.long_indicators.chop
        focus = self.selected if self.selected is not None and first <= self.selected < last else last-1
        label, color, _, _ = self._indicator_texts(focus)
        c.create_text(left + 7, top + 11, text=label, anchor="w",
                      fill=color, font=("Microsoft YaHei", 9, "bold"),
                      tags=("selected_chop_title",))
        prev = None
        for i in range(first, last):
            val = values[i]
            if not math.isfinite(val):
                prev = None
                continue
            point = (self._series_x(i, first, last, left, right), float(val))
            if prev is not None:
                x0, v0 = prev
                x1, v1 = point
                cuts = [0., 1.]
                if v1 != v0:
                    for threshold in (30., 45.):
                        t = (threshold - v0) / (v1 - v0)
                        if 0 < t < 1:
                            cuts.append(t)
                cuts.sort()
                for a, b in zip(cuts, cuts[1:]):
                    va, vb = v0 + (v1-v0)*a, v0 + (v1-v0)*b
                    xa, xb = x0 + (x1-x0)*a, x0 + (x1-x0)*b
                    color = chop_color((va + vb) / 2)
                    c.create_line(xa, y(va), xb, y(vb), fill=color, width=2)
            prev = point

    def _draw_lsi_pane(self, first, last, top, bottom, left, right):
        c = self.canvas
        if bottom <= top:
            return
        period = int(self.lsi_period.get())
        values = self.model.long_indicators.lsi60 if period == 60 else self.model.long_indicators.lsi
        states = self.model.long_indicators.lsi60_states if period == 60 else self.model.long_indicators.lsi_states
        valid = [v for v in values[first:last] if math.isfinite(v)]
        scale = max(8.0, max((abs(v) for v in valid), default=0.0) * 1.25)
        y = lambda v: (top + bottom) / 2 - v * (bottom-top) / (2*scale)
        c.create_rectangle(left, top, right, bottom, outline=GRID)
        c.create_line(left, y(0), right, y(0), fill="#a2aeb9", dash=(4, 4))
        c.create_text(right + 6, y(0), text="0", anchor="w", fill=WHITE)
        focus = self.selected if self.selected is not None and first <= self.selected < last else last-1
        _, _, title, color = self._indicator_texts(focus)
        c.create_text(left+7, top+11, text=title, anchor="w", fill=color,
                      font=("Microsoft YaHei", 9, "bold"),
                      tags=("selected_lsi_title",))
        prev = None
        for i in range(first, last):
            val = values[i]
            if not math.isfinite(val):
                prev = None
                continue
            p = (self._series_x(i, first, last, left, right), y(val))
            if prev is not None:
                side = states[i]
                col = lsi_color(side)
                c.create_line(prev[0], prev[1], p[0], p[1], fill=col, width=2)
            prev = p

    def _draw_legacy_panes(self, first, last, top, bottom, left, right):
        areas = []
        if self.show_macd.get():
            areas.append(("MACD 12/26/9", [(self.model.dif, "#ffc857"),
                                           (self.model.dea, "#65c3fc")], None,
                          self.model.hist))
        if self.show_kdj.get():
            areas.append(("KDJ 9/3/3", [(self.model.k, "#ffd166"),
                                        (self.model.d, "#4ecdc4"),
                                        (self.model.j, "#e7a0ff")], (20, 80), None))
        if self.show_rsi.get():
            areas.append(("RSI 14", [(self.model.rsi, "#ffcf67")], (30, 70), None))
        if not areas:
            if getattr(self, "show_lsi", None) is None or self.show_lsi.get():
                self._draw_lsi_pane(first, last, top, bottom, left, right)
            return
        # Preserve all older indicators. When enabled, legacy subcharts share
        # the third pane; the user can enlarge it by dragging its divider.
        section = (bottom - top) / len(areas)
        for j, (name, traces, limits, hist) in enumerate(areas):
            lo = top + j * section
            hi = top + (j + 1) * section - 2
            if hi - lo >= 15:
                self._subchart(name, lo, hi, first, last, traces, limits, hist)

    def draw_pat_priority(self, first, last):
        # The signal belongs to the just-settled candle; the hint is for the next hand.
        ui = getattr(self.app, 'six_model_ui', None)
        if ui is None or not getattr(ui, 'enabled', {}).get('拍拍连', True):
            return
        markers = getattr(self.model, 'pat_markers', ())
        for index in range(first, min(last, len(markers))):
            if not markers[index]:
                continue
            x = self._x(index)
            y = max(self.axis['top'] + 18, self._y(self.model.highs[index]) - 12)
            label = '拍拍连'
            if index == self.model.count - 1:
                selected = getattr(ui, 'selected_entry', None) or {}
                if selected.get('pat_priority'):
                    label += ' ' + selected['amount']
            self.canvas.create_oval(x-4, y-4, x+4, y+4, fill='white', outline='#fff', tags=('pat_priority_158',))
            self.canvas.create_text(x, y-6, text=label, anchor='s', fill='white', font=('Microsoft YaHei', 9, 'bold'), tags=('pat_priority_158',))

    def draw(self, event=None):
        if not self.alive():
            return
        # Keep quick-toggle captions synchronized with the checkboxes inside
        # the collapsible indicator panel, regardless of how states changed.
        self.minor_wave_button.configure(
            text=("隐藏" if self.show_minor_wave.get() else "显示") + "蓝色小浪（3格）")
        self.major_wave_button.configure(
            text=("隐藏" if self.show_auto_wave.get() else "显示") + "黄色大浪（5格）")
        # Toggle the direction readout together with its optional signal marks.
        if hasattr(self, "direction_start_label"):
            visible = self.show_trade_signals.get()
            if visible and not self.direction_start_label.winfo_manager():
                self.direction_start_label.pack(anchor="w", before=self.detail_label)
            elif not visible and self.direction_start_label.winfo_manager():
                self.direction_start_label.pack_forget()
        c = self.canvas
        width, height = c.winfo_width(), c.winfo_height()
        if width < 200 or height < 240:
            return
        c.delete("all")
        self._layout_panes(height)
        count = self.model.count
        # Count both sides from the final cumulative difference in O(1).
        banker = (count + (self.model.closes[-1] if count else 0)) // 2
        self.status.set(f"庄闲有效口 {count:,}｜庄 {banker:,} "
                        f"闲 {count-banker:,}｜庄减闲 "
                        f"{self.model.closes[-1] if count else 0:+d} 点｜110口/小时｜只读看盘")
        chosen = int(self.boll_sideways_hands.get())
        marker = self.model.boll_direction_signals[chosen][-1] if count else 0
        current_pb = self.model.boll_percent_b[-1] if count else float("nan")
        label = ("红◆向上启动" if marker == 1 else
                 "蓝◆向下启动" if marker == -1 else "无新方向启动信号")
        shown_pb = f"{current_pb:.3f}" if math.isfinite(current_pb) else "—"
        previous_pb = (self.model.boll_percent_b[-2] if count > 1 else float("nan"))
        frame_state = position_hint(current_pb, previous_pb)
        self.direction_start_status.set(
            f"BOLL方向启动（{chosen}口横盘）｜%B={shown_pb}｜{frame_state}｜{label}｜仅观察，不自动下注")
        if not count:
            c.create_text(width/2, height/2, text="暂无有效庄闲记录", fill=WHITE,
                          font=("Microsoft YaHei", 14))
            return
        first, last = self.visible()
        self._update_range_stats()  # re-evaluate if historical B/P was edited
        left, right = 64, width-72
        self.plot = (left, right, right-left, height-52)
        self._update_wave_explanation(last - 1)
        auto_segment = self._auto_wave_segment(last)
        auto_levels = self._auto_wave_levels(auto_segment, last)
        minor_segment = self._minor_wave_segment(last)
        minor_levels = self._auto_wave_levels(minor_segment, last) if not auto_levels else []
        rebound_levels = (self.model.rebound_channel.levels_at(last-1)
                          if self.show_rebound_channel.get() else None)
        main_span = self._pane_spans[0]
        if main_span is not None:
            top, bottom = main_span
            values = list(self.model.highs[first:last]) + list(self.model.lows[first:last])
            # Fib levels from a user-selected *middle* wave must be in the
            # current scale while either endpoint of that wave is visible.
            if self.show_drawings.get():
                for entry in self.annotations:
                    if (entry["tool"] in ("黄金分割", "波段对比") and len(entry["points"]) >= POINTS[entry["tool"]]
                            and any(first <= p[0] < last for p in entry["points"])):
                        values.extend(p[1] for p in entry["points"])
                        # Ensure next two ratio lines fit even when neither
                        # is yet reached by the current rebound candles.
                        values.extend(price for _, price in self._fibonacci_values(entry))
            if auto_segment is not None:
                values.extend((auto_segment[0].price, auto_segment[1].price))
                values.extend(price for _, price in auto_levels)
            if minor_segment is not None:
                values.extend((minor_segment[0].price, minor_segment[1].price))
                values.extend(price for _, price in minor_levels)
            if rebound_levels is not None:
                for kind in ("support", "resistance"):
                    values.extend(price for price, _ in rebound_levels[kind])
            if self.show_boll.get():
                for series in (self.model.bb_upper, self.model.bb_lower):
                    values.extend(v for v in series[first:last] if math.isfinite(v))
            min_val, max_val = min(values), max(values)
            padding = max(2, (max_val - min_val) * .1)
            self.axis = dict(first=first, last=last, left=left, right=right,
                             top=top, bottom=bottom, low=min_val-padding,
                             high=max_val+padding, width=right-left)
            for j in range(6):
                y = top + j * (bottom-top) / 5
                price = self.axis["high"] - j*(self.axis["high"]-self.axis["low"])/5
                c.create_line(left, y, right, y, fill=GRID)
                c.create_text(right+5, y, text=f"{price:.1f}", anchor="w", fill=WHITE)
            if self.axis["low"] <= 0 <= self.axis["high"]:
                c.create_line(left, self._y(0), right, self._y(0),
                              fill="#a2aeb9", dash=(4,4))
            step = (right-left) / max(1, last-first)
            body = max(1, min(9, step * .7))
            for i in range(first, last):
                op, high, low, close = self.model.candle(i)
                x = self._x(i)
                col = RED if close > op else BLUE
                c.create_line(x, self._y(high), x, self._y(low), fill=col, width=1)
                if step >= 1.5:
                    c.create_rectangle(x-body/2, self._y(max(op, close)),
                                       x+body/2, self._y(min(op, close)),
                                       fill=col, outline=col)
            if auto_segment is not None:
                self._draw_auto_wave(first, last, auto_segment, auto_levels)
            if minor_segment is not None:
                self._draw_minor_wave(first, last, minor_segment, minor_levels)
            if auto_segment is not None or minor_segment is not None:
                segment = auto_segment or minor_segment
                support, resistance = ranked_fibonacci_levels(segment, self.model.closes[last - 1])
                wave = "大浪（5格）" if auto_segment else "小浪（3格）"
                high = next(pivot for pivot in segment if pivot.kind == "high")
                low = next(pivot for pivot in segment if pivot.kind == "low")
                def endpoint(pivot):
                    hand = f"第{pivot.index + 1}口" if pivot.index >= 0 else "起始点"
                    return f"{pivot.price:g}点（{hand}）"
                rows = [wave, f"高点 {endpoint(high)}  低点 {endpoint(low)}"]
                for name, levels in (("支撑", support), ("压力", resistance)):
                    rows.append("  ".join(f"{name}{rank} {price:.2f}点"
                                         for rank, (price, _) in enumerate(levels, 1)))
                label = c.create_text(left + 10, top + 10, text="\n".join(rows),
                                      anchor="nw", fill="#f3f4f6",
                                      font=("Microsoft YaHei", 9, "bold"))
                x1, y1, x2, y2 = c.bbox(label)
                backdrop = c.create_rectangle(x1 - 4, y1 - 3, x2 + 4, y2 + 3,
                                              fill=BG, outline=GRID)
                c.tag_lower(backdrop, label)
            if rebound_levels is not None:
                self._draw_rebound_channel(first, last, rebound_levels)
            enabled_ma = [(hours, period, color) for hours, period, color
                          in zip(MA_HOURS, MA_PERIODS, COLORS)
                          if self.show_ma[period].get()]
            for _, period, color in enabled_ma:
                self._plot_series(self.model.ma[period], first, last, color, 1.25)
            if self.show_boll.get():
                for series, color, line_width in ((self.model.bb_upper, "#8ac9ff", BOLL_OUTER_WIDTH),
                                                  (self.model.bb_mid, "#c3b3ff", BOLL_MIDDLE_WIDTH),
                                                  (self.model.bb_lower, "#8ac9ff", BOLL_OUTER_WIDTH)):
                    self._plot_series(series, first, last, color, line_width)
                # Overlay the gray guide AFTER BOLL: gray middle line stays visible.
                if self.show_sideways_frame.get():
                    self.draw_boll_mid_frame(first, last)
                if getattr(self, 'show_trade_signals', None) is None or self.show_trade_signals.get():
                    self.draw_confluence_arrows(first, last)
                    self.draw_boll_direction_starts(first, last)
            if enabled_ma:
                c.create_text(left+5, top+10, anchor="w", fill="#f2ece1",
                              text="MA: " + "  ".join(f"{hours}h" for hours, _, _ in enabled_ma),
                              font=("Microsoft YaHei", 8))
            if self.show_drawings.get():
                for entry in self.annotations:
                    self._draw_annotation(entry)
                for px, py in self.pending:
                    x, y = self._x(px), self._y(py)
                    c.create_oval(x-3, y-3, x+3, y+3, fill="#ffffa8")
            if self.show_strength.get():
                self.draw_strength_markers(first, last)
            if getattr(self, "show_trade_signals", None) is None or self.show_trade_signals.get():
                self.draw_pat_priority(first, last)
        else:
            self.axis = None
        mid_span = self._pane_spans[1]
        if mid_span is not None:
            self._draw_chop_pane(first, last, *mid_span, left, right)
        lower_span = self._pane_spans[2]
        if lower_span is not None:
            self._draw_legacy_panes(first, last, *lower_span, left, right)
        for divider in self._pane_dividers:
            c.create_line(0, divider, width, divider, fill="#6e829b", width=3)
            c.create_text(width/2, divider, text="⋯", fill="#dbeafe",
                          font=("Microsoft YaHei", 8, "bold"))
        self._draw_range_overlay(first, last)
        self._draw_crosshair_only()
        c.create_text(left, height-5, anchor="sw",
                      text=f"第{first+1:,}口  /  第{last:,}口", fill="#becbd9")
        c.create_text(right, height-5, anchor="se",
                      text=f"约 {first/HANDS_PER_HOUR:.1f}–{last/HANDS_PER_HOUR:.1f} 小时",
                      fill="#becbd9")
        self.scrollbar.set(first/count, last/count)
