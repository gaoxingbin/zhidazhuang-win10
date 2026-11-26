"""B96 UI integration: auto-wave overlays are independent from BOLL and manual fib."""
import re
import sys
import tempfile
import tkinter as tk
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))

from stock_kline_ui import StockKLineWindow


class AutoWaveUI96(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory(prefix="auto-wave-96-")
        self.root = tk.Tk()
        self.root.geometry("1200x750")
        app = SimpleNamespace(
            root=self.root, busy=False,
            controller=SimpleNamespace(workspace=SimpleNamespace(root=self.folder.name)),
            submit=lambda *args, **kwargs: False)
        self.chart = StockKLineWindow(app)
        self.chart.show_auto_wave.set(True)  # Explicitly enable the optional major wave.
        self.chart.canvas.configure(width=950, height=620)
        self.chart.model.extend("B"*10 + "P"*10 + "B"*5)
        self.root.update()
        self.chart.window.update()
        self.chart.bars = 100
        self.chart.start = 0
        self.chart.draw()

    def tearDown(self):
        try:
            self.chart._stop_edge_timer()
            self.chart.window.destroy()
            self.root.destroy()
        finally:
            self.folder.cleanup()

    def labels(self):
        canvas = self.chart.canvas
        return [re.search(r"（([^）]+)）", canvas.itemcget(item, "text"))[1]
                for item in canvas.find_withtag("auto_fib_label_96")]

    def test_one_straight_wave_and_three_nearby_fib_lines(self):
        self.assertEqual(len(self.chart.canvas.find_withtag("auto_wave_96")), 1)
        lines = self.chart.canvas.find_withtag("auto_fib_level_96")
        self.assertEqual(len(lines), 3)
        self.assertTrue(all(self.chart.canvas.itemcget(line, "dash") for line in lines))
        self.assertEqual(self.labels(), ["0.382", "0.5", "0.618"])
        self.chart.toggle_fibonacci_levels()
        self.assertEqual(self.labels(), ["0.382", "0.5", "0.618"])

    def test_independent_of_boll_and_legacy_arrows(self):
        self.chart.show_auto_wave.set(False)
        self.chart.show_minor_wave.set(False)
        self.chart.show_boll.set(True)
        self.chart.draw()
        self.assertEqual(self.chart.canvas.find_withtag("auto_wave_96"), ())
        self.assertEqual(self.chart.canvas.find_withtag("auto_fib_label_96"), ())
        self.chart.show_auto_wave.set(True)
        self.chart.draw()
        self.assertEqual(len(self.labels()), 3)

    def test_historical_view_never_sees_unconfirmed_future_pivot(self):
        earlier = self.chart._auto_wave_segment(20)
        latest = self.chart._auto_wave_segment(25)
        self.assertEqual(earlier[-1].kind, "high")
        self.assertEqual(latest[-1].kind, "low")
        self.assertGreater(latest[-1].confirmed_at, 19)

    def test_switches_levels_after_crossing_threshold(self):
        self.chart.model.extend("B"*2)
        self.chart.draw()
        self.assertEqual(self.labels(), ["0.5", "0.618", "0.786"])


if __name__ == "__main__":
    unittest.main()
