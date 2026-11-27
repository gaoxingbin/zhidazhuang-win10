import unittest

from player_entry_188 import PLAYER_STRENGTH, THREE_OVER_EIGHT, buy_signals


class PlayerIndicatorTests(unittest.TestCase):
    def test_crossing_requires_two_complete_windows_and_does_not_repeat(self):
        self.assertNotIn(THREE_OVER_EIGHT, buy_signals('BBBBBBBP'))
        self.assertIn(THREE_OVER_EIGHT, buy_signals('BBBBBBBBP'))
        self.assertNotIn(THREE_OVER_EIGHT, buy_signals('BBBBBBBBPP'))
        self.assertFalse(buy_signals('BBBBBBBBPB'))

    def test_strength_only_triggers_at_transition_on_player(self):
        road = 'BBBBBPPPPPBBBBPPPPPP'
        self.assertIn(PLAYER_STRENGTH, buy_signals(road))
        self.assertNotIn(PLAYER_STRENGTH, buy_signals(road + 'P'))
        self.assertNotIn(PLAYER_STRENGTH, buy_signals(road + 'B'))

class OnlyPatPlayerAdvice(unittest.TestCase):
    def test_other_signals_never_become_pat_quotes(self):
        from player_entry_165 import pat_quotes
        state = dict(player_indicator_signals=(THREE_OVER_EIGHT, PLAYER_STRENGTH),
                     boll_entry_161=('P', '上轨'), reverse_single_signal=True,
                     reverse_double_signal=True, casino_rolling_tail='PBPPBPP')
        self.assertEqual(pat_quotes(state, 100, {}), ())
        state['player_pat_signal'] = True
        self.assertEqual(pat_quotes(state, 100, {'P:pat': '25'}), (('拍拍闲', '25'),))
        self.assertEqual(pat_quotes(state, 100, {}), (('拍拍闲', '40'),))
