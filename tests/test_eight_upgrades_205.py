import sys
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))

from banker_rules_205 import banker_offer
from indicator_alerts_205 import TransitionTracker


class EightUpgradeTests(TestCase):
    def test_filter_and_third_banker_amount(self):
        quote = {'direction': 'B', 'name': '庄买点', 'amount': '100'}
        for tail in (b'BBP', b'BPP', b'PBB', b'BBB'):
            self.assertIs(banker_offer(quote, tail), quote)
        self.assertIsNone(banker_offer(quote, b'PPP', '160'))
        self.assertIsNone(banker_offer(None, b'PBB', '160'))
        self.assertIs(banker_offer(quote, b'BBB', '160'), quote)
        self.assertEqual(banker_offer(quote, b'PBB', '160')['amount'], '160')
        self.assertEqual(quote['amount'], '100')
        player = dict(quote, direction='P')
        self.assertIs(banker_offer(player, b'PPP', '160'), player)

    def test_bollinger_notifies_once_and_rearms(self):
        for outside, inside, index in ((b'P', b'B', 4), (b'B', b'P', 5)):
            tracker = TransitionTracker()
            road = b'BP'*10
            events = []
            for symbol in [b'', outside, outside, inside, outside, outside]:
                road += symbol
                events.extend(tracker.update(road, '86', (0,)*4, (True, True)))
            self.assertEqual([event[0] for event in events], [index, index])
            self.assertEqual(tracker.update(road, '86', (0,)*4, (True, True)), [])

    def test_signed_cumulative_profit_and_clear(self):
        from app_controller import Controller
        with TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            controller = Controller(folder)
            try:
                controller.restart_small_round()
                controller.record('B', '40')
                self.assertEqual(Decimal(controller.restart_small_round()['cumulative_profit']), 38)
                self.assertEqual(Decimal(controller.restart_small_round()['cumulative_profit']), 38)
                controller.record('P', '18')
                self.assertEqual(Decimal(controller.restart_small_round()['cumulative_profit']), 20)
                controller.record('B', '20')
                before = controller.snapshot()
                controller.clear_small_round_cumulative_profit()
                after = controller.snapshot()
                self.assertEqual(before['state'], after['state'])
                self.assertEqual(before['small_round']['net'], after['small_round']['net'])
                self.assertEqual(after['small_round']['cumulative_profit'], '0')
            finally:
                controller.close(False)
