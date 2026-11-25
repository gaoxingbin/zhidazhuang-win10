import tempfile
import unittest
from caption_priority_167 import visible
from test_entry_source_155 import presenter, state, Var
from entry_switches_134 import defaults
from boll_entry_161 import NAME

class PriorityTests(unittest.TestCase):
    def test_priority_and_single_caption(self):
        bank=dict(name='全盘三珠路', amount='110',direction='B',count=1)
        pat=dict(name='拍拍连', amount='30',direction='B',count=1,pat_priority=True)
        boll=dict(name=NAME, amount='110',direction='P',count=1)
        p=(('闲图形1','12'),('布林线','63.6'))
        self.assertEqual(visible(bank,boll,p),('','布林线 买闲 63.6'))
        self.assertEqual(visible(pat,boll,p),('拍拍连 30',''))
        self.assertEqual(visible(bank,dict(boll,direction='B'),p),('布林线买庄 110',''))
        self.assertEqual(visible(None,None,p),('','闲图形1 买闲 12'))
        self.assertEqual(visible(None,None,()),('',''))
        self.assertEqual(visible(bank,None,p),('全盘三珠路',''))
        # Legacy fallback keeps its numeric amount in the adjacent wager box.
        self.assertIn('110',visible(dict(bank,entry_amount_override=True),None,p)[0])
    def test_live_priority_does_not_change_wager(self):
        with tempfile.TemporaryDirectory() as d:
            ui=presenter(d)
            ui.compact_bank_caption=Var()
            ui.compact_player_caption=Var()
            ui.enabled=defaults()
            ui.enabled[NAME]=True
            ui.ratio_average='159'
            s=state(boll_entry_161=('P',('上轨',)))
            ui.update(s)
            bank_amount=ui.app.bet.get()
            self.assertEqual(ui.compact_player_caption.get(),'布林线 买闲 63.6')
            self.assertIn('买庄 二加一 '+bank_amount,ui.compact_bank_caption.get())
            ui.app.bet.set('33')
            ui.update(s)
            self.assertEqual(ui.app.bet.get(),'33')
            self.assertEqual(ui.app.direction.get(),'庄')
            ui.entry_amounts['拍拍连']='30'
            ui.update(dict(s,graph_models=('拍拍连',)))
            self.assertIn('买庄 拍拍连 30',ui.compact_bank_caption.get())
            self.assertEqual(ui.compact_player_caption.get(),'布林线 买闲 63.6')
            self.assertEqual(ui.app.bet.get(),'30')
