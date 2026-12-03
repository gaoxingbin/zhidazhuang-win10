from pathlib import Path
import sys, tempfile, unittest
sys.path[:0] = [str(Path(__file__).resolve().parents[1]), str(Path(__file__).resolve().parents[1] / 'core')]
from decimal import Decimal as D
from desktop_app import boot
from modification_one import Rules
from nosignal_238 import NAME, amount, label


def small_round(banker, player, net, active=True):
    return {'active': active, 'banker': banker, 'player': player, 'net': str(net)}


class NoSignalBanker239(unittest.TestCase):
    def test_only_after_a_banker_hand_in_the_round_road(self):
        self.assertEqual(label(small_round(1, 4, -130), False), '')
        self.assertEqual(label(small_round(0, 3, -30), True), NAME + ' 10')   # small round needs no 庄
        self.assertEqual(label(None, True), NAME)
        self.assertEqual(label(small_round(2, 1, -30, active=False), True), NAME)

    def test_losing_small_round_uses_average_loss_rounded_to_ten(self):
        # 闲20 庄10 下风10口 输100 -> 10
        self.assertEqual(label(small_round(10, 20, -100), True), NAME + ' 10')
        # -130 / |1-4| = -43.33 -> 40 ; -135 / 3 = -45 -> 50 (half up)
        self.assertEqual(label(small_round(1, 4, -130), True), NAME + ' 40')
        self.assertEqual(amount(small_round(2, 5, -135)), '50')

    def test_profit_zero_or_no_average_shows_hint_only(self):
        self.assertEqual(label(small_round(3, 1, 40), True), NAME)          # 盈利
        self.assertEqual(label(small_round(2, 2, 0), True), NAME)           # 0
        self.assertEqual(label(small_round(2, 2, -20), True), NAME)         # 庄闲相等：—
        self.assertEqual(label(small_round(5, 2, -20), True), NAME)         # 负溢出
        self.assertEqual(label(small_round(1, 5, -12), True), NAME)         # 3 rounds to 0


class AutoVirtualSwitch238(unittest.TestCase):
    def test_new_ledger_default_off_manual_unchanged_and_can_switch_on(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as root:
            c = boot(root)
            c.modification.set_b9(False, '15')
            self.assertFalse(c.modification.auto_virtual_enabled())
            for _ in range(5): c.record('P', 15)
            v = c.snapshot()
            self.assertEqual(D(v['virtual']['auto_added']), D(0))
            self.assertFalse(v['modification']['current']['auto_enabled'])
            c.append_virtual(25)
            self.assertEqual(D(c.snapshot()['virtual']['manual_added']), D(25))
            c.set_auto_virtual_enabled(True)
            for _ in range(5): c.record('P', 15)
            v = c.snapshot()
            self.assertTrue(v['modification']['current']['auto_enabled'])
            self.assertEqual(D(v['virtual']['auto_added']), D(20))   # 10-loss node only

    def test_existing_ledger_keeps_earlier_additions_after_upgrade(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as root:
            c = boot(root)
            c.modification.set_b9(False, '15')
            with c.modification.db:   # simulate a ledger created before 238
                c.modification.db.execute('DELETE FROM auto_virtual_switch_changes')
            c.modification.cache = c.modification.replay = None
            for _ in range(5): c.record('P', 15)
            self.assertEqual(D(c.snapshot()['virtual']['auto_added']), D(10))
            c.modification = Rules(c)   # first start of 238
            self.assertFalse(c.modification.auto_virtual_enabled())
            self.assertEqual(D(c.snapshot()['virtual']['auto_added']), D(10))
            for _ in range(5): c.record('P', 15)
            self.assertEqual(D(c.snapshot()['virtual']['auto_added']), D(10))


if __name__ == '__main__':
    unittest.main()
