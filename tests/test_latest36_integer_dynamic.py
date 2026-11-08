"""Display integration: integer suggestions never change financial inputs."""
import sys, unittest, copy
from pathlib import Path
from types import SimpleNamespace as NS
from decimal import Decimal
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from count_dynamic_ui import DynamicPanel, display_amount
from core.count_dynamic import RATES, selected_view

class Var:
    def __init__(self,value=None):self.value=value
    def get(self):return self.value
    def set(self,value):self.value=value

class DynamicDisplay(unittest.TestCase):
    def test_half_up(self):
        for value,wanted in [('91.28','91'),('91.50','92'),('91.58','92'),('0.49','0'),('0.50','1'),('15000.55','15001'),(None,'—')]:
            self.assertEqual(display_amount(value),wanted)
    def test_panel_modes_preserve_exact_capacity(self):
        p=DynamicPanel.__new__(DynamicPanel)
        p.mode=Var('count');p.rate=Var(80);p.amount=Var(0)
        p.values={r:Var() for r in RATES};p.amount_values=[Var() for _ in range(13)];p.note=Var()
        p.app=NS(dynamic_mode_label=Var(),sides={'current':{'interval':Var()}},reserve_text=Var())
        p.owner=NS(dynamic=Var())
        stakes=['91.28','91.58','120.50','150.25','200.49','220.50']
        amounts=[Decimal(v) for v in ['91.28','91.58','120.50']]+[Decimal('150.25')]*10
        current={'diff':-100,'count_dynamic':[{'rate':r,'stake':s,'boundary':10,'remaining':90,'status':'进行中'} for r,s in zip(RATES,stakes)],'dynamic':amounts,'reserve':{'remaining':'182.60'}}
        original=copy.deepcopy(current)
        for mode,label in [('count','注码动态：'),('amount','资金动态：')]:
            p.mode.set(mode);p.refresh(current)
            self.assertEqual(p.app.dynamic_mode_label.get(),label)
            self.assertEqual(p.app.sides['current']['interval'].get(),'91 / 92 / 121')
            self.assertEqual(p.owner.dynamic.get(),'91 / 92 / 121')
            exact=selected_view(current['count_dynamic'],amounts,mode+':80:0','182.60')
            self.assertEqual(p.selected,exact)
            self.assertEqual(p.app.reserve_text.get(),str(exact['capacity'])+'注')
        self.assertEqual(p.values[80].get(),'92')
        self.assertEqual(p.amount_values[0].get(),'×1.3：91')
        self.assertEqual(p.amount_values[12].get(),'×2.5：150')
        self.assertEqual(current,original)
if __name__=='__main__':unittest.main()
