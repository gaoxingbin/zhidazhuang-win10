"""B135 %B sideways exit is a non-betting, immutable completed-bar signal."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))

from boll_direction_135 import direction_start, percent_b
from stock_kline_engine import StockKLine


class TestBollDirection135(unittest.TestCase):
    def test_standard_percent_b(self):
        self.assertAlmostEqual(percent_b(5, 0, 10), .5)
        self.assertAlmostEqual(percent_b(7.5, 0, 10), .75)
        self.assertAlmostEqual(percent_b(2.5, 0, 10), .25)

    def test_historical_sideways_only_and_strict_exit(self):
        prior = [.4, .5, .6, .55, .45]
        self.assertEqual(direction_start(prior, .751, 5), 1)
        self.assertEqual(direction_start(prior, .249, 5), -1)
        self.assertEqual(direction_start(prior, .75, 5), 0)
        self.assertEqual(direction_start(prior, .25, 5), 0)
        self.assertEqual(direction_start([.7, .5, .6], .8, 3), 1)
        self.assertEqual(direction_start([.8, .5, .6], .8, 3), 0)
        self.assertEqual(direction_start([.4, .5, .6], .8, 4), 0)
        with self.assertRaises(ValueError):
            direction_start(prior, .8, 7)

    def test_five_versus_three_and_four_have_independent_filters(self):
        # Four sideways bars, then the fifth is outside. Three/four signal,
        # five does not. The crossed direction depends only on percent B.
        prev = [.50, .55, .45, .60]
        self.assertEqual(direction_start(prev, .80, 3), 1)
        self.assertEqual(direction_start(prev, .80, 4), 1)
        self.assertEqual(direction_start(prev, .80, 5), 0)
        self.assertEqual(direction_start(prev, .20, 3), -1)

    def test_append_does_not_change_past_signals_or_other_indicators(self):
        seq = "BP" * 70 + "BBPPPBB" + "BP" * 80
        model = StockKLine()
        model.extend(seq[:110])
        frozen = {n: list(m) for n, m in model.boll_direction_signals.items()}
        existing = list(model.confluence_markers)
        model.extend(seq[110:])
        for n in (3, 4, 5):
            self.assertEqual(len(model.boll_direction_signals[n]), model.count)
            self.assertEqual(list(model.boll_direction_signals[n][:110]), frozen[n])
        self.assertEqual(list(model.confluence_markers[:110]), existing)
        replay = StockKLine()
        replay.extend(seq)
        for n in (3, 4, 5):
            self.assertEqual(list(model.boll_direction_signals[n]), list(replay.boll_direction_signals[n]))


if __name__ == "__main__":
    unittest.main()
