"""v93 regression for correct observed wave and Fibonacci display button."""
import sys
import tempfile
import tkinter as tk
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))

from fibonacci_reference_93 import observed_wave_reference
from stock_kline_ui import StockKLineWindow, FIBS


class Reference93(unittest.TestCase):
    def test_downwave_tracks_local_high_no_future_or_global_latest(self):
        highs = [80.0] * 100
        lows = [80.0] * 100
        highs[18], highs[26], highs[80] = 88.0, 92.0, 999.0
        pts = [[7, 100.0], [14, 80.0]]
        self.assertEqual(observed_wave_reference(
            pts, highs, lows, selected=18, visible=(0, 30)), 88)
        self.assertEqual(observed_wave_reference(
            pts, highs, lows, selected=26, visible=(0, 30)), 92)
        self.assertEqual(observed_wave_reference(
            pts, highs, lows, visible=(0, 25)), 88)
        self.assertEqual(observed_wave_reference(
            pts, highs, lows, visible=(0, 30)), 92)
        self.assertEqual(observed_wave_reference(
            pts, highs, lows, visible=(0, 13)), 80)

    def test_upwave_tracks_local_low(self):
        highs = [100.0] * 40
        lows = [100.0] * 40
        lows[19], lows[25], lows[39] = 92.0, 87.0, -900.0
        pts = [[8, 80.0], [15, 100.0]]
        self.assertEqual(observed_wave_reference(
            pts, highs, lows, selected=19, visible=(0, 30)), 92)
        self.assertEqual(observed_wave_reference(
            pts, highs, lows, visible=(0, 30)), 87)


class FibonacciDisplay93(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="fib93-")
        self.root = tk.Tk()
        self.root.geometry("1200x760")
        self.chart = StockKLineWindow(SimpleNamespace(
            root=self.root, busy=False,
            controller=SimpleNamespace(
                workspace=SimpleNamespace(root=self.tmp.name)),
            submit=lambda *a, **kw: False))
        self.chart.model.extend("B"*120 + "P"*40 + "B"*16 + "BP"*80)
        self.chart.canvas.configure(width=960, height=600)
        self.root.update()
        self.chart.window.update()
        self.chart.bars = 220
        self.chart.start = 95
        self.chart.annotations = [{"tool": "黄金分割",
                                   "points": [[119, 120.], [159, 80.]]}]
        self.chart.show_drawings.set(True)
        self.chart.draw()

    def tearDown(self):
        try:
            self.chart._stop_edge_timer()
            self.chart.window.destroy()
            self.root.destroy()
        finally:
            self.tmp.cleanup()

    def test_two_then_all_then_two(self):
        ch = self.chart
        def labels():
            return [ch.canvas.itemcget(i, "text")
                    for i in ch.canvas.find_withtag("fib90_label")]
        self.assertEqual(len(labels()), 2)
        self.assertEqual([text.split()[0] for text in labels()], ["0.5", "0.618"])
        self.assertTrue(ch.canvas.find_withtag("fib93_progress"))
        ch.toggle_fibonacci_display()
        self.assertEqual(len(labels()), len(FIBS))
        self.assertIn("只显示两根", ch.fib_display_button.cget("text"))
        ch.toggle_fibonacci_display()
        self.assertEqual([text.split()[0] for text in labels()], ["0.5", "0.618"])
        self.assertIn("显示全部", ch.fib_display_button.cget("text"))

    def test_cursor_changes_observed_target_and_all_does_not_change_formula(self):
        ch = self.chart
        ch._select_hand(165)  # rebound by 6+ points; below .236
        first = [ch.canvas.itemcget(i, "text").split()[0]
                 for i in ch.canvas.find_withtag("fib90_label")]
        self.assertEqual(first, ["0.236", "0.382"])
        ch._select_hand(175)  # rebound 16 points -> 0.4, next .5/.618
        second = [ch.canvas.itemcget(i, "text").split()[0]
                  for i in ch.canvas.find_withtag("fib90_label")]
        self.assertEqual(second, ["0.5", "0.618"])
        ch.toggle_fibonacci_display()
        self.assertEqual(len(ch.canvas.find_withtag("fib90_label")), len(FIBS))


if __name__ == "__main__":
    unittest.main()
