import unittest
import tempfile
from player_entry_165 import NEW, quotes, stake, save, load, banker_state
from four_entry_120 import FourEntryTracker
from test_entry_source_155 import presenter, state

class PlayerCaptionTests(unittest.TestCase):
    def test_exact_patterns(self):
        for key, name, p in NEW:
            if p is None:
                continue
            self.assertIn((name,'40'), quotes({'casino_rolling_tail':p},100,{},{}))
            self.assertNotIn((name,'40'), quotes({'casino_rolling_tail':p[1:]},100,{},{}))
            self.assertFalse(quotes({'casino_rolling_tail':p+'B'},100,{},{}))
            self.assertFalse(quotes({'casino_rolling_tail':p},100,{},{},False))
    def test_player_pat_rechecks_each_hand(self):
        tracker = FourEntryTracker()

        def advance(road):
            return [any(name == '拍拍闲' for name, _ in quotes(
                tracker.consume(hand, 0, bet_source=''), 100, {}, {}))
                for hand in road]

        reference = 'BPPBPPPBPB'
        self.assertFalse(any(advance(reference + 'PPB')))
        self.assertEqual(advance('PTPPBBPPBPB'),
                         [True, True, False, False, False, False,
                          True, False, False, True, False])
        self.assertFalse(any(advance('PPBPB')))
        self.assertFalse(any(advance(reference + 'PPB')))
        self.assertEqual(advance('P'), [True])

    def test_amounts_and_persistence(self):
        self.assertEqual(stake('123.45'),'50')
        for average, expected in (('155.75','60'),('159','65'),('169.5','70'),('321.5','130'),('156.25','65'),('0','0')):
            self.assertEqual(stake(average),expected)
        self.assertEqual(stake('159','63.6'),'63.6')
        self.assertEqual(stake(100,'0'),'0')
        self.assertEqual(stake(100,'0.1'),'0.1')
        self.assertEqual(stake('—'),'')
        from player_entry_165 import pat_quotes
        self.assertEqual(pat_quotes({'player_pat_signal': True}, 100,
                                    {'P:pat': '0'}, '80'), (('拍拍闲', '0'),))
        with tempfile.TemporaryDirectory() as d:
            key=NEW[0][0]
            self.assertEqual(load(d)[key],'')
            saved = save(d,{key:'12.5'})
            self.assertEqual(load(d),saved)
            self.assertEqual(quotes({'casino_rolling_tail':NEW[0][2]},100,{},load(d))[0][1],'12.5')
    def test_old_player_caption_and_bank_copy(self):
        s={'casino_rolling_matches':(('P','BPB'),('B','PBP'))}
        self.assertEqual(quotes(s,100,{'P:BPB':'0'},{}),(('闲图形1','0'),))
        self.assertEqual(banker_state(s)['casino_rolling_matches'],(('B','PBP'),))
        self.assertEqual(len(s['casino_rolling_matches']),2)
    def test_ui_does_not_change_bank_amount_or_direction(self):
        with tempfile.TemporaryDirectory() as d:
            ui=presenter(d)
            base=state()
            ui.update(base)
            self.assertEqual(ui.app.bet.get(),'60')
            ui.app.bet.set('33')
            ui.update(dict(base,casino_rolling_tail=NEW[0][2]))
            self.assertEqual(ui.app.bet.get(),'33')
            self.assertEqual(ui.app.direction.get(),'庄')
            self.assertNotIn('买闲',ui.compact_source.get())
            ui.update(dict(base, player_pat_signal=True))
            self.assertIn('拍拍闲 买闲 40',ui.compact_source.get())
            ui.player_amounts={'P:pat':'0.1'}
            ui.update(dict(base, player_pat_signal=True))
            self.assertEqual(ui.app.bet.get(),'33')
            self.assertIn('买闲 0.1',ui.compact_source.get())
            ui.update(base)
            self.assertNotIn('买闲',ui.compact_source.get())
