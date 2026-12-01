import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entry_sound_210 import EntryChime


class EntryChimeTests(unittest.TestCase):
    def test_rings_once_per_new_hand_with_a_buy_point(self):
        c = EntryChime()
        self.assertFalse(c.should_ring(10, '三珠路买庄 50', ''))   # start-up
        self.assertFalse(c.should_ring(11, '', ''))               # no buy point
        self.assertTrue(c.should_ring(12, '三珠路买庄 50', ''))
        self.assertFalse(c.should_ring(12, '三珠路买庄 60', ''))   # same hand, stake typed
        self.assertTrue(c.should_ring(13, '', '三穿八买闲'))
        self.assertFalse(c.should_ring(12, '三珠路买庄 50', ''))   # undo / edit
        self.assertTrue(c.should_ring(14, '打不同', ''))


if __name__ == '__main__':
    unittest.main()
