"""B148 shared asset statistics and original ledger isolation regression."""
import sys, tempfile, unittest
from pathlib import Path
from decimal import Decimal as D
from types import SimpleNamespace
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'core')]
from asset_stats_148 import average,display,FIELDS
from app_controller import Controller

class UnifiedAssetStats148(unittest.TestCase):
    def test_formula_and_compact_fields(self):
        for count,net,expected in [(-10,-500,'-50'),(10,500,'50'),(-10,1,'胜溢出'),
            (10,-1,'负溢出'),(0,0,'0'),(0,100,'—'),(0,-100,'—'),
            (-3,-1,'-0.33'),(3,1,'0.33'),(-10,0,'0')]:
            self.assertEqual(average(count,net),expected)
        view=dict(initial='4000',account_assets='3500',hands=100,banker=37,player=63,wins=20,losses=30,net='-500')
        self.assertEqual(display(view),dict(initial='4000',account_assets='3500',hands='100',bp='37 / 63',rate='-37%',net_hands='-10',net='-500',average='-50'))
        self.assertEqual(len(FIELDS),8)
        self.assertEqual(display(dict(banker=63,player=37))['rate'],'63%')

    def test_current_history_small_round_same_formula_and_independent_reset(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            c=Controller(folder)
            try:
                c.set_initial('4000')
                # Keep this fixture in one funding cycle; the original engine
                # automatically closes a recovered loss when no goal remains.
                c.append_virtual('1000')
                c.restart_small_round()
                for result,stake in [('P',10),('P',10),('B',100),('B',0)]:
                    v=c.record(result,stake)
                for data in [v['asset_statistics']['current'],v['asset_statistics']['history'],v['small_round']]:
                    self.assertEqual(display(data)['net_hands'],'-1')
                    self.assertEqual(display(data)['net'],'75')
                    self.assertEqual(display(data)['average'],'胜溢出')
                    self.assertEqual(display(data)['hands'],'4')
                self.assertEqual(v['asset_statistics']['current']['staked_hands'],3)
                old=v['asset_statistics']['history']
                c.restart_small_round()
                v=c.snapshot()
                self.assertEqual(v['asset_statistics']['history'],old)
                self.assertEqual(v['small_round']['hands'],0)
                v=c.finish_money_round()
                self.assertEqual(v['asset_statistics']['current']['hands'],0)
                self.assertEqual(v['asset_statistics']['current']['staked_hands'],0)
                self.assertEqual(v['asset_statistics']['history'],old)
                c.restart_small_round()
                for result,stake in [('B',10),('B',10),('P',100)]:
                    v=c.record(result,stake)
                for data in [v['asset_statistics']['current'],v['small_round']]:
                    self.assertEqual(display(data)['net_hands'],'1')
                    self.assertEqual(display(data)['net'],'-81')
                    self.assertEqual(display(data)['average'],'负溢出')
                history=v['asset_statistics']['history']
                self.assertEqual(history['hands'],7)
                self.assertEqual(D(history['net']),D(v['state']['L']))
                self.assertEqual(D(v['asset_statistics']['current']['net']),D(v['modification']['current']['money_profit']))
                old=v['asset_statistics']
                c.close(False);c=Controller(folder)
                self.assertEqual(c.snapshot()['asset_statistics'],old)
            finally:
                c.close(False)

    def test_automatic_close_resets_current_but_not_other_scopes(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            c=Controller(folder)
            try:
                c.restart_small_round()
                c.record('P',10)
                v=c.record('B',100)
                self.assertEqual(v['modification']['current']['money_hands'],0)
                self.assertEqual(v['asset_statistics']['current']['hands'],0)
                self.assertEqual(v['asset_statistics']['history']['hands'],2)
                self.assertEqual(v['small_round']['hands'],2)
                self.assertEqual(D(v['asset_statistics']['history']['net']),D('85'))
                self.assertEqual(D(v['small_round']['net']),D('85'))
            finally:
                c.close(False)

    def test_ui_same_fields_and_colors(self):
        import tkinter as tk
        from tkinter import ttk
        from asset_stats_ui_148 import AssetStatsPanel
        root=tk.Tk()
        root.withdraw()
        try:
            app=SimpleNamespace(tk=tk,ttk=ttk,ui_fonts={'core_value':('Arial',10)})
            panels=[AssetStatsPanel(app,root) for _ in range(3)]
            for panel in panels:
                panel.render(dict(banker=20,player=30,wins=20,losses=30,net=1))
                self.assertEqual(panel.fields['average'].get(),'胜溢出')
                self.assertEqual(str(panel.labels['average'].cget('foreground')),'#b71932')
                panel.render(dict(banker=30,player=20,wins=30,losses=20,net=-1))
                self.assertEqual(panel.fields['average'].get(),'负溢出')
                self.assertEqual(str(panel.labels['average'].cget('foreground')),'#1767aa')
                self.assertEqual(set(panel.fields),{key for _,key in FIELDS})
        finally:
            root.destroy()
if __name__=='__main__':unittest.main()
