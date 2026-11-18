"""B111: use ONLY the screenshot's current true-balance arithmetic.

User rule: displayed used capital = max(0, min(initial, initial - current
real funds)). No historical minimum/peak backfill; other calculations unchanged.
"""
import tempfile
import unittest
import sys
from decimal import Decimal as D
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT/'core'))
from app_controller import Controller


class CurrentRealAssetUsage111Test(unittest.TestCase):
    def test_user_screenshot_balances_and_recovery(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True,prefix="b111-screenshot-") as root:
            c=Controller(root)
            c.set_initial("13000")
            c.record("B","10843.16")   # +10301 net: historical profit, irrelevant to display
            c.finish_money_round()
            first=c.record("P","19096")
            self.assertEqual(D(first["funds"]),D(4205))
            self.assertEqual(D(first["modification"]["current"]["max_assets"]),D(8795))
            self.assertEqual(D(first["modification"]["current"]["money_profit"]),D(-19096))
            second=c.record("P","361")
            self.assertEqual(D(second["funds"]),D(3844))
            self.assertEqual(D(second["modification"]["current"]["max_assets"]),D(9156))
            self.assertEqual(D(second["virtual"]["combined_added"]),D(0))
            recovered=c.record("B","100")
            self.assertEqual(D(recovered["funds"]),D(3939))
            # Latest rule: only current balance matters. NEVER preserve 9156
            # merely because it was observed before this recovery.
            self.assertEqual(D(recovered["modification"]["current"]["max_assets"]),D(9061))
            c.close(False)
            reopened=Controller(root)
            self.assertEqual(D(reopened.snapshot()["modification"]["current"]["max_assets"]),D(9061))
            reopened.close(False)

    def test_cash_and_virtual_do_not_distort_formula(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True,prefix="b111-cash-") as root:
            c=Controller(root);c.set_initial("13000")
            c.record("P","100")
            c.append_virtual(5400)
            before=c.snapshot()
            self.assertEqual(D(before["funds"]),D(12900))
            self.assertEqual(D(before["modification"]["current"]["max_assets"]),D(100))
            withdrawn=c.record(None,cash="-4000")
            self.assertEqual(D(withdrawn["funds"]),D(8900))
            self.assertEqual(D(withdrawn["modification"]["current"]["max_assets"]),D(4100))
            self.assertEqual(int(withdrawn["state"]["S"]),1)
            deposited=c.record(None,cash="5000")
            self.assertEqual(D(deposited["funds"]),D(13900))
            self.assertEqual(D(deposited["modification"]["current"]["max_assets"]),D(0))
            c.close(False)

    def test_never_exceeds_initial_in_negative_balance_simulation(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True,prefix="b111-cap-") as root:
            c=Controller(root);c.set_initial("100")
            v=c.record("P","1000")
            self.assertEqual(D(v["funds"]),D(-900))
            self.assertEqual(D(v["modification"]["current"]["max_assets"]),D(100))
            update=c.set_initial("2000")
            self.assertEqual(D(update["funds"]),D(1000))
            self.assertEqual(D(update["modification"]["current"]["max_assets"]),D(1000))
            c.close(False)

    def test_display_only_does_not_change_account_profit(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True,prefix="b111-only-") as root:
            c=Controller(root);c.set_initial("13000")
            v=c.record("P","100")
            self.assertEqual(D(v["state"]["L"]),D(-100))
            self.assertEqual(D(v["state"]["I"]),D(-100))
            self.assertEqual(D(v["funds"]),D(12900))
            self.assertEqual(D(v["modification"]["current"]["max_assets"]),D(100))
            c.close(False)

if __name__=="__main__":
    unittest.main()
