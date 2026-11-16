"""Version 85: entry-only single hand, between-success intervals and three-hand trials."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))
from strength_statistics import StrengthStatistics
from strength_tracker import StrengthTracker


class StrengthStatistics85Tests(unittest.TestCase):
    def test_one_entry_one_next_hand_only_even_if_signal_stays_on(self):
        tracker = StrengthTracker()
        for symbol in "BBBBBPPPPPBBBBBBBPPP":
            tracker.consume(symbol)
        self.assertEqual(tracker.view()["signal"], 1)
        self.assertEqual(tracker.view()["cycles"][1]["right"], 0)
        tracker.consume("T")
        self.assertEqual(tracker.view()["cycles"][1]["right"], 0)
        tracker.consume("B")
        self.assertEqual(tracker.view()["cycles"][1]["right"], 1)
        for _ in range(4):
            tracker.consume("B")
        self.assertEqual(tracker.view()["cycles"][1]["right"], 1)

    def test_first_success_anchor_and_subsequent_wrong_count_and_gap(self):
        stats = StrengthStatistics()
        stats.signal(1, 1)
        stats.consume(1, 2)  # success establishes the first anchor
        self.assertEqual(stats.view(2)[1]["records"], [])
        stats.signal(1, 5)
        stats.consume(-1, 6)
        stats.signal(1, 8)
        stats.consume(-1, 9)
        self.assertEqual(stats.view(10)[1]["pending"], 2)
        self.assertEqual(stats.view(10)[1]["live"], 8)
        stats.signal(1, 11)
        stats.consume(1, 12)
        record = stats.view(12)[1]["records"]
        self.assertEqual(record, [(2, 12, 2, 10)])
        self.assertEqual(stats.view(12)[1]["histogram"][2], 1)
        self.assertEqual(stats.view(12)[1]["gap_hist"][10], 1)
        self.assertEqual((stats.view(12)[1]["right"], stats.view(12)[1]["wrong"]), (2, 2))

    def test_mirrored_player_independent_and_no_future_data(self):
        stats = StrengthStatistics()
        stats.signal(-1, 20)
        self.assertEqual(stats.view(20)[-1]["right"], 0)
        stats.consume(-1, 21)
        self.assertEqual(stats.view(21)[-1]["right"], 1)
        self.assertEqual(stats.view(21)[1]["right"], 0)
        stats.signal(-1, 30)
        stats.consume(1, 31)
        self.assertEqual(stats.view(31)[-1]["pending"], 1)

    def test_three_following_hands_and_banker_commission(self):
        stats = StrengthStatistics()
        stats.signal(1, 1)
        stats.consume(1, 2)
        stats.consume(-1, 3)
        self.assertEqual(stats.view(3)[1]["triple"]["completed"], 0)
        stats.consume(1, 4)
        report = stats.view(4)[1]["triple"]
        self.assertEqual(report["completed"], 1)
        self.assertEqual(report["histogram"][2], 1)
        self.assertAlmostEqual(report["net"], 0.9)
        self.assertEqual(stats.view(4)[1]["right"], 1)

    def test_losing_streak_and_max_drawdown(self):
        stats = StrengthStatistics()
        for start in (1, 10):
            stats.signal(-1, start)
            for hand in range(start + 1, start + 4):
                stats.consume(1, hand)
        triple = stats.view(15)[-1]["triple"]
        self.assertEqual(triple["completed"], 2)
        self.assertEqual(triple["histogram"][0], 2)
        self.assertEqual(triple["max_loss_run"], 2)
        self.assertAlmostEqual(triple["net"], -6.0)
        self.assertAlmostEqual(triple["max_drawdown"], 6.0)

    def test_tie_and_direction_switch_do_not_double_count(self):
        tracker = StrengthTracker()
        for symbol in "PPPPPBBBBBPPPPPPPBBB":
            tracker.consume(symbol)
        self.assertEqual(tracker.view()["signal"], -1)
        tracker.consume("T")
        self.assertEqual(tracker.view()["cycles"][-1]["right"], 0)
        tracker.consume("P")
        self.assertEqual(tracker.view()["cycles"][-1]["right"], 1)


if __name__ == "__main__":
    unittest.main()
