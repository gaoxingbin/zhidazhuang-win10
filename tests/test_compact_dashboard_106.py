"""Display-only compact row tests for v106."""
import unittest
import tkinter as tk
from tkinter import ttk
from strength_panel import StrengthPanel
from six_model_ui_63 import SixModelUI
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
from strength_tracker import StrengthTracker
from baccarat_long_indicators import chop20_from_symbols, chop_color

class CompactDashboard106(unittest.TestCase):
    def test_chop_color_and_numeric_only(self):
        root=tk.Tk()
        try:
            chop_cell=ttk.Frame(root)
            panel=StrengthPanel(root,chop_parent=chop_cell)
            tracker=StrengthTracker()
            for c in "BPPBBPBPBPPBBPPBBPBP":tracker.consume(c)
            state=tracker.view()
            panel.render(state)
            val=chop20_from_symbols(state["results"][-20:])
            self.assertEqual(str(panel.chop_mark.cget("text")),str(int(val+0.5)))
            self.assertEqual(str(panel.chop_mark.cget("foreground")),chop_color(val))
        finally:root.destroy()
    def test_stake_display_and_blank_on_no_signal(self):
        root=tk.Tk()
        try:
            class A:pass
            app=A();app.tk=tk;app.ttk=ttk
            app.bet=tk.StringVar(root,"15");app.direction=tk.StringVar(root,"庄")
            ui=SixModelUI(app,root)
            ui.update(None)
            self.assertEqual(ui.compact_amount.get(),"")
            self.assertEqual(ui.compact_source.get(),"")
            state = dict(active=True, pattern='', stakes=('10','20','40'), stake='20',
                         shared_tier_stake='20', count=3, casino_rolling_tail='BPB',
                         models=(), graph_models=(), direction='庄', tier_index=1)
            ui.update(state)
            self.assertEqual(ui.compact_amount.get(), '20')
            self.assertEqual(ui.text.get(), '三珠路买庄 20')
            self.assertEqual(app.bet.get(), '20')
            ui.update(dict(state, models=('二加一',)))
            self.assertIn('三珠路买庄 20', ui.text.get())
            self.assertIn('二加一 20', ui.text.get())
            self.assertEqual(app.bet.get(), '')
            ui.update(dict(state, count=6, casino_rolling_tail='BPBPPP'))
            self.assertEqual(ui.compact_amount.get(), '')
            self.assertEqual(ui.compact_source.get(), '')
            self.assertEqual(ui.text.get(), '')
        finally:root.destroy()
if __name__=="__main__":unittest.main()
