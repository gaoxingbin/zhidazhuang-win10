"""B112: current photograph 9156 retained; only a closed funding cycle resets.

No B/P historical minimum scan and no changes to wagering, accounting, virtual
additions or existing manual funding close semantics.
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
from real_asset_usage_112 import RealAssetUsage


class RealAssetUsage112Test(unittest.TestCase):
    def test_9156_is_floor_and_greatest_balance_loss_wins(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as root:
            p=RealAssetUsage(root)
            def observe(n,h,b):
                return p.observe(round_number=n,hands=h,balance=b,
                                 initial=13000,history_revision=("source","rev1"))
            a=observe(8,120,3844)
            self.assertEqual(D(a["max_assets"]),D(9156))
            self.assertTrue(a["known_photo_seeded"])
            self.assertEqual(D(observe(8,121,4500)["max_assets"]),D(9156))
            self.assertEqual(D(observe(8,122,3000)["max_assets"]),D(10000))
            self.assertEqual(D(observe(8,123,4800)["max_assets"]),D(10000))
            reopened=RealAssetUsage(root)
            a=reopened.observe(round_number=8,hands=123,balance=4800,
                initial=13000,history_revision=("source","rev1"))
            self.assertEqual(D(a["max_assets"]),D(10000))
            # First manual closure: archive 10000, new round must show zero.
            b=reopened.observe(round_number=9,hands=0,balance=4800,
                initial=13000,closed_rounds=({"number":8,"type":"manual"},),
                history_revision=("source","rev1"))
            self.assertEqual(D(b["max_assets"]),D(0))
            self.assertEqual(len(b["closed"]),1)
            self.assertEqual(D(b["closed"][0]["max_assets"]),D(10000))
            self.assertEqual(b["closed"][0]["reason"],"manual")
            # Reopening / next hand measures against new round opening funds.
            c=reopened.observe(round_number=9,hands=1,balance=4600,
                initial=13000,history_revision=("source","rev1"))
            self.assertEqual(D(c["max_assets"]),D(200))
            c=reopened.observe(round_number=9,hands=2,balance=4750,
                initial=13000,history_revision=("source","rev1"))
            self.assertEqual(D(c["max_assets"]),D(200))
            restored=RealAssetUsage(root).observe(
                round_number=9,hands=2,balance=4750,initial=13000,
                history_revision=("source","rev1"))
            self.assertEqual(D(restored["max_assets"]),D(200))
            self.assertEqual(len(restored["closed"]),1)

    def test_manual_button_closes_and_archives_without_changing_ledger(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as root:
            c=Controller(root)
            c.set_initial("13000")
            c.record("P","100")
            c.record("P","200")
            v=c.record("B","100")  # +95, net -205
            self.assertEqual(D(v["modification"]["current"]["max_assets"]),D(300))
            self.assertEqual(D(v["funds"]),D(12795))
            self.assertEqual(D(v["state"]["L"]),D(-205))
            c.close(False)
            c=Controller(root)
            self.assertEqual(D(c.snapshot()["modification"]["current"]["max_assets"]),D(300))
            closed=c.finish_money_round()
            self.assertEqual(D(closed["modification"]["current"]["max_assets"]),D(0))
            self.assertEqual(D(closed["funds"]),D(12795))
            self.assertEqual(len(closed["asset_usage_history"]["closed"]),1)
            saved=closed["asset_usage_history"]["closed"][0]
            self.assertEqual(D(saved["max_assets"]),D(300))
            self.assertEqual(saved["reason"],"manual")
            self.assertEqual(saved["hands"],3)
            following=c.record("P","40")
            self.assertEqual(D(following["modification"]["current"]["max_assets"]),D(40))
            # An ordinary recovery below the funding target cannot lower the peak.
            following=c.record("B","20")
            self.assertEqual(D(following["modification"]["current"]["max_assets"]),D(40))
            self.assertEqual(len(following["asset_usage_history"]["closed"]),1)
            c.close(False)
            c=Controller(root)
            self.assertEqual(D(c.snapshot()["modification"]["current"]["max_assets"]),D(40))
            self.assertEqual(len(c.snapshot()["asset_usage_history"]["closed"]),1)
            # Original automatic funding-cycle settlement must still work:
            # it archives the second 40-unit peak and opens cycle 3 at zero.
            automatically_closed=c.record("B","100")
            self.assertEqual(D(automatically_closed["modification"]["current"]["max_assets"]),D(0))
            self.assertEqual(len(automatically_closed["asset_usage_history"]["closed"]),2)
            self.assertEqual(D(automatically_closed["asset_usage_history"]["closed"][1]["max_assets"]),D(40))
            self.assertEqual(automatically_closed["asset_usage_history"]["closed"][1]["reason"],"automatic")
            c.close(False)

    def test_history_revision_does_not_invent_an_end_round(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as root:
            p=RealAssetUsage(root)
            a=p.observe(round_number=5,hands=30,balance=3844,initial=13000,
                history_revision=("file0","old"))
            self.assertEqual(D(a["max_assets"]),D(9156))
            b=p.observe(round_number=4,hands=29,balance=3800,initial=13000,
                history_revision=("file1","corrected"))
            self.assertEqual(D(b["max_assets"]),D(9200))
            self.assertEqual(len(b["closed"]),0)

    def test_new_cycle_no_reseed_and_initial_edit_not_a_loss(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as root:
            p=RealAssetUsage(root)
            a=p.observe(round_number=1,hands=1,balance=-900,initial=100,
                history_revision="same")
            self.assertEqual(D(a["max_assets"]),D(100))
            b=p.observe(round_number=1,hands=1,balance=1000,initial=2000,
                history_revision="same")
            self.assertEqual(D(b["max_assets"]),D(1000))
            c=p.observe(round_number=2,hands=0,balance=1000,initial=2000,
                history_revision="same")
            self.assertEqual(D(c["max_assets"]),D(0))
            self.assertEqual(D(p.observe(round_number=2,hands=1,balance=900,initial=2000,
                history_revision="same")["max_assets"]),D(100))

if __name__=="__main__":
    unittest.main()
