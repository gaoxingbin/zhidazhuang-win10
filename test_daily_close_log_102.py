"""102: daily close log is independent from the betting ledger."""
import tempfile
import unittest
from datetime import datetime, timezone, timedelta
from pathlib import Path
from decimal import Decimal
from daily_close_log_102 import DailyCloseLog, describe, wind

def view(balance, diff, average, money_round=1):
    return {"funds": str(balance), "virtual": {"combined_assets": "99999999"},
            "modification": {"current": {"diff": diff, "average": average,
                                         "money_number": money_round}}}

class DailyCloseTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.log=DailyCloseLog(self.temp.name)
        self.t1=datetime(2026,11,16,22,0,tzinfo=timezone(timedelta(hours=-5)))
        self.t2=datetime(2026,11,17,22,0,tzinfo=timezone(timedelta(hours=-5)))

    def test_first_baseline_and_both_winds(self):
        first=self.log.close(view(45000,-80,120),self.t1)
        self.assertIsNone(first["per_hand"])
        self.assertEqual(wind(-80),"下风80口")
        self.assertEqual(wind(10),"上风10口")
        second=self.log.close(view(45500,-70,130),self.t2)
        self.assertEqual(second["balance_change"],"+500")
        self.assertEqual(second["hand_change"],10)
        self.assertEqual(second["per_hand"],"+50.00")
        self.assertEqual(second["relation"],"低于")

    def test_more_downwind_and_loss(self):
        self.log.close(view(45000,-80,130),self.t1)
        second=self.log.close(view(44600,-90,35),self.t2)
        self.assertEqual(second["hand_change"],-10)
        self.assertEqual(second["balance_change"],"-400")
        self.assertEqual(second["per_hand"],"-40.00")
        self.assertEqual(second["relation"],"高于")

    def test_upwind_profit_average(self):
        self.log.close(view(45000,2,99),self.t1)
        second=self.log.close(view(45400,10,40),self.t2)
        self.assertEqual(second["hand_change"],8)
        self.assertEqual(second["per_hand"],"+50.00")
        self.assertIn("上风",wind(second["diff"]))

    def test_crossing_zero(self):
        self.log.close(view(45000,-8,20),self.t1)
        second=self.log.close(view(45090,10,5),self.t2)
        self.assertEqual(second["hand_change"],18)
        self.assertEqual(second["per_hand"],"+5.00")

    def test_real_loss_despite_three_hands_improvement(self):
        # 99 to 96 downwind: an improving hand difference cannot erase a cash loss.
        self.log.close(view("3843.90",-99,158),self.t1)
        second=self.log.close(view("3741.95",-96,164),self.t2)
        self.assertEqual(second["balance_change"],"-101.95")
        self.assertEqual(second["hand_change"],3)
        self.assertEqual(second["per_hand"],"-33.98")
        self.assertEqual(second["relation"],"低于")
        self.assertIn("盈亏-33.98元",second["explanation"])
        self.assertNotIn("per_hand",self.log.rows[-1])
        self.assertEqual(DailyCloseLog(self.temp.name).history()[-1]["per_hand"],"-33.98")

    def test_round_boundary_and_no_zero_division(self):
        self.log.close(view(45000,-80,120,1),self.t1)
        second=self.log.close(view(46000,10,80,2),self.t2)
        self.assertIsNone(second["hand_change"])
        self.assertIsNone(second["per_hand"])
        self.assertIn("资金回合",second["explanation"])
        zero=describe({"day":"2026-11-17","closed_at":"","balance":"45100","diff":-80,"money_round":1,"weighted_average":"100","note":""},
                      {"day":"2026-11-16","closed_at":"","balance":"45000","diff":-80,"money_round":1,"weighted_average":"100","note":""})
        self.assertIsNone(zero["per_hand"])

    def test_daily_unique_and_notes_survive_restart(self):
        self.log.close(view(45000,3,90),self.t1)
        self.log.save_note("2026-11-16","这天上风，但实际没有提款")
        second=self.log.close(view(45001,4,90),self.t1+timedelta(minutes=1))
        self.assertEqual(second["balance"],"45001")
        self.assertEqual(second["diff"],4)
        new=DailyCloseLog(self.temp.name)
        self.assertEqual(len(new.rows),1)
        self.assertEqual(new.history()[0]["balance"],"45001")
        self.assertEqual(new.history()[0]["note"],"这天上风，但实际没有提款")

    def test_virtual_value_never_used(self):
        self.log.close(view(500,-5,100),self.t1)
        self.assertEqual(self.log.rows[0]["balance"],"500")
        self.assertNotIn("virtual",self.log.rows[0])
        self.assertEqual(self.log.rows[0]["weighted_average"],"100")

    def test_corrupt_file_never_overwritten(self):
        file=Path(self.temp.name)/"daily_close_log_102.json"
        file.write_text("corrupt",encoding="utf-8")
        log=DailyCloseLog(self.temp.name)
        self.assertIsNotNone(log.load_error)
        with self.assertRaises(ValueError):
            log.close(view(10,1,2),self.t1)
        self.assertEqual(file.read_text(encoding="utf-8"),"corrupt")

if __name__=="__main__":
    unittest.main()
