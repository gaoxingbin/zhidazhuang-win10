import math
import unittest

from baccarat_long_indicators import (RollingLongIndicators, chop20_from_symbols,
                                     chop_color, chop_label)


class TestV88LongIndicators(unittest.TestCase):
    def test_chop_exact_streak_and_zigzag(self):
        self.assertAlmostEqual(chop20_from_symbols("B" * 20), 0)
        self.assertAlmostEqual(chop20_from_symbols("BP" * 10), 100)
        self.assertTrue(math.isnan(chop20_from_symbols("B" * 19)))
        self.assertAlmostEqual(chop20_from_symbols("P"*20), 0)

    def test_chop_same_20_independent_of_old_history(self):
        outcomes = "BBPPBPBBPBPPBPBPPBBP"
        self.assertAlmostEqual(chop20_from_symbols(outcomes),
                               chop20_from_symbols("BPPBP"*30 + outcomes))

    def test_chop_color_agrees_with_status(self):
        for v, c, label in [(29.9, "#ef4444", "集中"), (30, "#eab308", "一般"),
                            (45, "#eab308", "一般"), (45.1, "#22c55e", "曲折")]:
            self.assertEqual(chop_color(v), c)
            self.assertEqual(chop_label(v), label)

    def test_lsi_rolling_banker_entry_and_exit(self):
        model = RollingLongIndicators()
        model.append("B")
        self.assertTrue(math.isnan(model.latest_lsi))
        for _ in range(66):
            model.append("B")
        for _ in range(53):
            model.append("P")
        self.assertEqual(len(model.lsi), 120)
        self.assertEqual(model.state, 1)
        self.assertAlmostEqual(model.latest_lsi, 100 * 14 / 120)
        # As old B outcomes leave the 120-hand window, bias exits at 62 B.
        for _ in range(5):
            model.append("P")
        self.assertEqual(model.state, 0)
        self.assertEqual(model.lsi_states[-1], 0)

    def test_lsi_player_entry_and_exit(self):
        model = RollingLongIndicators()
        for symbol in "P"*66 + "B"*54:
            model.append(symbol)
        self.assertEqual(model.state, -1)
        for _ in range(5):
            model.append("B")
        self.assertEqual(model.state, 0)
        self.assertEqual(len(model.chop), 125)

    def test_chunked_and_replay_match(self):
        outcomes = "BBPPBPBPPB" * 30
        full, split = RollingLongIndicators(), RollingLongIndicators()
        for v in outcomes:
            full.append(v)
        for v in outcomes[:133]:
            split.append(v)
        for v in outcomes[133:]:
            split.append(v)
        self.assertEqual(list(full.lsi_states), list(split.lsi_states))
        for a, b in zip(full.lsi, split.lsi):
            if math.isnan(a):
                self.assertTrue(math.isnan(b))
            else:
                self.assertAlmostEqual(a, b)
        for a, b in zip(full.chop, split.chop):
            if math.isnan(a):
                self.assertTrue(math.isnan(b))
            else:
                self.assertAlmostEqual(a, b)


if __name__ == "__main__":
    unittest.main()
