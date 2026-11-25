"""Windows GUI checks for independent 3/5-unit waves and four rebound lines."""
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT/"core"))
import tkinter as tk
from stock_kline_ui import StockKLineWindow


class TestWaveChannel97(unittest.TestCase):
    def setUp(self):
        self.folder=tempfile.TemporaryDirectory(prefix="wave-97-")
        self.root=tk.Tk()
        self.root.geometry("1200x750")
        app=SimpleNamespace(root=self.root,busy=False,
            controller=SimpleNamespace(workspace=SimpleNamespace(root=self.folder.name)),
            submit=lambda *a, **k: False)
        self.chart=StockKLineWindow(app)
        self.chart.show_auto_wave.set(True)
        self.chart.show_boll.set(False)  # Isolate wave/channel overlays.
        self.chart.canvas.configure(width=950,height=620)
        self.chart.model.extend("B"*10+"P"*10+"B"*5)
        self.root.update()
        self.chart.window.update()
        self.chart.bars=100
        self.chart.start=0
        self.chart.draw()

    def tearDown(self):
        try:
            self.chart._stop_edge_timer()
            self.chart.window.destroy()
            self.root.destroy()
        finally:
            self.folder.cleanup()

    def tags(self, name):
        return self.chart.canvas.find_withtag(name)

    def test_minor_and_major_have_independent_switches(self):
        self.assertTrue(self.chart.show_minor_wave.get())
        self.assertTrue(self.chart.show_auto_wave.get())
        self.assertTrue(self.tags("minor_wave_97"))
        self.assertTrue(self.tags("auto_wave_96"))
        self.chart.show_auto_wave.set(False)
        self.chart.draw()
        self.assertFalse(self.tags("auto_wave_96"))
        self.assertTrue(self.tags("minor_wave_97"))
        self.chart.show_minor_wave.set(False)
        self.chart.draw()
        self.assertFalse(self.tags("minor_wave_97"))

    def test_rebound_four_lines_when_historic_levels_exist(self):
        ch=self.chart.model.rebound_channel
        ch._counts["support"].update({-10:2,-5:3})
        ch._counts["resistance"].update({10:3,15:2})
        self.chart.show_rebound_channel.set(True)
        self.chart.draw()
        self.assertEqual(len(self.tags("rebound_support_97")), 2)
        self.assertEqual(len(self.tags("rebound_resistance_97")), 2)
        self.assertFalse(self.tags("rebound_status_97"))
        from unittest.mock import patch
        with patch.object(self.chart, "_plot_series") as plot:
            self.chart.draw()
            plot.assert_not_called()
        self.chart.show_rebound_channel.set(False)
        self.chart.draw()
        self.assertFalse(self.tags("rebound_support_97"))
        self.assertFalse(self.tags("rebound_resistance_97"))

    def test_hide_all_switches_every_overlay_off(self):
        self.chart.show_rebound_channel.set(True)
        self.chart.hide_indicators()
        self.assertFalse(self.chart.show_minor_wave.get())
        self.assertFalse(self.chart.show_auto_wave.get())
        self.assertFalse(self.chart.show_rebound_channel.get())


if __name__=="__main__":
    unittest.main()
