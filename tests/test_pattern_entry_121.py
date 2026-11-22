import tempfile
import unittest
from pattern_entry_121 import NAMES, signals, display, load, save
from four_entry_120 import FourEntryTracker

def tracker(seq):
    t=FourEntryTracker()
    for s in seq:t.consume(s,0)
    return t

class Pattern121Tests(unittest.TestCase):
    def test_pat(self):
        for seq in ("BBPBBPBBPB","BBBPPBBPPPPBBBBPPB"):
            t=tracker(seq)
            self.assertIn(NAMES[0],signals(t.runs))
            for result in ("B","P"):
                s=tracker(seq+result)
                self.assertNotIn(NAMES[0],signals(s.runs))
        self.assertNotIn(NAMES[0],signals(tracker("BBPBBPBPB").runs))
    def test_single_pat(self):
        for seq in ("PBPBBBPB","PPBPPBBBBPPB"):
            self.assertIn(NAMES[1],signals(tracker(seq).runs))
            self.assertNotIn(NAMES[1],signals(tracker(seq+"B").runs))
            self.assertNotIn(NAMES[1],signals(tracker(seq+"P").runs))
        self.assertNotIn(NAMES[1],signals(tracker("PBPBBPB").runs))
    def test_player_turn(self):
        for seq in ("BBPBBPPBP","BBPBBBPPPBBBP"):
            t=tracker(seq)
            self.assertIn(NAMES[2],signals(t.runs))
            self.assertNotIn(NAMES[2],signals(tracker(seq+"B").runs))
            self.assertNotIn(NAMES[2],signals(tracker(seq+"P").runs))
        self.assertNotIn(NAMES[2],signals(tracker("BBPPBBPPBP").runs))
        self.assertNotIn(NAMES[2],signals(tracker("BBPBBPBP").runs))
    def test_tie_no_advance_and_no_linkage(self):
        t=tracker("BBPBBPBBPB")
        before=t.preview()
        self.assertIn(NAMES[0],signals(t.runs))
        t.consume("T",0)
        self.assertEqual(before,t.preview())
        self.assertIn(NAMES[0],signals(t.runs))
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
