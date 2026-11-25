"""B162 native startup visibility and reversible independent controls."""
import tempfile
import tkinter as tk
import unittest
from types import SimpleNamespace
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
from stock_kline_ui import StockKLineWindow

class KlineDefaults162(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        try:
            self.root=tk.Tk()
        except tk.TclError:
            self.tmp.cleanup()
            import sys
            if sys.platform == 'win32':
                raise
            self.skipTest('native display unavailable')
        self.app=SimpleNamespace(root=self.root,busy=False,
            controller=SimpleNamespace(workspace=SimpleNamespace(root=self.tmp.name)),
            submit=lambda *a,**k:False)
        self.chart=StockKLineWindow(self.app)
        self.chart.model.extend('B'*80+'P'*80+'B'*10)
        self.root.update()
        self.chart.draw()

    def tearDown(self):
        self.root.destroy()
        self.tmp.cleanup()

    def test_startup_only_three_main_indicators(self):
        c=self.chart
        for name in ('show_boll','show_rebound_channel','show_minor_wave'):
            self.assertTrue(getattr(c,name).get(),name)
        for name in ('show_auto_wave','show_trade_signals','show_sideways_frame',
                     'show_macd','show_kdj','show_rsi','show_strength',
                     'show_subpanes','show_drawings'):
            self.assertFalse(getattr(c,name).get(),name)
        self.assertFalse(any(v.get() for v in c.show_ma.values()))
        self.assertTrue(c.show_lsi.get())
        self.assertEqual(c.lsi_period.get(),'120')
        self.assertTrue(c.canvas.find_withtag('selected_lsi_title'))
        self.assertFalse(c.canvas.find_withtag('selected_chop_title'))
        self.assertIsNone(c._pane_spans[1])
        self.assertIsNotNone(c._pane_spans[2])
        self.assertFalse(c.canvas.find_withtag('auto_wave_96'))
        self.assertFalse(c.canvas.find_withtag('boll_confluence_arrow'))
        self.assertFalse(c.canvas.find_withtag('boll_direction_diamond'))
        self.assertFalse(c.direction_start_label.winfo_manager())

    def test_optional_switches_can_restore_original_chart(self):
        c=self.chart
        c.show_auto_wave.set(True)
        c.show_trade_signals.set(True)
        c.show_sideways_frame.set(True)
        c.show_subpanes.set(True)
        c.draw()
        self.assertTrue(c.canvas.find_withtag('auto_wave_96'))
        self.assertTrue(c.canvas.find_withtag('boll_confluence_arrow'))
        self.assertEqual(sum(p is not None for p in c._pane_spans),3)
        self.assertTrue(c.direction_start_label.winfo_manager())
        c.show_trade_signals.set(False)
        c.show_subpanes.set(False)
        c.draw()
        self.assertFalse(c.canvas.find_withtag('boll_confluence_arrow'))
        self.assertIsNone(c._pane_spans[1])
        self.assertIsNotNone(c._pane_spans[2])
        self.assertTrue(c.show_boll.get())
        self.assertTrue(c.show_rebound_channel.get())
        self.assertTrue(c.show_minor_wave.get())

    def test_legacy_subchart_can_open_without_extra_toggle(self):
        c=self.chart
        c.show_macd.set(True)
        c.draw()
        self.assertEqual(sum(p is not None for p in c._pane_spans),2)
        c.show_macd.set(False)
        c.draw()
        self.assertIsNone(c._pane_spans[1])
        self.assertIsNotNone(c._pane_spans[2])
