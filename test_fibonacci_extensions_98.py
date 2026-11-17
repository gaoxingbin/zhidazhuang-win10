"""B98: extension landmarks beyond 1, 2, 3, 4, 5 for both wave systems.

Tests are visual-only; none affect stakes, wagers or accounting.
"""
import unittest
from types import SimpleNamespace

from fibonacci_extensions_98 import BASE_RATIOS, ratio_levels, nearest_two
from auto_wave_fib_96 import nearby_levels
from fibonacci_wave_92 import neighboring_levels, levels_for_wave
from boll_double60_90 import nearest_fib_levels


class TestFibonacciExtension98(unittest.TestCase):
    def test_add_one_point_three_eight_two(self):
        self.assertIn(1.382, BASE_RATIOS)
        self.assertEqual(neighboring_levels(1.382), (1.382, 1.618))
        self.assertEqual(neighboring_levels(1.383), (1.618, 1.786))

    def test_every_integer_unit_two_three_four_five_and_further(self):
        all_ratios = ratio_levels(5.25)
        for level in (1.272, 1.382, 1.618, 2., 2.272, 2.382,
                      2.618, 2.833, 3., 3.382, 3.618, 4., 4.236, 4.382, 4.618,
                      5., 5.236, 5.272, 5.382, 5.5, 5.618, 5.833, 6.):
            self.assertIn(level, all_ratios)

    def test_no_five_times_ceiling(self):
        self.assertEqual(neighboring_levels(5.4), (5.5, 5.618))
        self.assertEqual(neighboring_levels(7.1), (7.236, 7.272))
        self.assertEqual(neighboring_levels(11.5), (11.5, 11.618))
        self.assertIn(51.618, ratio_levels(50.618))

    def test_auto_minor_and_major_identical_extension_math(self):
        for opening, ending in ((100, 80), (80, 100)):
            span = opening - ending
            segment = (SimpleNamespace(price=opening), SimpleNamespace(price=ending))
            current = ending + span*5.4
            self.assertEqual([r for r, _ in nearby_levels(segment, current)],
                             [5.382, 5.5])
            self.assertIn(5.618, [r for r, _ in nearby_levels(segment, current, True)])
            self.assertGreater(max(r for r, _ in nearby_levels(segment, current, True)), 5)

    def test_manual_two_point_forward_levels(self):
        self.assertEqual(nearest_fib_levels(100, 80, 188), (5.5, 5.618))
        self.assertEqual(nearest_fib_levels(80, 100, -8), (5.5, 5.618))
        self.assertEqual(nearest_fib_levels(100, 80, 107.64), (1.382, 1.618))

    def test_three_click_wave_reaches_multiple_units(self):
        points = [[0, 100], [5, 80], [12, 184]]
        result = levels_for_wave(points, show_all=False)
        self.assertEqual([r for r, _ in result], [5.236, 5.272])
        all_levels = levels_for_wave(points, show_all=True)
        self.assertIn(5.618, [r for r, _ in all_levels])
        self.assertIn(6.0, [r for r, _ in all_levels])

    def test_historical_baseline_stays_unchanged(self):
        self.assertEqual(neighboring_levels(.382), (.382, .5))
        self.assertEqual(neighboring_levels(.4), (.5, .618))
        self.assertEqual(nearest_fib_levels(100,80,90),(.5,.618))
        self.assertEqual(nearest_two(.5), (.382,.5))
        self.assertEqual(nearest_two(5.4), (5.382,5.5))

    def test_extension_numeric_values_correct(self):
        result = levels_for_wave([[0,100],[5,80],[12,184]], show_all=True)
        values = dict(result)
        self.assertAlmostEqual(values[5.],180)
        self.assertAlmostEqual(values[5.618],192.36)


if __name__ == "__main__":
    unittest.main()
