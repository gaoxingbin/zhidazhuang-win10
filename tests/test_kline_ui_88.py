"""Native Tk integration smoke test for v88 3-pane K-line (Windows runner)."""
import math
import tempfile
import sys
import tkinter as tk
import unittest
from pathlib import Path
from types import SimpleNamespace

# The v86 tracker keeps legacy imports from the repository's core directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))

from stock_kline_ui import StockKLineWindow
from strength_panel import StrengthPanel
from core.strength_tracker import StrengthTracker


class ThreePaneTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="b88panes-")
        self.root = tk.Tk()
        self.root.geometry("1100x700")
        self.app = SimpleNamespace(
            root=self.root,
            busy=False,
            controller=SimpleNamespace(workspace=SimpleNamespace(root=self.tmp.name)),
            submit=lambda *a, **kw: False)
        self.chart = StockKLineWindow(self.app)
        self.chart.show_subpanes.set(True)
        self.chart.model.extend(("BBPPBPBPPB" * 24))
        # A native Tk canvas reports 1x1 until its top-level is actually mapped.
        self.chart.canvas.configure(width=900, height=540)
        self.root.update()
        self.chart.window.update()
        self.chart.draw()

    def tearDown(self):
        try:
            self.chart.window.destroy()
            self.root.destroy()
        finally:
            self.tmp.cleanup()

    def test_default_panes_and_native_resize(self):
        self.assertEqual(self.chart.pane_ratios, [0.70, 0.15, 0.15])
        self.assertEqual(len(self.chart._pane_spans), 3)
        self.assertEqual(len(self.chart._pane_dividers), 2)
        self.assertTrue(all(span[1] > span[0] for span in self.chart._pane_spans))
        self.assertTrue(math.isfinite(self.chart.model.long_indicators.latest_chop))
        self.assertTrue(math.isfinite(self.chart.model.long_indicators.latest_lsi))
        original = self.chart.pane_ratios[:]
        divider = self.chart._pane_dividers[1]
        self.assertEqual(self.chart._divider_near(divider), 1)
        self.chart._drag_divider = 1
        self.chart.drag_pane_divider(SimpleNamespace(y=divider - 18))
        self.assertNotEqual(self.chart.pane_ratios, original)
        self.chart._drag_divider = None
        self.chart._save_pane_prefs()
        self.assertTrue((Path(self.tmp.name)/"stock_kline_panes_88.json").is_file())

    def test_three_individual_double_click_zooms(self):
        for pane in range(3):
            self.chart.maximized_pane = None
            self.chart.draw()
            span = self.chart._pane_spans[pane]
            event = SimpleNamespace(y=(span[0]+span[1])/2)
            self.chart.toggle_pane_maximize(event)
            self.assertEqual(self.chart.maximized_pane, pane)
            self.assertEqual(sum(s is not None for s in self.chart._pane_spans), 1)
            self.chart.toggle_pane_maximize(event)
            self.assertIsNone(self.chart.maximized_pane)
            self.assertEqual(sum(s is not None for s in self.chart._pane_spans), 3)

    def test_dashboard_switch_and_chop_color_match(self):
        panel = StrengthPanel(self.root)
        panel.grid()
        state = StrengthTracker()
        for symbol in "BBPPBPBPPB" * 24:
            state.consume(symbol)
        panel.render(state.view())
        self.assertTrue(panel.chop_mark.cget("text").startswith("CHOP(20)"))
        original = panel.chop_mark.cget("foreground")
        panel.mode.set("85版")
        panel.change_mode()
        self.assertEqual(panel.mode.get(), "85版")
        self.assertEqual(original, panel.chop_mark.cget("foreground"))
        panel.mode.set("86版")
        panel.change_mode()
        panel.destroy()


if __name__ == "__main__":
    unittest.main()
