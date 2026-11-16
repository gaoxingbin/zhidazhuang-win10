import unittest
from baccarat_long_indicators import RollingLongIndicators

class LSI60Tests(unittest.TestCase):
    def test_60_banker_entry_and_exit(self):
        x = RollingLongIndicators()
        for c in "B"*34+"P"*26: x.append(c)
        self.assertEqual(x.lsi60_states[-1], 1)
        self.assertEqual(x.lsi_states[-1], 0)
        for c in "P"*3: x.append(c)
        self.assertEqual(x.lsi60_states[-1], 1)
        for c in "P"*3: x.append(c)
        self.assertEqual(x.lsi60_states[-1], 0)
    def test_60_player_entry_and_exit(self):
        x = RollingLongIndicators()
        for c in "P"*33+"B"*27: x.append(c)
        self.assertEqual(x.lsi60_states[-1], -1)
        for c in "B"*3: x.append(c)
        self.assertEqual(x.lsi60_states[-1], -1)
        for c in "B"*3: x.append(c)
        self.assertEqual(x.lsi60_states[-1], 0)
    def test_short_history(self):
        x=RollingLongIndicators()
        for c in "B"*59: x.append(c)
        self.assertEqual(x.lsi60_states[-1],0)
        self.assertNotEqual(x.lsi60[-1],x.lsi60[-1])

if __name__ == "__main__": unittest.main()
