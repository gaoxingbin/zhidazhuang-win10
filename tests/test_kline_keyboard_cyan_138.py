"""B138: arrow-key chart pan/zoom and visibly cyan dashed frame lines."""
import sys
import tempfile
import tkinter as tk
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))

from stock_kline_ui import (StockKLineWindow, MID_FRAME_EDGE_COLOR,
                            MID_FRAME_MIDDLE_COLOR)


class TestKeyboardCyan138(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="b138-key-")
        self.root = tk.Tk()
        self.root.geometry("1120x750")
        app = SimpleNamespace(
            root=self.root, busy=False,
            controller=SimpleNamespace(workspace=SimpleNamespace(root=self.temp.name)),
            submit=lambda *args, **kwargs: False)
        self.chart = StockKLineWindow(app)
        self.chart.model.extend("B" * 145 + "BP" * 160 + "P" * 145)
        self.chart.canvas.configure(width=900, height=500)
        self.root.update()
        self.chart.window.update()
        self.chart.bars = 140
        self.chart.start = 120
        self.chart.show_boll.set(True)
        self.chart.show_sideways_frame.set(True)
        self.chart.draw()

    def tearDown(self):
        self.chart._stop_edge_timer()
        self.chart.window.destroy()
        self.root.destroy()
        self.temp.cleanup()

    def test_four_arrows_pan_zoom_and_ctrl_crosshair(self):
        ch = self.chart
        start0 = ch.visible()[0]
        self.assertEqual(ch.key_left(), "break")
        self.assertLess(ch.visible()[0], start0)
        self.assertEqual(ch.key_right(), "break")
        self.assertEqual(ch.visible()[0], start0)
        bars0 = ch.bars
        self.assertEqual(ch.key_up(), "break")
        self.assertLess(ch.bars, bars0)
        self.assertEqual(ch.key_down(), "break")
        self.assertGreater(ch.bars, int(bars0 * .75))
        self.assertLessEqual(ch.bars, bars0+1)
        ch._select_hand(210)
        selected0 = ch.selected
        ch.key_right(SimpleNamespace(widget=ch.canvas, state=4))
        self.assertEqual(ch.selected, selected0 + 1)
        ch.key_left(SimpleNamespace(widget=ch.canvas, state=4))
        self.assertEqual(ch.selected, selected0)
        entry = tk.Entry(ch.window)
        ch.key_up(SimpleNamespace(widget=entry, state=0))
        self.assertEqual(ch.bars, bars0)
        entry.destroy()

    def test_cyan_dashed_edges_and_gray_middle(self):
        c = self.chart.canvas
        ids = c.find_withtag("boll_mid_frame_line")
        self.assertEqual(len(ids), 3)
        dash = [i for i in ids if str(c.itemcget(i, "dash")).strip()]
        solid = [i for i in ids if not str(c.itemcget(i, "dash")).strip()]
        self.assertEqual(len(dash), 2)
        self.assertEqual(len(solid), 1)
        self.assertTrue(all(c.itemcget(i, "fill") == MID_FRAME_EDGE_COLOR for i in dash))
        self.assertEqual(c.itemcget(solid[0], "fill"), MID_FRAME_MIDDLE_COLOR)


if __name__ == "__main__":
    unittest.main()
