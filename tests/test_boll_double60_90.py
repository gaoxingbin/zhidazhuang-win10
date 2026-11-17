"""v90 non-betting historical arrow logic and dynamic Fibonacci line selection."""
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))

from boll_double60_90 import nearest_fib_levels, next_marker
from stock_kline_engine import StockKLine


class TestBollDouble6090(unittest.TestCase):
    def test_two_sides_and_no_repeated_markers_in_continuous_trend(self):
        for sequence, expected in (("B" * 80, 1), ("P" * 80, -1)):
            model = StockKLine()
            model.extend(sequence)
            arrows = list(model.confluence_markers)
            self.assertEqual(len(arrows), 80)
            self.assertEqual(sum(m == expected for m in arrows), 1)
            self.assertEqual(sum(m == -expected for m in arrows), 0)
            self.assertGreaterEqual(arrows.index(expected), 23)
            self.assertEqual(model.strength.double_signal, expected)
            self.assertEqual(model.count, 80)

    def test_no_future_data_and_consistent_chunked_replay(self):
        seq = ("B" * 26 + "P" * 18 + "BP" * 18
               + "P" * 29 + "B" * 25 + "BP" * 30)
        model = StockKLine()
        for symbol in seq[:99]:
            model.append(symbol)
        frozen = list(model.confluence_markers)
        model.extend(seq[99:])
        self.assertEqual(list(model.confluence_markers[:99]), frozen)
        replay = StockKLine()
        replay.extend(seq)
        self.assertEqual(list(replay.confluence_markers),
                         list(model.confluence_markers))

    def test_reversal_looks_back_only_and_requires_opposite_double60(self):
        # Controlled previous upper-walk, followed by two inside-band P candles.
        fake = SimpleNamespace(
            count=25, closes=list(range(25)), bb_mid=[10.0] * 25,
            bb_upper=[50.0] * 25, bb_lower=[-50.0] * 25,
            highs=list(range(25)), lows=list(range(25)),
            results=bytearray(b"B" * 23 + b"PP"),
            strength=SimpleNamespace(double_signal=-1))
        fake.closes[-2:] = [22, 21]
        self.assertEqual(next_marker(fake, last_upper=22, last_lower=-1, active=0)[0], -1)
        self.assertEqual(next_marker(fake, last_upper=22, last_lower=-1, active=-1)[0], 0)
        fake.strength.double_signal = 1
        self.assertEqual(next_marker(fake, last_upper=22, last_lower=-1, active=0)[0], 0)
        # Reverse it: previous lower walk followed by two inside-band B.
        fake.results = bytearray(b"P" * 23 + b"BB")
        fake.strength.double_signal = 1
        fake.closes[-3:] = [20, 21, 22]
        self.assertEqual(next_marker(fake, last_upper=-1, last_lower=22, active=0)[0], 1)

    def test_fibonacci_one_or_two_nearest_only_and_bidirectional(self):
        tests = ((30, (0.382, 0.5)), (38.2, (0.382, 0.5)),
                 (40, (0.5, 0.618)), (50, (0.5, 0.618)),
                 (51, (0.618, 0.786)), (70, (0.786, 0.833)),
                 (190, (2.0, 2.236)))  # B98: continue beyond prior 1.618 ceiling
        for price, expected in tests:
            self.assertEqual(nearest_fib_levels(100, 0, price), expected)
            self.assertEqual(nearest_fib_levels(0, 100, 100-price), expected)
        self.assertEqual(nearest_fib_levels(25, 25, 25), ())


if __name__ == "__main__":
    unittest.main()
