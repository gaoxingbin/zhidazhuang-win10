"""Regression checks for B-95 visual-only LSI 60/120 switch."""
import math
import unittest
from baccarat_long_indicators import RollingLongIndicators

class TestLSI95(unittest.TestCase):
    def feed(self, sequence):
        obj = RollingLongIndicators()
        for side in sequence:
            obj.append(side)
        return obj

    def test_ties_do_not_enter_indicator(self):
        with self.assertRaises(ValueError):
            self.feed("BPT")

    def test_warmup_and_alignment(self):
        m = self.feed("B" * 59)
        self.assertEqual(len(m.lsi60), 59)
        self.assertEqual(len(m.lsi), 59)
        self.assertTrue(math.isnan(m.lsi60[-1]))
        self.assertTrue(math.isnan(m.lsi[-1]))
        m.append("B")
        self.assertEqual(m.lsi60_states[-1], 1)
        self.assertTrue(math.isnan(m.lsi[-1]))
        for _ in range(60):
            m.append("B")
        self.assertEqual(len(m.lsi), 120)
        self.assertEqual(m.lsi_states[-1], 1)

    def test_60_banker_entry_exit(self):
        m = self.feed("P" * 26 + "B" * 34)
        self.assertEqual(m.lsi60_states[-1], 1)
        for _ in range(3):
            m.append("P")
        self.assertEqual(m.lsi60_states[-1], 0)  # 31 B remains

    def test_60_player_entry_exit(self):
        m = self.feed("B" * 27 + "P" * 33)
        self.assertEqual(m.lsi60_states[-1], -1)
        for _ in range(3):
            m.append("B")
        self.assertEqual(m.lsi60_states[-1], 0)  # 30 P remains

    def test_120_unchanged_thresholds(self):
        m = self.feed("P" * 53 + "B" * 67)
        self.assertEqual(m.lsi_states[-1], 1)
        for _ in range(5):
            m.append("P")
        self.assertEqual(m.lsi_states[-1], 0)

    def test_history_is_immutable_on_append(self):
        m = self.feed("B" * 120)
        old = list(m.lsi60_states), list(m.lsi_states)
        m.append("P")
        self.assertEqual(list(m.lsi60_states)[:-1], old[0])
        self.assertEqual(list(m.lsi_states)[:-1], old[1])

if __name__ == "__main__":
    unittest.main()
