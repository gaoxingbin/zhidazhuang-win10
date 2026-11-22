import unittest
from four_entry_120 import FourEntryTracker

class FourEntry120Tests(unittest.TestCase):
    def tracker(self, sequence, stakes=("40","80","160")):
        t = FourEntryTracker(stakes)
        for c in sequence: t.consume(c, 0)
        return t

    def test_jump_continues_and_breaks(self):
        t = self.tracker("PPBPBP")
        self.assertIn("单跳", t.modes())
        t.consume("B")
        self.assertNotIn("单跳", t.modes())
        t.consume("P", 0)
        self.assertIn("单跳", t.modes())
        t.consume("P")
        self.assertNotIn("单跳", t.modes())
        t = self.tracker("PPBPBPBB")
        self.assertNotIn("单跳", t.modes())

    def test_different_references_repeat(self):
        t = self.tracker("PPBPPBBPPBPB")
        self.assertIn("打不同", t.modes())
        t.consume("B")
        self.assertNotIn("打不同", t.modes())
        for c in "PPBPPPB": t.consume(c, 0)
        self.assertIn("打不同", t.modes())

    def test_two_plus_one_repeat(self):
        t = self.tracker("PPBPBPPBBPPBPBPPB")
        self.assertIn("二加一", t.modes())
        t.consume("B")
        self.assertNotIn("二加一", t.modes())
        for c in "PBPBPB": t.consume(c, 0)
        self.assertIn("二加一", t.modes())

    def test_shared_positive_progression_three_and_loss(self):
        t = self.tracker("PPBPBP")
        for amount, next_tier in [("40",1),("80",2),("160",0)]:
            self.assertEqual(t.preview()["stake"], amount)
            t.consume("B")
            self.assertEqual(t.tier,next_tier)
            t.consume("P", 0)
        self.assertEqual(t.completed_wins,1)
        t.consume("B")
        t.consume("P",0)
        t.consume("P")
        self.assertEqual(t.tier,0)

    def test_two_and_sparse_stakes_ties_and_unplaced(self):
        t=self.tracker("PPBPBP",("40","","80"))
        t.consume("T")
        self.assertEqual(t.tier,0)
        t.consume("B",0)
        t.consume("P",0)
        self.assertEqual(t.tier,0)
        t.consume("B")
        t.consume("P",0)
        self.assertEqual(t.preview()["stake"],"80")
        t.consume("B")
        self.assertEqual(t.tier,0)
        self.assertEqual(t.completed_wins,1)

    def test_overlap_is_one_bet(self):
        t=self.tracker("PPBPBP")
        self.assertIn("单跳",t.modes())
        self.assertIn("三珠路",t.modes())
        t.consume("B")
        self.assertEqual(t.bets,1)
        self.assertEqual(t.tier,1)
