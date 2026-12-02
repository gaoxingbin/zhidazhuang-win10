"""219: 二加一突破（突破打单跳）是只打庄里唯一的买闲，买闲总开关关闭时也单独提示。"""
import unittest
from tempfile import TemporaryDirectory

from four_entry_120 import FourEntryTracker


class BreakthroughTests(unittest.TestCase):
    def test_signal_on_fourth_single_banker(self):
        tracker = FourEntryTracker()
        flags = [tracker.consume(o)['reverse_single_signal'] for o in 'PBPBPBPB']
        self.assertEqual(flags, [False] * 7 + [True])
        # two banker in a row clears it
        self.assertFalse(tracker.consume('B')['reverse_single_signal'])

    def test_shown_with_player_switch_off(self):
        from test_entry_source_155 import presenter, state, Var
        with TemporaryDirectory() as folder:
            ui = presenter(folder)
            ui.rules_206 = True
            ui.player_enabled = False
            ui._last_auto_amount = None
            ui.compact_bank_caption = Var()
            ui.compact_player_caption = Var()
            ui.ratio_percent = None
            ui.entry_amounts.update({'突破打单跳': '60'})
            road = state(count=9, models=(), graph_models=(), player_pat_signal=True,
                         casino_rolling_tail='BPBPBPB', reverse_single_signal=True)
            ui.update(road)
            caption = ui.compact_player_caption.get()
            self.assertIn('突破打单跳', caption)
            self.assertIn('60', caption)
            self.assertNotIn('拍拍', caption)  # other Player hints stay hidden
            ui.update(dict(road, count=10, reverse_single_signal=False))
            self.assertEqual(ui.compact_player_caption.get(), '')
            ui.enabled['突破打单跳'] = False
            ui.update(dict(road, count=11))
            self.assertEqual(ui.compact_player_caption.get(), '')


if __name__ == '__main__':
    unittest.main()
