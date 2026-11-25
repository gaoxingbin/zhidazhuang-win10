"""v92: standard stock Fibonacci display, wave A/B/C, hideable cursor, 85/86 front boxes.

Tests do not affect baccarat wager, settlement or accounting records.
"""
import sys
import tempfile
import tkinter as tk
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))

from fibonacci_wave_92 import neighboring_levels, retracement_measure, levels_for_wave
from boll_double60_90 import nearest_fib_levels
from stock_kline_ui import StockKLineWindow, CONFLUENCE_PURPLE, CONFLUENCE_GREEN
from strength_panel import StrengthPanel
from core.strength_tracker import StrengthTracker


class StandardFibonacciPure92(unittest.TestCase):
    def test_two_level_display_forward(self):
        cases = [(0.1, (.236, .382)), (.382, (.382, .5)),
                 (.4, (.5, .618)), (.5, (.5, .618)),
                 (.51, (.618, .786)), (.618, (.618, .786)),
                 (.75, (.786, .833)), (1.9, (2.0, 2.236))]  # B98: no 1.618 ceiling
        for progress, expected in cases:
            self.assertEqual(neighboring_levels(progress), expected)
            self.assertEqual(nearest_fib_levels(100, 80, 80+20*progress), expected)
            self.assertEqual(nearest_fib_levels(80, 100, 100-20*progress), expected)
            self.assertEqual(len(expected), 2)

    def test_normal_downwave_rebound_and_upwave_pullback(self):
        down = [[10, 100], [20, 80], [30, 88]]
        measure = retracement_measure(down)
        self.assertEqual(measure["previous_points"], 20)
        self.assertEqual(measure["following_points"], 8)
        self.assertAlmostEqual(measure["ratio"], .4)
        self.assertEqual([r for r, _ in levels_for_wave(down)], [.5, .618])
        self.assertEqual([round(v, 2) for _, v in levels_for_wave(down)],
                         [90., 92.36])
        up = [[10, 80], [20, 100], [30, 92]]
        self.assertAlmostEqual(retracement_measure(up)["ratio"], .4)
        self.assertEqual([round(v, 2) for _, v in levels_for_wave(up)],
                         [90., 87.64])
        with self.assertRaises(ValueError):
            retracement_measure([[10, 100], [20, 100], [30, 80]])


