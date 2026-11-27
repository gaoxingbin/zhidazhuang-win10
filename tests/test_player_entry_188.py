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
