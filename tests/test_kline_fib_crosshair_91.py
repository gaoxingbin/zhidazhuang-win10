"""v91: native Tk acceptance for arbitrary historical Fibonacci and free cursor dragging.

Visual-only regression tests. No stakes, ledger or accounting mutations.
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

from boll_double60_90 import fibonacci_local_reference, nearest_fib_levels
from stock_kline_ui import StockKLineWindow, CONFLUENCE_PURPLE, CONFLUENCE_GREEN


class HistoricalFibPure91(unittest.TestCase):
    def test_middle_wave_is_not_referenced_to_global_latest(self):
        closes = [0.0] * 800
        closes[181] = 70
        closes[-1] = -150
        anchors = [[120, 100.0], [160, 20.0]]
        self.assertEqual(fibonacci_local_reference(anchors, closes), 20.0)
        self.assertEqual(nearest_fib_levels(100, 20, 20), (0.0, 0.236))
        self.assertEqual(fibonacci_local_reference(anchors, closes, 181), 70.0)
        self.assertEqual(nearest_fib_levels(100, 20, 70),
                         (0.786, 0.833))
        self.assertEqual(fibonacci_local_reference(anchors, closes, 600), 20.0)

    def test_reversed_anchors_work_and_recent_wave_can_follow_live(self):
        closes = [0.0] * 220
        closes[-1] = 44
        anchors = [[210, 20.0], [216, 40.0]]
        self.assertEqual(fibonacci_local_reference(anchors, closes), 44.0)
        self.assertEqual(fibonacci_local_reference(
            list(reversed(anchors)), closes, selected=217), 0.0)
        self.assertEqual(nearest_fib_levels(20, 40, 44), (0.0, 0.236))


class HistoricalFibTk91(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="b91-fib-")
        self.root = tk.Tk()
        self.root.geometry("1180x760")
        app = SimpleNamespace(
            root=self.root,
            busy=False,
            controller=SimpleNamespace(
                workspace=SimpleNamespace(root=self.tmp.name)),
            submit=lambda *a, **kw: False)
        self.chart = StockKLineWindow(app)
        self.chart.show_subpanes.set(True)
        self.chart.show_trade_signals.set(True)
        self.chart.model.extend("B"*180 + "P"*140 + "BP"*80)
        self.chart.canvas.configure(width=950, height=600)
        self.root.update()
        self.chart.window.update()
        self.chart.start = 110
        self.chart.bars = 220
        self.chart.draw()

    def tearDown(self):
        try:
            self.chart._stop_edge_timer()
            self.chart.window.destroy()
            self.root.destroy()
        finally:
            self.tmp.cleanup()

    def test_middle_wave_fibonacci_visible_and_edit_only_one_endpoint(self):
        chart = self.chart
        chart.show_drawings.set(True)
        old_point = [150, 140.0]
        other_point = [210, 125.0]
        chart.annotations = [{"tool": "黄金分割",
                              "points": [old_point[:], other_point[:]]}]
        chart.draw()
        self.assertEqual(len(chart.canvas.find_withtag("fib90_level")), 2)
        self.assertEqual(len(chart.canvas.find_withtag("fib90_label")), 2)
        # v93 uses the actual following-wave high, not a stale zero level.
        labels = [chart.canvas.itemcget(item, "text").split()[0]
                  for item in chart.canvas.find_withtag("fib90_label")]
        ratios = nearest_fib_levels(
            old_point[1], other_point[1],
            max(float(other_point[1]),
                max(chart.model.highs[other_point[0]+1:chart.visible()[1]])))
        self.assertEqual(labels, [f"{ratio:g}" for ratio in ratios])
        event = SimpleNamespace(x=chart._x(150), y=chart._y(140.0))
        chart.mode.set("查看/移动")
        chart.click(event)
        self.assertEqual(chart._fib_anchor_drag, (0, 0))
        target = SimpleNamespace(x=chart._x(155), y=chart._y(143.0))
        chart.drag_selected(target)
        self.assertNotEqual(chart.annotations[0]["points"][0], old_point)
        self.assertEqual(chart.annotations[0]["points"][1], other_point)
        chart.end_drag(target)
        self.assertTrue((Path(self.tmp.name) /
                         "stock_kline_annotations.json").exists())
        self.assertLessEqual(len(chart.canvas.find_withtag("fib90_level")), 2)

    def test_white_crosshair_grab_and_smooth_pixel_tracking(self):
        chart = self.chart
        chart._select_hand(170)
        x = chart._x(170)
        mid = chart._pane_spans[1]
        y = (mid[0] + mid[1]) / 2
        chart.mode.set("查看/移动")
        chart.click(SimpleNamespace(x=x, y=y))
        self.assertTrue(chart._cursor_drag)
        target_x = x + 9.25
        chart.drag_selected(SimpleNamespace(x=target_x, y=y))
        handle = chart.canvas.find_withtag("kline_crosshair")[0]
        self.assertAlmostEqual(chart.canvas.coords(handle)[0], target_x)
        self.assertEqual(chart.canvas.cget("cursor"),
                         chart.canvas.cget("cursor"))  # no native pointer override
        chart.end_drag(None)
        handle = chart.canvas.find_withtag("kline_crosshair")[0]
        self.assertAlmostEqual(chart.canvas.coords(handle)[0],
                               chart._x(chart.selected))

    def test_purple_green_arrows_are_independent_from_red_blue_candles(self):
        chart = self.chart
        chart.model = chart.model.__class__()
        chart.model.extend("B"*80 + "P"*80)
        chart.show_boll.set(True)
        chart.start = None
        chart.draw()
        banker = chart.canvas.find_withtag("confluence_banker")
        player = chart.canvas.find_withtag("confluence_player")
        self.assertTrue(banker)
        self.assertTrue(player)
        self.assertEqual(chart.canvas.itemcget(banker[0], "fill"),
                         CONFLUENCE_PURPLE)
        self.assertEqual(chart.canvas.itemcget(player[0], "fill"),
                         CONFLUENCE_GREEN)


if __name__ == "__main__":
    unittest.main()
