import json
import tempfile
import unittest
import sys
from pathlib import Path
from decimal import Decimal
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'core')]
from small_round_144 import summarize
from code_hole_169 import present, value, save, load

def project(rows):
    result=summarize([(json.dumps({'a':s,'b':b}),json.dumps({'D':p})) for s,b,p in rows],'1000')
    return dict(result,active=True)

class CodeHoleTests(unittest.TestCase):
    def test_confirmed_loss_and_offset(self):
        rows=[('P',50,-50)]*10
        self.assertEqual(present(project(rows),'100'),('-500','#1558bb'))
        rows.append(('B',120,114))
        self.assertEqual(present(project(rows),'100'),('-514','#1558bb'))
        self.assertEqual(present(project([('P',80,-80)]),'100'),('-20','#1558bb'))
    def test_profit_and_zero(self):
        self.assertEqual(present(project([('B',400,380),('P',180,-180)]),'100'),('200','#bd1935'))
        self.assertEqual(present(project([]),'100'),('0','#222222'))
        self.assertEqual(present(project([('B',0,0)]),'100'),('0','#222222'))
        self.assertEqual(value(project([]),''),Decimal(0))
        self.assertIsNone(value(dict(project([]),active=False),'100'))
    def test_change_base_replays_same_projection_and_preferences(self):
        v=project([('P',50,-50)])
        before=dict(v)
        self.assertEqual(value(v,'100'),Decimal('-50'))
        self.assertEqual(value(v,'80'),Decimal('-30'))
        self.assertEqual(v,before)
        with tempfile.TemporaryDirectory() as d:
            save(d,'100')
            self.assertEqual(load(d),'100')
            save(d,'')
            self.assertEqual(load(d),'')
    def test_settled_pnl_not_nominal_stake(self):
        v=summarize([(json.dumps({'a':'P'}),json.dumps({'D':-50}))],'1000')
        self.assertEqual(value(dict(v,active=True),'100'),Decimal('-50'))

    def test_user_exact_three_hands(self):
        rows=[('P',100,-100),('P',100,-100),('B',100,95)]
        for i,expected in enumerate(('-50','-100','-45'),1):
            self.assertEqual(present(project(rows[:i]),'150'),(expected,'#1558bb'))

    def test_overflow_boundary_and_automatic_recovery(self):
        rows=[('P',200,-200)]
        self.assertEqual(present(project(rows),'150'),('负溢出','#1558bb'))
        rows.append(('P',100,-100))
        self.assertEqual(present(project(rows),'150'),('0','#222222'))
        rows.append(('P',100,-100))
        self.assertEqual(present(project(rows),'150'),('-50','#1558bb'))
        self.assertEqual(present(project([('P',100,-100),('B',100,95)]),'150'),('负溢出','#1558bb'))
        self.assertEqual(present(project([('P',100,-100),('B',200,190),('P',100,-100)]),'150'),('-140','#1558bb'))
        self.assertEqual(present(project([('P',100,-100),('B',100,100)]),'150'),('0','#222222'))
        self.assertEqual(present(project([('P',100,-100),('P',100,-100),('B',500,475)]),'150'),('-425','#1558bb'))
        self.assertEqual(present(project([('B',100,95)]),''),('95','#bd1935'))
        self.assertIsNone(value(project([('P',100,-100)]),''))
        self.assertEqual(present(project([('P',100,-100),('B',0,0)]),'150'),('负溢出','#1558bb'))

    def test_b172_outcome_count_includes_zero_stakes_and_keeps_money_separate(self):
        from core.asset_stats_148 import display
        rows=[('P',100,-100),('P',100,-100),('B',100,95),('B',100,95),('B',0,0)]
        v=project(rows)
        before=dict(v)
        self.assertEqual(display(v,outcome_counts=True)['net_hands'],'1')
        self.assertEqual(display(v)['net_hands'],'0')
        self.assertEqual(display(v,outcome_counts=True)['net'],'-10')
        self.assertEqual(display(v,outcome_counts=True)['average'],'负溢出')
        self.assertEqual(present(v,'150'),('胜溢出','#bd1935'))
        self.assertEqual(v,before)
        v=project([('P',100,-100),('P',0,0),('B',0.1,0.095)])
        self.assertEqual(display(v,outcome_counts=True)['net_hands'],'-1')
        self.assertEqual(v['net'],'-99.905')
        self.assertEqual(present(v,'150'),('-50.095','#1558bb'))
        v=project([('P',100,-100),('P',0,0)])
        self.assertEqual(display(v,outcome_counts=True)['net_hands'],'-2')
        self.assertEqual(present(v,'150'),('-200','#1558bb'))
        v=project([('B',0,0),('P',0,0),('B',0,0)])
        self.assertEqual(display(v,outcome_counts=True)['net_hands'],'1')
        self.assertEqual(display(v,outcome_counts=True)['net'],'0')
        self.assertEqual(present(v,'150'),('0','#222222'))

    def test_b172_code_hole_signed_baseline(self):
        cases=[
            (0,2,100,'-400','#1558bb'),
            (0,2,0,'-300','#1558bb'),
            (0,2,-200,'-100','#1558bb'),
            (0,10,-1200,'-300','#1558bb'),
            (0,10,-1500,'0','#222222'),
            (0,10,-1800,'负溢出','#1558bb'),
            (2,0,-200,'胜溢出','#bd1935'),
            (1,0,180,'180','#bd1935'),
            (1,1,10,'10','#bd1935'),
            (1,1,-10,'负溢出','#1558bb'),
            (1,1,0,'0','#222222'),
            (2,0,0,'0','#222222'),
        ]
        for b,p,net,expected,fg in cases:
            v=dict(active=True,banker=b,player=p,net=net)
            before=dict(v)
            self.assertEqual(present(v,'150'),(expected,fg))
            self.assertEqual(v,before)
        self.assertEqual(present(project([('P',45,-45),('P',0,0),('P',0,0),('B',100,145)]),'150'),('-400','#1558bb'))

    def test_b172_average_signed_outcome_difference(self):
        from core.asset_stats_148 import display
        cases=[
            (1,2,-50,'-50'),
            (1,3,-100,'-50'),
            (2,1,50,'50'),
            (3,1,100,'50'),
            (1,2,50,'胜溢出'),
            (2,1,-50,'负溢出'),
            (2,2,0,'0'),
            (2,2,-10,'—'),
            (2,2,10,'—'),
            (2,1,0,'0'),
            (1,2,0,'0'),
            (1,4,-100,'-33.33'),
        ]
        for b,p,net,expected in cases:
            v=dict(banker=b,player=p,wins=0,losses=0,net=net)
            self.assertEqual(display(v,outcome_counts=True)['average'],expected)
            self.assertEqual(display(v,outcome_counts=True)['net_hands'],str(b-p))

    def test_collapsed_ui_keeps_live_amount_and_edit_isolation(self):
        import tkinter as tk
        from tkinter import ttk
        from types import SimpleNamespace
        from unittest.mock import Mock
        from small_round_ui_144 import SmallRoundUI
        try:
            root=tk.Tk()
        except tk.TclError as exc:
            self.skipTest(str(exc))
        try:
            parent=ttk.Frame(root)
            parent.pack()
            panel=ttk.Frame(root)
            panel.pack()
            app=SimpleNamespace(tk=tk,ttk=ttk,root=root,action_widgets=[],
                ui_fonts={'core_value':('Arial',10,'bold')},bet=tk.StringVar(value='15'), direction=tk.StringVar(value='庄'),
                controller=Mock(),submit=Mock())
            ui=SmallRoundUI(app,parent,root,panel)
            root.update_idletasks()
            self.assertFalse(ui.code_hole_expanded)
            self.assertEqual(ui.code_hole_detail.winfo_manager(),'')
            self.assertEqual(ui.code_hole_calculation.winfo_manager(),'')
            ui.code_hole_button.invoke()
            self.assertTrue(ui.code_hole_expanded)
            self.assertEqual(ui.code_hole_detail.winfo_manager(),'grid')
            root.update_idletasks()
            self.assertLess(ui.code_hole_entry.winfo_rooty(),ui.code_hole_label.winfo_rooty())
            self.assertGreater(ui.code_hole_calculation.winfo_rooty(),ui.code_hole_label.winfo_rooty())
            self.assertEqual(ui.code_hole_button.winfo_rootx(),ui.code_hole_base_label.winfo_rootx())
            self.assertEqual(ui.code_hole_button.winfo_rootx(),ui.stats.frame.winfo_rootx())
            self.assertEqual(ui.code_hole_label.winfo_rootx(),ui.code_hole_entry.winfo_rootx())
            self.assertEqual(ui.code_hole_label.winfo_width(),ui.code_hole_entry.winfo_width())
            self.assertEqual(ui.code_hole_label.winfo_height(),ui.code_hole_entry.winfo_height())
            self.assertEqual(ui.code_hole_label.cget('state'),'readonly')
            self.assertEqual(int(ui.code_hole_label.cget('width')),8)
            ui.code_hole_entry.insert(0,'100')
            ui.render(dict(project([('P',50,-50)]*10),status='统计中'))
            self.assertEqual(ui.code_hole_text.get(),'-500')
            self.assertEqual(ui.code_hole_label.cget('fg'),'#1558bb')
            ui.render(dict(project([('P',200,-200)]),status='统计中'))
            self.assertEqual(ui.code_hole_text.get(),'负溢出')
            self.assertEqual(ui.code_hole_label.cget('fg'),'#1558bb')
            self.assertIn('理论亏损：100',ui.code_hole_detail_text.get())
            ui.render(dict(project([('P',50,-50)]),status='统计中'))
            self.assertEqual(ui.code_hole_text.get(),'-50')
            ui.code_hole_button.invoke()
            self.assertEqual(ui.code_hole_detail.winfo_manager(),'')
            self.assertEqual(ui.code_hole_calculation.winfo_manager(),'')
            ui.render(dict(project([('B',400,380),('P',180,-180)]),status='统计中'))
            self.assertEqual(ui.code_hole_text.get(),'200')
            self.assertEqual(ui.code_hole_label.cget('fg'),'#bd1935')
            self.assertEqual(ui.code_hole_detail.winfo_manager(),'')
            self.assertEqual(ui.code_hole_calculation.winfo_manager(),'')
            ui.render(dict(project([('P',100,-100),('P',100,-100),('B',100,95),('B',100,95),('B',0,0)]),status='统计中'))
            self.assertEqual(ui.fields['net_hands'].get(),'1')
            self.assertEqual(ui.fields['net'].get(),'-10')
            self.assertEqual(ui.code_hole_text.get(),'胜溢出')
            self.assertEqual(ui.code_hole_label.cget('fg'),'#bd1935')
            self.assertEqual(ui.fields['average'].get(),'负溢出')
            self.assertEqual(str(ui.stats.labels['average'].cget('foreground')),'#1767aa')
            self.assertEqual(str(ui.stats.labels['net_hands'].cget('foreground')),'#b71932')
            ui.render(dict(project([('B',100,95),('B',0,0),('P',45,-45)]),status='统计中'))
            self.assertEqual(ui.fields['average'].get(),'50')
            self.assertEqual(str(ui.stats.labels['average'].cget('foreground')),'#b71932')
            ui.render(dict(project([('P',50,-50),('P',0,0),('B',0,0)]),status='统计中'))
            self.assertEqual(ui.fields['average'].get(),'-50')
            self.assertEqual(str(ui.stats.labels['average'].cget('foreground')),'#1767aa')
            ui.render(dict(project([('P',45,-45),('P',0,0),('B',100,95)]),status='统计中'))
            self.assertEqual(ui.fields['average'].get(),'胜溢出')
            self.assertEqual(str(ui.stats.labels['average'].cget('foreground')),'#b71932')
            self.assertEqual(app.bet.get(),'15')
            app.submit.assert_not_called()
            self.assertEqual(app.controller.mock_calls,[])
        finally:
            root.destroy()
