import unittest

from entry_rules_206 import BEAD, banker_state, fixed_pattern
from four_entry_120 import FourEntryTracker


class EntryRulesTests(unittest.TestCase):
    def test_fixed_group_and_global_filter(self):
        tracker = FourEntryTracker()
        for outcome in ('B', 'T', 'P', 'B'):
            state = banker_state(tracker.consume(outcome))
        self.assertEqual(state['count'], 3)
        self.assertIn(BEAD, state['models'])
        self.assertEqual(fixed_pattern(4, 'BPBP'), '')
        self.assertEqual(fixed_pattern(6, 'PPP'), 'PPP')
        state = banker_state(tracker.consume('P'))
        self.assertNotIn(BEAD, state['models'])
        self.assertIn(('B', 'PBP'), state['casino_rolling_matches'])
        tracker.consume('P')
        state = banker_state(tracker.consume('P'))
        self.assertEqual((state['models'], state['graph_models'], state['casino_rolling_matches']), ((), (), ()))
        self.assertEqual(banker_state(tracker.consume('T')), state)
        self.assertEqual(banker_state(tracker.consume('B'))['count'], 7)

    def test_only_one_statistics_event_for_the_unified_fixed_model(self):
        tracker = FourEntryTracker()
        for result in 'BBP':
            tracker.consume(result, 0)
        done = tracker.consume('B', 40, bet_source=BEAD, entry_rules_206=True)
        self.assertEqual((done['bets'], done['wins'], done['tier_index']), (1, 1, 1))

    def test_bollinger_middle_only_removal_and_player_gate(self):
        from entry_rules_206 import bollinger_state
        self.assertEqual(bollinger_state({'boll_entry_161': ('B', ('中轨',))}, False)['boll_entry_161'], None)
        self.assertEqual(bollinger_state({'boll_entry_161': ('B', ('上轨', '中轨', '下轨'))}, False)['boll_entry_161'],
                         ('B', ('上轨', '下轨')))
        player = {'boll_entry_161': ('P', ('中轨',))}
        self.assertIsNone(bollinger_state(player, False)['boll_entry_161'])
        self.assertEqual(bollinger_state(player, True), player)

    def test_independent_quotes_player_toggle_and_manual_stake(self):
        from test_entry_source_155 import presenter, state, Var
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as folder:
            ui = presenter(folder)
            ui.rules_206 = True
            ui.player_enabled = False
            ui._last_auto_amount = None
            ui.compact_bank_caption = Var()
            ui.compact_player_caption = Var()
            ui.ratio_percent = None
            ui.entry_amounts.update({'打不同': '40', 'B:PBP': '80', '单拍连': '200'})
            road = state(count=7, models=('单跳', '打不同'), graph_models=('单拍连',),
                         player_pat_signal=True, casino_rolling_tail='BPBP',
                         casino_rolling_matches=(('B', 'PBP'),))
            ui.app.bet.set('17')
            ui.update(road)
            self.assertIn('打不同 40', ui.compact_bank_caption.get())
            self.assertIn('第一式（闲庄闲） 80', ui.compact_bank_caption.get())
            self.assertNotIn('单拍连', ui.compact_bank_caption.get())
            self.assertEqual(ui.compact_player_caption.get(), '')
            # 221: a new hand never inherits the previous 下一注; several
            # banker hits leave it blank for manual entry.
            self.assertEqual(ui.app.bet.get(), '')
            ui.app.bet.set('17')
            ui.update(road)  # same hand refreshed: manual amount kept
            self.assertEqual(ui.app.bet.get(), '17')
            ui.player_enabled = True
            ui.update(road)
            self.assertTrue(ui._player_quotes)
            ui.player_enabled = False
            ui.update(dict(road, count=8, casino_rolling_tail='BPPP'))
            self.assertEqual(ui.compact_bank_caption.get(), '')
            self.assertEqual(ui.compact_player_caption.get(), '')
