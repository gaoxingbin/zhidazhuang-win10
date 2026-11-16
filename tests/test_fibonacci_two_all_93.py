"""v93: dynamically display two Fibonacci levels; click once to show all."""
import sys
import tempfile
import tkinter as tk
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))

from fibonacci_wave_92 import (STANDARD_LEVELS, levels_for_wave,
                               visible_wave_reference, neighboring_levels)
from boll_double60_90 import nearest_fib_levels
from stock_kline_ui import StockKLineWindow


class ObservedHistoricalWave93(unittest.TestCase):
    def test_downwave_measures_highest_rebound_wick_through_cursor(self):
        anchors = [[1, 100.], [3, 80.]]
        highs = [100, 100, 88, 80, 84, 88, 89, 90, 95, 96]
        lows = [99, 99, 86, 79, 80, 83, 88, 89, 92, 94]
        early = visible_wave_reference(anchors, highs, lows, (0, 10), selected=5)
        self.assertEqual(early, 88)
        self.assertEqual(nearest_fib_levels(100, 80, early), (.5, .618))
        reached_half = visible_wave_reference(
            anchors, highs, lows, (0, 10), selected=7)
        self.assertEqual(reached_half, 90)
        self.assertEqual(nearest_fib_levels(100, 80, reached_half), (.5, .618))
        later = visible_wave_reference(anchors, highs, lows, (0, 10))
        self.assertEqual(later, 96)
        self.assertEqual(nearest_fib_levels(100, 80, later), (.833, 1.))
        # A previous historical selection does not jump to the newest price.
        self.assertEqual(visible_wave_reference(
            anchors, highs + [1000], lows + [0], (0, 10)), 96)

    def test_upwave_uses_lowest_pullback_wick(self):
        anchors = [[1, 80.], [3, 100.]]
        highs = [80, 80, 95, 100, 99, 95, 94, 93]
        lows = [80, 80, 94, 100, 98, 92, 91, 88]
        current = visible_wave_reference(anchors, highs, lows, (0, 8))
        self.assertEqual(current, 88)
        self.assertEqual(nearest_fib_levels(80, 100, current), (.618, .786))
        self.assertEqual(visible_wave_reference(
            anchors, highs, lows, (0, 4)), 100)

    def test_standard_three_point_all_levels_still_unchanged(self):
        points = [[5, 100.], [10, 80.], [15, 88.]]
        self.assertEqual([r for r, _ in levels_for_wave(points)], [.5, .618])
        self.assertEqual([r for r, _ in levels_for_wave(points, show_all=True)],
                         list(STANDARD_LEVELS))
        self.assertEqual(neighboring_levels(.382), (.382, .5))
        self.assertEqual(neighboring_levels(.4), (.5, .618))


class FibonacciDisplayButton93(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="fib93-")
        self.root = tk.Tk()
        self.root.geometry("1200x750")
        app = SimpleNamespace(
            root=self.root, busy=False,
            controller=SimpleNamespace(
                workspace=SimpleNamespace(root=self.tmp.name)),
            submit=lambda *args, **kwargs: False)
        self.chart = StockKLineWindow(app)
        self.chart.model.extend("B"*60 + "P"*20 + "B"*10)
        self.chart.canvas.configure(width=950, height=620)
        self.root.update()
        self.chart.window.update()
        self.chart.bars = 110
        self.chart.start = 0
        self.chart.show_drawings.set(True)
        self.chart.annotations = [{"tool": "黄金分割",
                                   "points": [[59, 60.], [79, 40.]]}]
        self.chart.draw()

    def tearDown(self):
        try:
            self.chart._stop_edge_timer()
            self.chart.window.destroy()
            self.root.destroy()
        finally:
            self.tmp.cleanup()

    def labels(self):
        canvas = self.chart.canvas
        return [canvas.itemcget(item, "text").split()[0]
                for item in canvas.find_withtag("fib90_label")]

    def test_default_two_then_all_then_two(self):
        self.assertEqual(self.labels(), ["0.5", "0.618"])
        self.chart.toggle_fibonacci_levels()
        self.assertEqual(self.labels(), [f"{ratio:g}" for ratio in STANDARD_LEVELS])
        self.assertIn("隐藏多余", self.chart.fib_display_button.cget("text"))
        self.chart.toggle_fibonacci_levels()
        self.assertEqual(self.labels(), ["0.5", "0.618"])
        self.assertIn("显示全部", self.chart.fib_display_button.cget("text"))

    def test_following_wave_moves_to_next_two_not_previous_two(self):
        self.assertEqual(self.labels(), ["0.5", "0.618"])
        self.chart.model.extend("B"*4)
        self.chart.draw()
        self.assertEqual(self.labels(), ["0.786", "0.833"])
        self.chart._select_hand(82)
        # Observe only through earlier cursor: ratio .15 => .236/.382.
        self.assertEqual(self.labels(), ["0.236", "0.382"])


if __name__ == "__main__":
    unittest.main()
