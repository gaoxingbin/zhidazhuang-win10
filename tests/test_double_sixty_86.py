"""Regression tests: 86 double-60 visible, 85 fusion independent and amber warning."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))
from short_banker_region import double_sixty_strength, fusion_strength
from strength_tracker import StrengthTracker
from strength_statistics import StrengthStatistics
from strength_panel import fusion_watch_messages


class DoubleSixty86Tests(unittest.TestCase):
    def test_two_gate_entry_mirrors_banker_and_player(self):
        self.assertEqual(double_sixty_strength(6, 6), 1)
        self.assertEqual(double_sixty_strength(4, 4), -1)
        self.assertEqual(double_sixty_strength(6, 5), 1)
        self.assertEqual(double_sixty_strength(4, 5), -1)
        self.assertEqual(double_sixty_strength(6, 4), 0)
        self.assertEqual(double_sixty_strength(4, 6), 0)
        self.assertEqual(fusion_strength(6, 5), 0)
        self.assertEqual(fusion_strength(4, 5), 0)
        self.assertEqual(double_sixty_strength(5, 7), 0)
        self.assertEqual(fusion_strength(6, 6), 0)
        for current in range(11):
            for previous in range(11):
                self.assertEqual(double_sixty_strength(current, previous),
                    -double_sixty_strength(10-current, 10-previous))

    def test_primary_double_signal_without_fusion_signal(self):
        tracker = StrengthTracker()
        for symbol in "BBBBBBPPPPBBBBBBPPPP":
            tracker.consume(symbol)
        state = tracker.view()
        self.assertEqual(state["double_signal"], 1)
        self.assertEqual(state["fusion_signal"], 0)
        self.assertEqual(state["double_markers"][-1], 1)
        self.assertEqual(state["markers"][-1], 0)
        self.assertEqual(state["double_cycles"][1]["right"], 0)
        tracker.consume("T")
        self.assertEqual(tracker.view()["double_cycles"][1]["right"], 0)
        tracker.consume("B")
        self.assertEqual(tracker.view()["double_cycles"][1]["right"], 1)
        self.assertEqual(tracker.view()["fusion_cycles"][1]["right"], 0)

    def test_fusion_still_enters_with_original_third_gate(self):
        tracker = StrengthTracker()
        for symbol in "BBBBBPPPPPBBBBBBBPPP":
            tracker.consume(symbol)
        state = tracker.view()
        self.assertEqual(state["double_signal"], 1)
        self.assertEqual(state["fusion_signal"], 1)
        self.assertEqual(state["double_markers"][-1], 1)
        self.assertEqual(state["markers"][-1], 1)
        self.assertEqual(state["fusion_new_signal"], 1)
        self.assertIsNot(state["double_cycles"][1], state["fusion_cycles"][1])

    def test_both_models_still_track_when_main_mode_not_switched(self):
        tracker = StrengthTracker()
        for symbol in "BBBBBPPPPPBBBBBBBPPPBBPPPPBBPP":
            tracker.consume(symbol)
        view = tracker.view()
        self.assertIn("double_cycles", view)
        self.assertIn("fusion_cycles", view)
        self.assertIsNot(tracker.statistics, tracker.double_statistics)

    def test_five_wrong_85_only_warns_relevant_side_and_resets_on_win(self):
        stats = StrengthStatistics()
        for trial in range(5):
            entry = 2 * trial + 1
            stats.signal(1, entry)
            stats.consume(-1, entry + 1)
        data = {1: stats.view(10)[1], -1: stats.view(10)[-1]}
        messages = fusion_watch_messages({"cycles":data, "fusion_new_signal":0})
        self.assertEqual(len(messages), 1)
        self.assertIn("庄强连错5次", messages[0])
        self.assertNotIn("85", messages[0])
        self.assertNotIn("闲强", messages[0])
        messages = fusion_watch_messages({"cycles":data, "fusion_new_signal":1})
        self.assertIn("新信号已出现", messages[0])
        stats.signal(1, 11)
        stats.consume(1, 12)
        self.assertEqual(stats.view(12)[1]["consecutive_wrong"], 0)
        self.assertEqual(fusion_watch_messages(
            {"cycles":stats.view(12), "fusion_new_signal":0}), [])

    def test_banker_and_player_streaks_are_separate(self):
        stats = StrengthStatistics()
        stats.signal(-1, 1)
        stats.consume(1, 2)
        stats.signal(1, 3)
        stats.consume(-1, 4)
        self.assertEqual(stats.view(4)[-1]["consecutive_wrong"], 1)
        self.assertEqual(stats.view(4)[1]["consecutive_wrong"], 1)


if __name__ == "__main__":
    unittest.main()
