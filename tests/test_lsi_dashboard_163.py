import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
import tkinter as tk
from tkinter import ttk
import unittest
from strength_panel import StrengthPanel
from baccarat_long_indicators import RollingLongIndicators
class LsiDashboard163(unittest.TestCase):
    def test_dashboard_exact_original_state_and_curve_after_history_edits(self):
        root=tk.Tk()
        try:
            cell=ttk.Frame(root)
            panel=StrengthPanel(root,chop_parent=cell)
            self.assertEqual(int(panel.lsi_mark.grid_info()['row']),1)
            self.assertEqual(int(panel.chop_mark.grid_info()['row']),0)
            self.assertEqual(panel.chop_mark.grid_info()['column'],panel.lsi_mark.grid_info()['column'])
            self.assertEqual(panel.chop_mark.cget('width'),panel.lsi_mark.cget('width'))
            self.assertEqual(panel.chop_graph.grid_info()['column'],panel.lsi_graph.grid_info()['column'])
            self.assertEqual(panel.chop_graph.cget('width'),panel.lsi_graph.cget('width'))
            for road in ('B'*59,'B'*34+'P'*26,'P'*33+'B'*27,'BP'*30,'B'*80+'P'*50,'B'*35+'P'*29):
                panel._render_lsi60(bytearray(road.encode('ascii')))
                self.assertTrue(panel.chop_graph.find_withtag('chop_curve'))
                model=RollingLongIndicators()
                for symbol in road:model.append(symbol)
                if len(road)<60:
                    self.assertEqual(panel.lsi_mark.cget('text'),'59/60')
                else:
                    self.assertEqual(panel.lsi_mark.cget('text'),f'{model.lsi60[-1]:+.1f}')
                    self.assertEqual(str(panel.lsi_mark.cget('foreground')),{1:'#b3233c',-1:'#1558bb',0:'#F5B800'}[model.lsi60_states[-1]])
                    self.assertTrue(panel.lsi_graph.find_withtag('lsi60_curve'))
        finally:
            root.destroy()
