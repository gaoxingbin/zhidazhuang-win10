"""B111 regression: max real capital used tracks account balance, never cycle P/L."""
from decimal import Decimal as D
import sys
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT/'core'))
from app_controller import Controller

class MaximumRealAssets111Tests(unittest.TestCase):
    def test_previous_profit_and_screen_balance_examples(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True,prefix="b111-peak-") as root:
            c=Controller(root)
            c.set_initial("13000")
            c.record("B","10843.16")  # Real previous profit = 10301.00.
            self.assertEqual(D(c.snapshot()["funds"]),D(23301))
            c.finish_money_round()
            self.assertEqual(D(c.snapshot()["modification"]["current"]["max_assets"]),D(0))
            first=c.record("P","19096")
            self.assertEqual(D(first["funds"]),D(4205))
            self.assertEqual(D(first["modification"]["current"]["money_profit"]),D(-19096))
            self.assertEqual(D(first["modification"]["current"]["max_assets"]),D(8795))
            later=c.record("P","361")
            self.assertEqual(D(later["funds"]),D(3844))
            self.assertEqual(D(later["modification"]["current"]["max_assets"]),D(9156))
            self.assertFalse(later["modification"]["current"]["negative_balance_seen"])
            recovered=c.record("B","100")
            self.assertEqual(D(recovered["funds"]),D(3939))
            self.assertEqual(D(recovered["modification"]["current"]["max_assets"]),D(9156))
            c.close(False)
            reopened=Controller(root)
            self.assertEqual(D(reopened.snapshot()["modification"]["current"]["max_assets"]),D(9156))
            reopened.close(False)

    def test_cash_movement_observed_without_adding_hand(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True,prefix="b111-cash-") as root:
            c=Controller(root);c.set_initial("13000")
            v=c.record("P","100")
            self.assertEqual(D(v["modification"]["current"]["max_assets"]),D(100))
            withdrawn=c.record(None,cash="-4000")
            self.assertEqual(D(withdrawn["funds"]),D(8900))
            self.assertEqual(D(withdrawn["modification"]["current"]["max_assets"]),D(4100))
            self.assertEqual(int(withdrawn["state"]["S"]),1)
            c.record(None,cash="5000")
            self.assertEqual(D(c.snapshot()["modification"]["current"]["max_assets"]),D(4100))
            c.close(False)

    def test_negative_simulated_balance_capped_and_marked(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True,prefix="b111-cap-") as root:
            c=Controller(root);c.set_initial("100")
            v=c.record("P","1000")
            self.assertEqual(D(v["funds"]),D(-900))
            self.assertEqual(D(v["modification"]["current"]["max_assets"]),D(100))
            self.assertTrue(v["modification"]["current"]["negative_balance_seen"])
            edited=c.set_initial("2000")
            self.assertEqual(D(edited["funds"]),D(1000))
            self.assertEqual(D(edited["modification"]["current"]["max_assets"]),D(1000))
            c.close(False)

    def test_prior_historical_losses_not_overwritten_by_recovery(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True,prefix="b111-recovery-") as root:
            c=Controller(root);c.set_initial("13000")
            c.record("P","500")
            c.record("P","100")
            self.assertEqual(D(c.snapshot()["modification"]["current"]["max_assets"]),D(600))
            c.record("B","500")
            self.assertEqual(D(c.snapshot()["modification"]["current"]["max_assets"]),D(600))
            c.close(False)

if __name__=="__main__":
    unittest.main()
