"""Version 83: symmetric fusion strength, persistence and entry-candle timing."""
import sys
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))
from short_banker_region import fusion_strength
from strength_tracker import StrengthTracker
from stock_kline_engine import StockKLine

class FusionStrength83Tests(unittest.TestCase):
    def feed(self, tracker, hands):
        for hand in hands:
            tracker.consume(hand)

    def test_three_gates_and_mirrored_player(self):
        for recent, previous, expected in ((6, 4, 0), (6, 5, 0),
                                            (6, 6, 0), (7, 5, 1),
                                            (3, 5, -1), (4, 6, 0)):
            self.assertEqual(fusion_strength(recent, previous), expected)
        for recent in range(11):
            for previous in range(11):
                self.assertEqual(fusion_strength(recent, previous),
                                 -fusion_strength(10 - recent, 10 - previous))

    def test_mark_only_after_20_valid_hands_without_future_leak(self):
        tracker = StrengthTracker()
        first = "BBBBBPPPPP"
        second = "BBBBBBBPPP"
        self.feed(tracker, "T" + first + second[:-1])
        self.assertEqual((tracker.view()["signal"], len(tracker.markers)), (0, 19))
        tracker.consume("T")
        self.assertEqual(len(tracker.markers), 19)
        tracker.consume(second[-1])
        self.assertEqual(tracker.view()["signal"], 1)
        self.assertEqual(tracker.markers[-1], 1)
        self.assertEqual(sum(bool(m) for m in tracker.markers), 1)

    def test_hold_11_and_10_then_exit_at_9_banker(self):
        tracker = StrengthTracker()
        self.feed(tracker, "BBBBBPPPPP" + "BBBBBBBPPP")
        self.assertEqual(tracker.view()["signal"], 1)
        self.feed(tracker, "BBBBPPPPPP")
        self.assertEqual((tracker.view()["total"], tracker.view()["signal"]), (11, 1))
        tracker.consume("P")
        self.assertEqual((tracker.view()["total"], tracker.view()["signal"]), (10, 1))
        tracker.consume("P")
        self.assertEqual((tracker.view()["total"], tracker.view()["signal"]), (9, 0))
        self.assertEqual(tracker.markers[-1], 0)

    def test_player_hysteresis_mirrors_banker(self):
        tracker = StrengthTracker()
        self.feed(tracker, "PPPPPBBBBB" + "PPPPPPPBBB")
        self.assertEqual(tracker.view()["signal"], -1)
        self.feed(tracker, "PPPPBBBBBB")
        self.assertEqual((tracker.view()["total"], tracker.view()["signal"]), (9, -1))
        tracker.consume("B")
        self.assertEqual((tracker.view()["total"], tracker.view()["signal"]), (10, -1))
        tracker.consume("B")
        self.assertEqual((tracker.view()["total"], tracker.view()["signal"]), (11, 0))

    def test_stock_kline_marker_matches_global_entry(self):
        chart = StockKLine()
        chart.extend("BBBBBPPPPP" + "BBBBBBBPPP")
        self.assertEqual(len(chart.strength.markers), chart.count)
        self.assertEqual(chart.strength.markers[-1], 1)
        self.assertEqual(chart.strength.view()["signal"], 1)

    def test_region_statistic_retained(self):
        tracker = StrengthTracker()
        self.feed(tracker, "BPBPP")
        self.assertEqual((tracker.view()["short_banker_region"]["banker"],
                          tracker.view()["short_banker_region"]["player"]), (2, 3))

if __name__ == "__main__":
    unittest.main()
