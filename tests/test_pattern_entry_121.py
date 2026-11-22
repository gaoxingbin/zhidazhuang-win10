import tempfile
import unittest
from pattern_entry_121 import NAMES, signals, display, load, save
from four_entry_120 import FourEntryTracker

def tracker(seq):
    t=FourEntryTracker()
    for s in seq:t.consume(s,0)
    return t

class Pattern121Tests(unittest.TestCase):
    def active(self, t):
        return signals(t.runs, t.pattern_models)

    def test_pat(self):
        first = "PPBBBPBBPBP"
        t = tracker(first)
        self.assertNotIn(NAMES[0], self.active(t))
        for s in "BBBP":
            t.consume(s, 0)
            self.assertNotIn(NAMES[0], self.active(t))
        for _ in range(20):
            t.consume("B", 0)
            self.assertIn(NAMES[0], self.active(t))
            t.consume("B", 0)
            self.assertNotIn(NAMES[0], self.active(t))
            t.consume("P", 0)
            self.assertNotIn(NAMES[0], self.active(t))
        t.consume("B", 0)
        self.assertIn(NAMES[0], self.active(t))
        t.consume("P", 0)
        self.assertNotIn(NAMES[0], self.active(t))
        for s in "BBPBBPB":
            t.consume(s, 0)
            self.assertNotIn(NAMES[0], self.active(t))
        for s in "PBBPB":
            t.consume(s, 0)
        self.assertIn(NAMES[0], self.active(t))

    def test_pat_initial_chain_never_signals(self):
        t = tracker("P")
        for _ in range(15):
            for s in "BBBP":
                t.consume(s, 0)
                self.assertNotIn(NAMES[0], self.active(t))
        for s in "BPBBPB":
            t.consume(s, 0)
        self.assertIn(NAMES[0], self.active(t))

    def test_single_pat(self):
        first = "PBPBBBPB"
        t = tracker(first)
        self.assertNotIn(NAMES[1], self.active(t))
        t.consume("P", 0)  # final singleton is confirmed: reference only
        self.assertNotIn(NAMES[1], self.active(t))
        for _ in range(20):
            for s in "BPPBBBBPP":
                t.consume(s, 0)
                self.assertNotIn(NAMES[1], self.active(t))
            t.consume("B", 0)
            self.assertIn(NAMES[1], self.active(t))
            t.consume("P", 0)
            self.assertNotIn(NAMES[1], self.active(t))
        for s in "BPBBBPB":
            t.consume(s, 0)
        self.assertIn(NAMES[1], self.active(t))
        t.consume("B", 0)  # not a singleton, no further hint
        self.assertNotIn(NAMES[1], self.active(t))
        t.consume("P", 0)
        for s in "BPBBBPBP":
            t.consume(s, 0)
            self.assertNotIn(NAMES[1], self.active(t))
        for s in "BPBBBPB":
            t.consume(s, 0)
        self.assertIn(NAMES[1], self.active(t))
        self.assertNotIn(NAMES[1], self.active(tracker("PBPBBPBPBPBBPBP")))

    def test_photo_1699_to_1729(self):
        # P at 1699; BB; PPP; B; PP; BBB; P; BB; P; B;
        # PPPP; BBBBBBBB; P; B at 1729.
        seq = "P" + "BB" + "PPP" + "B" + "PP" + "BBB" + "P" + "BB" + "P" + "B" + "PPPP" + "BBBBBBBB" + "P" + "B"
        self.assertEqual(len(seq), 31)
        t = tracker(seq[:-1])
        self.assertNotIn(NAMES[0], self.active(t))
        t.consume("B", 0)
        self.assertIn(NAMES[0], self.active(t))
        self.assertNotIn(NAMES[1], self.active(t))
        self.assertEqual(self.active(t), signals(t.runs, t.pattern_models))

    def test_player_turn(self):
        # User's exact 1755-1775 example, starting at the first single P.
        t = tracker("PBBBPPPBBP")
        self.assertNotIn(NAMES[2], self.active(t))  # 1764
        t.consume("B", 0)  # 1765 confirms the historical model
        self.assertNotIn(NAMES[2], self.active(t))
        for s in "BBPBBPPPB":
            t.consume(s, 0)
            self.assertNotIn(NAMES[2], self.active(t))
        t.consume("P", 0)  # 1775, signal for 1776
        self.assertIn(NAMES[2], self.active(t))
        for _ in range(20):
            for s in "BPBPPB":
                t.consume(s, 0)
                self.assertNotIn(NAMES[2], self.active(t))
            t.consume("P", 0)
            self.assertIn(NAMES[2], self.active(t))
        t.consume("P", 0)
        self.assertNotIn(NAMES[2], self.active(t))
        t.consume("B", 0)
        self.assertNotIn(NAMES[2], self.active(t))
        for s in "PBPPBPB":
            t.consume(s, 0)
            self.assertNotIn(NAMES[2], self.active(t))
        for s in "PBPPBP":
            t.consume(s, 0)
        self.assertIn(NAMES[2], self.active(t))

    def test_tie_no_advance_and_no_linkage(self):
        t=tracker("BBPBBPBPBBPB")
        before=t.preview()
        self.assertIn(NAMES[0],self.active(t))
        t.consume("T",0)
        self.assertEqual(before,t.preview())
        self.assertIn(NAMES[0],self.active(t))
        self.assertEqual(t.bets,0)
        self.assertEqual(t.tier,0)
    def test_settings(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(load(d),dict.fromkeys(NAMES,""))
            self.assertEqual(display((NAMES[0],),load(d)),NAMES[0])
            saved=save(d,{NAMES[0]:"100",NAMES[1]:"50",NAMES[2]:"80.5"})
            self.assertEqual(load(d),saved)
            self.assertEqual(display((NAMES[2],),saved),"闲转庄 80.5")
            self.assertEqual(display((),saved),"")
            with self.assertRaises(ValueError): save(d,{NAMES[0]:"-5"})
            self.assertEqual(load(d),saved)

if __name__=="__main__":unittest.main()
