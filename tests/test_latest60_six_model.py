"""Version 60: pure six-pattern rules and history replay tests."""
import unittest
from six_model_60 import SixModelTracker, replay, validate_stakes

class SixModelTests(unittest.TestCase):
    def test_fixed_triples_and_tier_carry(self):
        m=SixModelTracker()
        for c in "BPP": m.consume(c)
        self.assertEqual((m.preview()["pattern"],m.preview()["stake"]),("BPP","10"))
        m.consume("P") # loses the $10 B bet
        self.assertEqual(m.preview()["tier_index"],1)
        m.consume("P"); m.consume("P")
        self.assertEqual((m.preview()["pattern"],m.preview()["stake"]),("PPP","20"))
        m.consume("B") # wins $20
        self.assertEqual(m.preview()["tier_index"],0)
        m.consume("B"); m.consume("B") # third consecutive B must pause
        self.assertTrue(m.preview()["paused"])
        self.assertEqual(m.preview()["pattern"],"")
        for c in "PPPPPP":m.consume(c)
        self.assertFalse(m.preview()["active"])
        m.consume("B") # first B after P reopens
        self.assertTrue(m.preview()["active"])

    def test_idle_preserves_tier_and_loss_three_resets(self):
        m=SixModelTracker()
        for c in "BPP":m.consume(c)
        m.consume("P")
        for c in "PPP":m.consume(c) # only one next-group bet
        self.assertEqual(m.preview()["tier_index"],1)
        for c in "P"*9:m.consume(c)
        self.assertEqual(m.preview()["tier_index"],2)
        self.assertEqual(m.preview()["bets"],2)
        for c in "PPP":m.consume(c)
        self.assertEqual(m.preview()["bets"],3)
        self.assertEqual(m.preview()["tier_index"],0)
        self.assertEqual(m.preview()["full_losses"],1)

    def test_ties_never_count_and_settings_validate(self):
        m=replay("BTPPT")
        self.assertEqual(m["count"],3)
        self.assertEqual(m["pattern"],"BPP")
        self.assertEqual(validate_stakes(["5","12.50","60"]),("5","12.5","60"))
        with self.assertRaises(ValueError):validate_stakes(["0","20","40"])

if __name__=="__main__":
    unittest.main()
