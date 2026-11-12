"""Version 61: exact screenshot regression for 1222, 1225, 1228 and recovery."""
import unittest
from six_model_61 import SixModelTracker, replay, validate_stakes


class Latest61Tests(unittest.TestCase):
    def test_user_screenshot_1222_1225_and_suppress_1228(self):
        # The user screenshot shows first signal after #1219-1221 (BPP), then
        # #1222-1224 (PPP), then #1225-1227 (PPP). 61 MUST NOT bet on #1228.
        m=SixModelTracker(("40","80","150"))
        m.count=1218             # 3-hand grouping aligned with full old history
        m.active=True            # within a valid one/two-banker interval
        m.pause_reason=""
        for result in "BPP":m.consume(result)
        a=m.preview()
        self.assertEqual((a["next_count"],a["pattern"],a["stake"]),(1222,"BPP","40"))
        m.consume("P")           # #1222: lost 40
        m.consume("P")           # #1223
        m.consume("P")           # #1224
        b=m.preview()
        self.assertEqual((b["next_count"],b["pattern"],b["stake"]),(1225,"PPP","80"))
        m.consume("P")           # #1225 PPP-triggered 80 LOSES: immediate halt
        self.assertFalse(m.preview()["active"])
        self.assertEqual(m.preview()["pause_reason"],"ppp_missed")
        self.assertEqual(m.preview()["tier_index"],2)
        m.consume("P")
        m.consume("P")           # #1226-1227 both P
        c=m.preview()
        self.assertEqual(c["next_count"],1228)
        self.assertEqual(c["pattern"],"")
        self.assertEqual(c["stake"],"")
        self.assertEqual(c["tier_index"],2)
        self.assertEqual(c["bets"],2)
        for _ in range(30):m.consume("P")
        self.assertFalse(m.preview()["active"])
        self.assertEqual(m.preview()["bets"],2)
        self.assertEqual(m.preview()["tier_index"],2)
        m.consume("B")           # New B reactivates, old pending tier preserved
        self.assertTrue(m.preview()["active"])
        self.assertEqual(m.preview()["tier_index"],2)

    def test_pause_on_three_bankers_then_new_b_resumes(self):
        m=SixModelTracker()
        for result in "BB":m.consume(result)
        self.assertTrue(m.preview()["active"])
        m.consume("B")
        self.assertFalse(m.preview()["active"])
        self.assertEqual(m.preview()["pause_reason"],"three_bankers")
        for result in "P"*25:m.consume(result)
        self.assertFalse(m.preview()["active"])
        m.consume("B")
        self.assertTrue(m.preview()["active"])
        self.assertEqual(m.preview()["banker_run"],1)

    def test_ppp_win_starts_new_b_run(self):
        m=SixModelTracker()
        for result in "BPP":m.consume(result)
        m.consume("P")
        m.consume("P")
        m.consume("P")
        self.assertEqual(m.preview()["pattern"],"PPP")
        m.consume("B")          # PPP bet is successful; do not suspend.
        self.assertTrue(m.preview()["active"])
        self.assertEqual(m.preview()["tier_index"],0)

    def test_ties_and_editable_stakes(self):
        m=SixModelTracker(("40","80","150"))
        for result in "BTPPT":m.consume(result)
        self.assertEqual(m.preview()["count"],3)
        self.assertEqual(m.preview()["stake"],"40")
        self.assertEqual(validate_stakes(["1","30.50","99"]),("1","30.5","99"))

if __name__=="__main__":
    unittest.main()
