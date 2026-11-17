"""Regression checks for v96 auto wave/Fibonacci overlays."""
import unittest
from auto_wave_fib_96 import ZigZag, nearby_levels


def track(sequence, reversal=5):
    detector = ZigZag(reversal)
    cumulative = 0
    for index, side in enumerate(sequence):
        cumulative += 1 if side == "B" else -1
        detector.append(cumulative, index)
    return detector


class TestAutoWave96(unittest.TestCase):
    def test_initial_wave_and_past_only(self):
        detector = track("B" * 8 + "P" * 5)
        segment = detector.segment_at(12)
        self.assertEqual((segment[0].price, segment[1].price), (0, 8))
        self.assertIsNone(detector.segment_at(7))
        self.assertEqual(segment[1].confirmed_at, 12)

    def test_alternation_not_new_pivot(self):
        detector = track("B"*10 + "P"*5 + "BP"*60)
        self.assertEqual(len(detector.pivots), 2)
        self.assertEqual(detector.pivots[-1].price, 10)

    def test_confirm_low_only_after_five_up(self):
        detector = track("B"*10 + "P"*9 + "B"*4)
        self.assertEqual(detector.pivots[-1].kind, "high")
        detector.append(6, 23)
        self.assertEqual(detector.pivots[-1].kind, "low")
        self.assertEqual(detector.pivots[-1].price, 1)
        self.assertEqual(detector.pivots[-1].confirmed_at, 23)
        self.assertEqual(detector.segment_at(22)[-1].kind, "high")

    def test_dynamic_fibonacci_brackets(self):
        segment = track("B"*10 + "P"*5).segment_at(14)
        self.assertEqual([r for r, _ in nearby_levels(segment, 5)], [.5, .618])
        self.assertEqual([r for r, _ in nearby_levels(segment, 4.5)], [.5, .618])
        self.assertEqual([r for r, _ in nearby_levels(segment, 6)], [.382, .5])
        self.assertEqual(len(nearby_levels(segment, 6, True)), 13)

    def test_minor_and_major_are_separate(self):
        sequence = "B"*10 + "P"*3 + "B"*3
        self.assertEqual(len(track(sequence, 5).pivots), 1)
        self.assertGreater(len(track(sequence, 3).pivots), 1)

    def test_no_false_turns_during_chop(self):
        self.assertEqual(len(track("BP"*100).pivots), 0)


if __name__ == "__main__":
    unittest.main()
