"""221: 买点每口重新审核及二加一突破买闲."""
import random
import sys
import tempfile
import unittest
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[1]), str(Path(__file__).resolve().parents[1] / 'core')]

from four_entry_120 import FourEntryTracker
from test_entry_source_155 import presenter, state, Var


def ui206(folder):
    ui = presenter(folder)
    ui.rules_206 = True
    ui.player_enabled = False
    ui._last_auto_amount = None
    ui.compact_bank_caption = Var()
    ui.compact_player_caption = Var()
    ui.ratio_percent = None
    return ui


class BreakthroughTests(unittest.TestCase):
    def test_fourth_single_banker_buys_player_without_different(self):
        with tempfile.TemporaryDirectory() as folder:
            ui = ui206(folder)
            ui.entry_amounts.update({'突破打单跳': '60', '打不同': '40'})
            road = state(count=8, models=('打不同',), graph_models=(),
                         casino_rolling_tail='PBPBPBPB', reverse_single_signal=True)
            ui.update(road)
            self.assertNotIn('打不同', ui.compact_bank_caption.get())
            self.assertIn('突破打单跳', ui.compact_player_caption.get())
            self.assertIn('买闲', ui.compact_player_caption.get())
            self.assertEqual(ui.app.direction.get(), '闲')
            self.assertEqual(ui.app.bet.get(), '60')
            self.assertEqual(ui.selected_source, '')  # never books a Banker tier source
            # Next hand breaks it: hint cleared, 下一注 back to 庄 and empty.
            ui.update(dict(road, count=9, models=(), casino_rolling_tail='BPBPBPBB',
                           reverse_single_signal=False))
            self.assertEqual(ui.compact_bank_caption.get(), '')
            self.assertEqual(ui.compact_player_caption.get(), '')
            self.assertEqual(ui.app.direction.get(), '庄')
            self.assertEqual(ui.app.bet.get(), '')

    def test_switch_off_keeps_original_banker_display(self):
        with tempfile.TemporaryDirectory() as folder:
            ui = ui206(folder)
            ui.enabled['突破打单跳'] = False
            ui.entry_amounts.update({'打不同': '40'})
            ui.update(state(count=8, models=('打不同',), graph_models=(),
                            casino_rolling_tail='PBPBPBPB', reverse_single_signal=True))
            self.assertIn('打不同 40', ui.compact_bank_caption.get())
            self.assertEqual(ui.app.direction.get(), '庄')

    def test_player_switch_on_also_hides_different(self):
        with tempfile.TemporaryDirectory() as folder:
            ui = ui206(folder)
            ui.player_enabled = True
            ui.entry_amounts.update({'突破打单跳': '60'})
            ui.update(state(count=8, models=('打不同',), graph_models=(),
                            casino_rolling_tail='PBPBPBPB', reverse_single_signal=True))
            self.assertNotIn('打不同', ui.compact_bank_caption.get())
            self.assertEqual(ui.app.direction.get(), '闲')
            self.assertEqual(ui.app.bet.get(), '60')


class StaleTests(unittest.TestCase):
    def test_broken_buy_point_is_void_on_next_hand(self):
        with tempfile.TemporaryDirectory() as folder:
            ui = ui206(folder)
            road = state(count=5, models=('打不同',), graph_models=(), stake='40',
                         shared_tier_stake='40', casino_rolling_tail='BPPB')
            ui.update(road)
            self.assertIn('打不同', ui.compact_bank_caption.get())
            self.assertEqual(ui.app.bet.get(), '40')
            ui.update(dict(road, count=7, models=(), active=False, casino_rolling_tail='PPBP'))
            self.assertEqual(ui.compact_bank_caption.get(), '')
            self.assertEqual(ui.app.bet.get(), '')
            self.assertIsNone(ui.selected_entry)

    def test_new_hand_clears_manual_amount_same_hand_keeps_it(self):
        with tempfile.TemporaryDirectory() as folder:
            ui = ui206(folder)
            ui.entry_amounts.update({'打不同': '40', 'B:PBP': '80'})
            road = state(count=7, models=('打不同',), graph_models=(),
                         casino_rolling_tail='BPBP', casino_rolling_matches=(('B', 'PBP'),))
            ui.update(road)
            ui.app.bet.set('55')
            ui.update(road)
            self.assertEqual(ui.app.bet.get(), '55')
            ui.update(dict(road, count=8))
            self.assertEqual(ui.app.bet.get(), '')

    def test_selection_not_supported_by_latest_hand_is_dropped(self):
        from entry_audit_221 import still_valid
        quote = ({'name': '三珠路买庄'},)
        self.assertIsNone(still_valid({'name': '打不同', 'direction': 'B'}, {'models': ('三珠路',)}, quote))
        self.assertIsNone(still_valid({'name': '单拍连', 'direction': 'B'}, {'graph_models': ()}, quote))
        self.assertIsNone(still_valid({'name': '三珠路', 'direction': 'B'}, {'models': ('三珠路',)}, ()))
        kept = {'name': '三珠路', 'direction': 'B'}
        self.assertIs(still_valid(kept, {'models': ('三珠路',), 'active': True}, quote), kept)

    def test_each_hand_matches_a_fresh_replay(self):
        """Displayed Banker buy points == a brand-new replay of the same hands."""
        from entry_audit_221 import current_banker_state
        from entry_switches_134 import defaults
        enabled = defaults()
        rng = random.Random(221)
        with tempfile.TemporaryDirectory() as folder:
            ui = ui206(folder)
            live = FourEntryTracker()
            road = ''
            for _ in range(600):
                outcome = 'B' if rng.random() < 0.5 else 'P'
                road += outcome
                view = live.consume(outcome)
                fresh = FourEntryTracker()
                for item in road:
                    expected = fresh.consume(item)
                expected = current_banker_state(expected, enabled)
                ui.update(view)
                shown = ui._caption_state
                self.assertEqual(tuple(shown.get('models') or ()), tuple(expected.get('models') or ()))
                self.assertEqual(tuple(shown.get('graph_models') or ()), tuple(expected.get('graph_models') or ()))
                if view.get('reverse_single_signal'):
                    self.assertNotIn('打不同', shown.get('models') or ())
                    self.assertEqual(ui.app.direction.get(), '闲')
                else:
                    self.assertEqual(ui.app.direction.get(), '庄')
                if not ui._banker_quotes and not ui._breakthrough_221:
                    self.assertEqual(ui.app.bet.get(), '')
                    self.assertEqual(ui.compact_bank_caption.get(), '')


class LedgerCountTests(unittest.TestCase):
    def test_point_one_counts_in_pattern_point_two_does_not(self):
        from app_controller import Controller
        # Windows keeps the audit log open briefly; ignore temp cleanup only.
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            controller = Controller(folder)
            try:
                for outcome in 'PBPBPBP':
                    controller.record(outcome, bet='0.1')
                controller.record('P', bet='0.2')  # finance-only, not in the pattern
                view = controller.record('B', bet='0.1')
                self.assertTrue(view['six_model']['reverse_single_signal'])
                view = controller.record('B', bet='0.1')
                self.assertFalse(view['six_model']['reverse_single_signal'])
            finally:
                controller.close(make_backup=False)


if __name__ == '__main__':
    unittest.main()
