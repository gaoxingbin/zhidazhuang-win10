import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "core"))
from short_banker_region import ShortBankerRegion
from strength_tracker import StrengthTracker


class RegionTests(unittest.TestCase):
    def feed(self, tracker, results):
        for result in results:
            tracker.consume(result)

    def test_only_confirmed_short_runs_count(self):
        tracker = ShortBankerRegion()
        self.feed(tracker, "PPBPPPB BPPPBBBTPPPBB".replace(" ", ""))
        self.assertEqual((tracker.banker, tracker.player), (3, 6))
        self.feed(tracker, "TPP")
        self.assertEqual((tracker.banker, tracker.player), (5, 8))

    def test_rolling_strength_and_reset(self):
        for first, second, expected in [
            ("BPPBPPBBPP", "BBPBBPBBPP", 1),
            ("BBPBBPBBPP", "BPPBPPBBPP", -1),
            ("BBPBBPBBPP", "BBPBBPBBPP", 0),
        ]:
            with self.subTest(expected=expected):
                tracker = StrengthTracker()
                self.feed(tracker, first + second[:-1])
                self.assertEqual(tracker.view()["short_banker_region"]["signal"], 0)
                self.feed(tracker, second[-1])
                state = tracker.view()["short_banker_region"]
                self.assertEqual(state["signal"], expected)
                self.feed(tracker, "BBBPPP")
                ended = tracker.view()["short_banker_region"]
                self.assertEqual((ended["banker"], ended["player"]), (state["banker"], state["player"]))
                self.assertEqual((ended["hands"], ended["signal"]), (0, 0))
