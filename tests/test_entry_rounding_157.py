"""B157: nearest-ten linked amounts, no changes to manual stakes."""
import unittest
from tempfile import TemporaryDirectory
from entry_ratio_154 import amount, round_linked, RATIOS, RatioPanel
from entry_source_155 import SOURCES
from test_entry_source_155 import presenter, state, Var
from types import SimpleNamespace

class RoundingTests(unittest.TestCase):
    def test_nearest_ten(self):
        for value, expected in [('111.3','110'),('127','130'),('114.999','110'),('115','120'),('0','0'),('4.99','0'),('5','10')]:
            self.assertEqual(round_linked(value), expected)
        for value in (None,'—','bad','-1','NaN','Infinity'):
            self.assertIsNone(round_linked(value))
        self.assertEqual(amount('222.6',50),'110')
        self.assertEqual(amount('254',50),'130')
        self.assertEqual(amount('114.99',100),'110')
    def test_three_sources_and_visible_quotes(self):
        with TemporaryDirectory() as folder:
            ui=presenter(folder)
            ui.ratio_percent=100
            ui.set_weighted_average('111.3')
            ui.set_dynamic_sources({'amount':'127','count':'115'})
            ui.update(state())
            from edition import DIRECTION
            if DIRECTION=='B':
                # 241: 资金动态、注码动态只作观察，不能选为联动来源，金额不跟着变
                self.assertEqual(ui.app.bet.get(),'110')
                for source in ('amount','count'):
                    self.assertFalse(ui.set_link_source(source))
                    self.assertEqual(ui.ratio_source,'average'); self.assertEqual(ui.app.bet.get(),'110')
                return
            for source,expected in [('average','110'),('amount','130'),('count','120')]:
                ui.set_link_source(source)
                self.assertEqual(ui.app.bet.get(),expected)
                panel=RatioPanel.__new__(RatioPanel)
                panel.ui=ui
                panel.average=Var()
                panel.sources=SimpleNamespace(refresh=lambda:None)
                panel.quotes={p:Var() for p in RATIOS}
                panel.refresh()
                self.assertEqual(panel.average.get(),expected)
                self.assertEqual(panel.quotes[100].get(),expected+' 元')
            ui.ratio_percent=None
            ui.entry_amounts['二加一']='0.1'
            ui.refresh_ratio_selection()
            self.assertEqual(ui.app.bet.get(),'0.1')
            self.assertEqual(ui.ratio_sources['amount'],'127')

if __name__=='__main__':unittest.main()
