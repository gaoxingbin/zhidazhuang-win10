import tempfile
import unittest
from dual_caption_173 import captions
from test_entry_source_155 import presenter, state, Var
from entry_switches_134 import defaults
from boll_entry_161 import NAME

class DualCaptionTests(unittest.TestCase):
    def test_all_names_and_amount(self):
        b=dict(name='二加一',amount='200',direction='B')
        bank,player=captions(b,(('闲图形1','80'),('闲闲庄闲','90')),('二加一','庄图形1',NAME),'200')
        for item in ('庄闲冲突','买庄 二加一 200','庄图形1',NAME):
            self.assertIn(item,bank)
        self.assertIn('闲图形1 买闲 80',player)
        self.assertIn('闲闲庄闲 买闲 90',player)
        self.assertEqual(captions(None,(),(),'200'),('',''))
        self.assertEqual(captions(None,(('闲图形1','80'),),(),'0'),('','闲图形1 买闲 80'))
    def test_live_overlap_and_edit(self):
        with tempfile.TemporaryDirectory() as d:
            ui=presenter(d)
            ui.compact_bank_caption=Var();ui.compact_player_caption=Var()
            ui.enabled=defaults();ui.enabled[NAME]=True
            s=state(player_pat_signal=True,boll_entry_161=('B',('上轨',)),casino_rolling_tail='PBBPPBP',casino_rolling_matches=(('B','PBP'),))
            ui.update(s)
            self.assertIn(' '+ui.app.bet.get(),ui.compact_bank_caption.get())
            self.assertTrue(ui.compact_player_caption.get().startswith('拍拍闲 买闲 '))
            self.assertNotIn(' / ', ui.compact_player_caption.get())
            self.assertIn(NAME,ui.compact_bank_caption.get())
            ui.app.bet.set('200');ui.refresh_dual_caption()
            self.assertIn('200',ui.compact_bank_caption.get())
            self.assertEqual(ui.app.direction.get(),'庄')
            ui.update(state(models=(),graph_models=(),casino_rolling_matches=(),casino_rolling_tail=''))
            self.assertEqual(ui.compact_bank_caption.get(),'')
            self.assertEqual(ui.compact_player_caption.get(),'')
