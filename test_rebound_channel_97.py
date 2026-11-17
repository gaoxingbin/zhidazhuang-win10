"""Regression tests for the v97 historic deviation/rebound module."""
import math
import unittest
from rebound_channel_97 import ReboundChannel, clustered_levels, nearest_four


class ReboundChannel97Tests(unittest.TestCase):
    def test_ten_hand_channel_is_not_old_twenty_hand_boll(self):
        ch = ReboundChannel()
        for close in range(1, 11):
            ch.append(close)
        self.assertTrue(math.isnan(ch.middle[8]))
        self.assertAlmostEqual(ch.middle[9], 5.5)
        self.assertAlmostEqual(ch.upper[9], 5.5 + 2*math.sqrt(8.25))
        self.assertAlmostEqual(ch.lower[9], 5.5 - 2*math.sqrt(8.25))
        self.assertAlmostEqual(ch.z[9], 4.5/math.sqrt(8.25))

    def test_local_low_requires_three_future_completed_hands(self):
        ch = ReboundChannel()
        for close in [-1, -2, -3, -4, -3, -2]:
            ch.append(close)
        self.assertEqual(ch._events["support"], [])
        ch.append(-1)
        self.assertEqual(ch._events["support"], [(6, -4)])
        self.assertEqual(ch.levels_at(5)["support"], [])
        self.assertEqual(ch._counts_at("support", 5), {})

    def test_local_high_delayed_and_past_only(self):
        ch = ReboundChannel()
        for close in [1, 2, 3, 4, 3, 2, 1]:
            ch.append(close)
        self.assertEqual(ch._events["resistance"], [(6, 4)])
        self.assertEqual(ch._counts_at("resistance", 5), {})

    def test_selects_two_nearest_on_each_side(self):
        four = nearest_four({-5:2, -3:4, -1:1}, {1:3, 3:1, 5:2}, 0, merge=0)
        self.assertEqual(four["support"], [(-1.0,1),(-3.0,4)])
        self.assertEqual(four["resistance"], [(1.0,3),(3.0,1)])

    def test_cluster_does_not_chain_far_apart_levels(self):
        self.assertEqual(clustered_levels({1:1,2:1,3:1}), [(1.5,2),(3.0,1)])

    def test_missing_levels_remain_missing(self):
        self.assertEqual(nearest_four({}, {2:1}, 0)["support"], [])
        self.assertEqual(len(nearest_four({}, {2:1}, 0)["resistance"]), 1)

    def test_density_only_as_of_selected_history(self):
        ch = ReboundChannel()
        for c in [1,0,1,0,1,2,2,2,2]:
            ch.append(c)
        self.assertEqual(ch.density_at(4), (1, 3))
        self.assertEqual(ch.density_at(8), (2, 4))


if __name__ == "__main__":
    unittest.main()