class StockKlineUi92(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="v92-wave-")
        self.root = tk.Tk()
        self.root.geometry("1200x760")
        self.chart = StockKLineWindow(SimpleNamespace(
            root=self.root, busy=False,
            controller=SimpleNamespace(
                workspace=SimpleNamespace(root=self.tmp.name)),
            submit=lambda *a, **kw: False))
        self.chart.show_subpanes.set(True)
        self.chart.show_trade_signals.set(True)
        self.chart.model.extend("B"*120 + "P"*40 + "B"*16 + "BP"*100)
        self.chart.canvas.configure(width=960, height=600)
        self.root.update()
        self.chart.window.update()
        self.chart.bars = 220
        self.chart.start = 95
        self.chart.draw()

    def tearDown(self):
        try:
            self.chart._stop_edge_timer()
            self.chart.window.destroy()
            self.root.destroy()
        finally:
            self.tmp.cleanup()

    def test_previous_wave_and_later_wave_visible_without_latest(self):
        ch = self.chart
        ch.show_drawings.set(True)
        # 119:high120, 159:low80, 175:close96 => 40% retracement.
        ch.annotations = [{"tool": "波段对比",
                           "points": [[119, 120.], [159, 80.], [175, 96.]]}]
        ch.draw()
        titles = [ch.canvas.itemcget(item, "text")
                  for item in ch.canvas.find_withtag("fib90_label")]
        self.assertEqual(len(titles), 2)
        self.assertTrue(any(title.startswith("0.5 ") for title in titles))
        self.assertTrue(any(title.startswith("0.618 ") for title in titles))
        ch._select_hand(300)
        titles2 = [ch.canvas.itemcget(item, "text")
                   for item in ch.canvas.find_withtag("fib90_label")]
        self.assertEqual(titles2, titles)
        self.assertEqual(ch.annotations[0]["points"][-1], [175, 96.])

    def test_linked_horizontal_crosshair_tracks_y_and_hides(self):
        ch = self.chart
        ch.draw()
        first, last = ch.visible()
        ch._select_hand((first + last) // 2)
        x = ch.canvas.coords("kline_crosshair")[0]
        y = (ch.axis["top"] + ch.axis["bottom"]) / 2
        ch._move_crosshair(x, y)
        line, _, label = ch.canvas.find_withtag("kline_crosshair_level")
        self.assertAlmostEqual(ch.canvas.coords(line)[1], y)
        self.assertEqual(ch.canvas.itemcget(label, "text"), f"{ch._cursor_level:.1f}")
        ch.toggle_cursor_visibility(False)
        self.assertFalse(ch.canvas.find_withtag("kline_crosshair_level"))

    def test_click_white_cursor_hides_and_double_click_restores(self):
        ch = self.chart
        ch._select_hand(155)
        x = ch._x(155)
        span = ch._pane_spans[1]
        y = sum(span)/2
        self.assertEqual(len(ch.canvas.find_withtag("kline_crosshair")), 1)
        ch.mode.set("查看/移动")
        ch.click(SimpleNamespace(x=x, y=y))
        ch.end_drag(SimpleNamespace(x=x, y=y))
        self.assertFalse(ch.cursor_visible)
        self.assertEqual(ch.canvas.find_withtag("kline_crosshair"), ())
        ch.toggle_pane_maximize(SimpleNamespace(x=x, y=y))
        self.assertTrue(ch.cursor_visible)
        self.assertEqual(len(ch.canvas.find_withtag("kline_crosshair")), 1)
        ch.toggle_cursor_visibility(False)
        self.assertFalse(ch.cursor_visible)
        ch.toggle_cursor_visibility(True)
        self.assertTrue(ch.cursor_visible)

    def test_wave_anchor_c_independent_drag(self):
        ch = self.chart
        ch.show_drawings.set(True)
        ch.annotations = [{"tool": "波段对比",
                           "points": [[119, 120.], [159, 80.], [175, 96.]]}]
        ch.draw()
        ch.mode.set("查看/移动")
        ch.selected = None
        pt = ch.annotations[0]["points"][2]
        ch.click(SimpleNamespace(x=ch._x(pt[0]), y=ch._y(pt[1])))
        self.assertEqual(ch._fib_anchor_drag, (0, 2))
        ch.drag_selected(SimpleNamespace(x=ch._x(178), y=ch._y(99.)))
        ch.end_drag(None)
        self.assertEqual(ch.annotations[0]["points"][:2],
                         [[119, 120.], [159, 80.]])
        self.assertNotEqual(ch.annotations[0]["points"][2], [175, 96.])

    def test_deep_red_banker_and_green_player_arrows(self):
        ch = self.chart
        ch.model = ch.model.__class__()
        ch.model.extend("B"*80+"P"*80)
        ch.show_boll.set(True)
        ch.start = None
        ch.draw()
        r = ch.canvas.find_withtag("confluence_banker")
        g = ch.canvas.find_withtag("confluence_player")
        self.assertTrue(r)
        self.assertTrue(g)
        self.assertEqual(ch.canvas.itemcget(r[0], "fill"), "#b3233c")
        self.assertEqual(ch.canvas.itemcget(g[0], "fill"), "#16b96b")
        self.assertEqual(ch.canvas.itemcget(r[0], "fill"), CONFLUENCE_PURPLE)
        self.assertEqual(ch.canvas.itemcget(g[0], "fill"), CONFLUENCE_GREEN)


class StrengthPanel92(unittest.TestCase):
    def test_single_box_follows_selected_85_or_86(self):
        root = tk.Tk()
        try:
            panel = StrengthPanel(root)
            panel.grid()
            s = StrengthTracker()
            for result in "B"*40:
                s.consume(result)
            state = s.view()
            state["double_signal"] = 1
            state["fusion_signal"] = -1
            panel.mode.set("86版")
            panel.render(state)
            self.assertIs(panel.player_box, panel.banker_box)
            self.assertEqual(panel.signal_box.cget("text"), "庄强")
            self.assertEqual(str(panel.signal_box.cget("foreground")), "#b3233c")
            panel.mode.set("85版")
            panel.change_mode()
            self.assertEqual(panel.signal_box.cget("text"), "闲强")
            self.assertEqual(str(panel.signal_box.cget("foreground")), "#1558bb")
            state["fusion_signal"] = 0
            panel.render(state)
            self.assertEqual(panel.signal_box.cget("text"), "")
            panel.destroy()
        finally:
            root.destroy()


if __name__ == "__main__":
    unittest.main()
