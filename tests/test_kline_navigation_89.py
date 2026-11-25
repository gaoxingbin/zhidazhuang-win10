"""v89: crosshair, updated B138 Ctrl+arrow per-hand navigation and 6-cell dashboard."""
import math
import sys
import tempfile
import tkinter as tk
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "core"))
from stock_kline_ui import StockKLineWindow
from strength_panel import StrengthPanel
from region_stats_panel import RegionStatsPanel
from baccarat_long_indicators import chop_color


class KlineNavigation89Test(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="b89-")
        self.root = tk.Tk()
        self.root.geometry("1120x720")
        self.app = SimpleNamespace(
            root=self.root, busy=False,
            controller=SimpleNamespace(workspace=SimpleNamespace(root=self.tmp.name)),
            submit=lambda *a, **kw: False)
        self.chart = StockKLineWindow(self.app)
        self.chart.show_subpanes.set(True)
        self.chart.model.extend("B" * 180 + "BP" * 80 + "P" * 180)
        self.chart.canvas.configure(width=900, height=540)
        self.root.update()
        self.chart.window.update()
        self.chart.draw()

    def tearDown(self):
        try:
            self.chart._stop_edge_timer()
            self.chart.window.destroy()
            self.root.destroy()
        finally:
            self.tmp.cleanup()

    def test_crosshair_three_panels_and_mouse_follows_history(self):
        self.chart._select_hand(140)
        self.assertEqual(self.chart.selected, 140)
        lines = self.chart.canvas.find_withtag("kline_crosshair")
        self.assertEqual(len(lines), 1)
        xy = self.chart.canvas.coords(lines[0])
        self.assertAlmostEqual(xy[0], xy[2])
        self.assertLessEqual(xy[1], self.chart._pane_spans[0][0])
        self.assertGreaterEqual(xy[3], self.chart._pane_spans[2][1])
        chop_title = self.chart.canvas.find_withtag("selected_chop_title")[0]
        lsi_title = self.chart.canvas.find_withtag("selected_lsi_title")[0]
        expected = self.chart._indicator_texts(140)
        self.assertEqual(self.chart.canvas.itemcget(chop_title, "text"), expected[0])
        self.assertEqual(self.chart.canvas.itemcget(lsi_title, "text"), expected[2])
        self.assertEqual(self.chart.canvas.itemcget(chop_title, "fill"), expected[1])
        self.assertEqual(self.chart.canvas.itemcget(lsi_title, "fill"), expected[3])
        self.chart._select_hand(285)
        self.assertEqual(self.chart.selected, 285)
        expected = self.chart._indicator_texts(285)
        self.assertEqual(self.chart.canvas.itemcget(
            self.chart.canvas.find_withtag("selected_chop_title")[0], "text"), expected[0])
        self.assertEqual(self.chart.canvas.itemcget(
            self.chart.canvas.find_withtag("selected_lsi_title")[0], "text"), expected[2])
        self.assertEqual(expected[1], chop_color(self.chart.model.long_indicators.chop[285]))
        self.assertIn("第286口", self.chart.detail.get())

    def test_arrows_autoscroll_to_first_and_last_hand(self):
        self.chart._select_hand(310)
        for _ in range(75):
            self.chart.key_left(SimpleNamespace(widget=self.chart.canvas, state=4))
        self.assertEqual(self.chart.selected, 235)
        self.chart.key_home()
        self.assertEqual(self.chart.selected, 0)
        self.assertEqual(self.chart.visible()[0], 0)
        self.chart.key_end()
        self.assertEqual(self.chart.selected, self.chart.model.count-1)
        self.assertEqual(self.chart.visible()[1], self.chart.model.count)
        self.chart.key_left(SimpleNamespace(widget=self.chart.canvas, state=4))
        self.assertEqual(self.chart.selected, self.chart.model.count-2)
        self.chart.key_right(SimpleNamespace(widget=self.chart.canvas, state=4))
        self.assertEqual(self.chart.selected, self.chart.model.count-1)

    def test_mouse_edge_pan_and_zoom_preserves_selection(self):
        self.chart._select_hand(210)
        self.assertTrue(self.chart.visible()[0] <= 210 < self.chart.visible()[1])
        self.chart._cursor_drag = True
        self.chart._move_crosshair(-10)
        self.assertEqual(self.chart._edge_direction, -1)
        self.assertEqual(self.chart.selected, 209)
        self.chart._stop_edge_timer()
        self.chart._move_crosshair(self.chart.canvas.winfo_width()+5)
        self.assertEqual(self.chart._edge_direction, 1)
        self.chart._stop_edge_timer()
        self.chart._cursor_drag = False
        old_bars = self.chart.bars
        self.chart.zoom(.7)
        self.assertLess(self.chart.bars, old_bars)
        self.assertTrue(self.chart.visible()[0] <= self.chart.selected < self.chart.visible()[1])
        self.chart.zoom(1.4)
        self.assertTrue(self.chart.visible()[0] <= self.chart.selected < self.chart.visible()[1])
        old_first = self.chart.visible()[0]
        self.chart.right_click_or_cancel(SimpleNamespace(x=380, y=100))
        self.chart.right_drag_pan(SimpleNamespace(x=550, y=100))
        self.chart.right_pan_end(None)
        self.assertLess(self.chart.visible()[0], old_first)

    def test_dashboard_standalone_chop_cell_and_no_lead_button(self):
        shell = tk.Frame(self.root)
        shell.grid()
        first = tk.Frame(shell)
        middle = tk.Frame(shell)
        first.grid(row=0,column=0)
        middle.grid(row=0,column=1)
        panel = StrengthPanel(first, chop_parent=middle)
        panel.grid()
        self.assertIs(panel.chop_mark.master, middle)
        self.assertEqual(panel.chop_mark.grid_info()["row"], 0)
        region = RegionStatsPanel(shell, self.tmp.name)
        region.grid(row=1,column=2)
        self.assertEqual(len(region.winfo_children()), 1)
        self.assertEqual(region.region_button.cget("text"), "1-2庄区域统计")
        region.show_manual((7, 2))
        self.assertEqual(region.compact_manual_text.get(), "赢7 输2")
        self.assertEqual(region.manual_text.get(), "赢7口 输2口")


if __name__ == "__main__":
    unittest.main()
