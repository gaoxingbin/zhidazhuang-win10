import tempfile
import unittest
from types import SimpleNamespace
from casino_road_141 import matched_patterns
from player_entry_165 import pair_quotes, label
from entry_catalog_ui_153 import catalogue
from test_entry_source_155 import presenter, state, Var

class PairEntry204(unittest.TestCase):
    def test_exact_existing_patterns_and_only_restored_player(self):
        self.assertIn(('B','BBPP'), matched_patterns('BBPP'))
        self.assertIn(('P','PPBB'), matched_patterns('PPBB'))
        for road in ('BPB','BB','BBP','PPBBB','PPBBP','BPPPB'):
            self.assertFalse(pair_quotes({'casino_rolling_matches':matched_patterns(road)},100,{}),road)
        s={'casino_rolling_matches':matched_patterns('PPTBB')}
        self.assertEqual(label(pair_quotes(s,100,{})), '庄庄闲闲买点 买闲 40')
        self.assertEqual(label(pair_quotes(s,100,{'P:PPBB':'0.1'})), '庄庄闲闲买点 买闲 0.1')
        self.assertFalse(pair_quotes(s,100,{},enabled=False))
        names={key:title for title,_,key in catalogue()}
        self.assertEqual(names['B:BBPP'],'买庄：庄庄闲闲买点')
        self.assertEqual(names['P:PPBB'],'买闲：庄庄闲闲买点')

    def test_presenter_and_conflict_reference(self):
        with tempfile.TemporaryDirectory() as d:
            ui=presenter(d)
            ui.compact_bank_caption=Var()
            ui.compact_player_caption=Var()
            ui.update(state(models=(),casino_rolling_matches=(('B','BBPP'),)))
            self.assertIn('庄庄闲闲买点',ui.compact_bank_caption.get())
            self.assertIn('庄庄闲闲买点',ui.compact_source.get())
            self.assertEqual(ui.compact_player_caption.get(),'')
            ui.update(state(models=(),casino_rolling_matches=(('P','PPBB'),)))
            self.assertIn('庄庄闲闲买点 买闲',ui.compact_player_caption.get())
            self.assertEqual(ui.app.direction.get(),'庄')
            ui.app.view={'strength':{'count':1}}
            ui._conflict_votes=SimpleNamespace(read=lambda *args:(1,1,-1,-1))
            ui.update(state(casino_rolling_matches=(('P','PPBB'),)))
            self.assertIn('选择买庄',ui.compact_bank_caption.get())
            self.assertIn('冲突参考：庄庄闲闲买点 买闲',ui.compact_player_caption.get())
            self.assertEqual(ui.app.direction.get(),'庄')
            self.assertEqual(ui.app.bet.get(),'60')
            ui.update(state(models=(),casino_rolling_matches=()))
            self.assertEqual(ui.compact_player_caption.get(),'')
