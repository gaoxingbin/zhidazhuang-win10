"""B176: independent reference oracle; no settlement or other pattern changes.

The oracle sees only completed B/P groups and ignores ties. The current
unfinished singleton is not counted as part of the historical reference.
"""
import itertools
import random
import re
import unittest
from four_entry_120 import FourEntryTracker
from dual_caption_173 import bank_signals
from entry_details_174 import detail_rows


def expected(road):
    road = road.replace("T", "")
    if not road.endswith("B") or road.endswith("BB"):
        return set()
    prior = [len(m.group()) for m in re.finditer("B+", road)][:-1]
    shape = "".join("S" if n == 1 else "M" for n in prior)
    return {name for name, pattern in (
        ("打不同", r"SM+S$"), ("二加一", r"SSM+SS$"))
        if re.search(pattern, shape)}


class EntryReference176(unittest.TestCase):
    def check_road(self, road):
        t = FourEntryTracker()
        prefix = ""
        for s in road:
            prefix += s
            state = t.consume(s, 0, bet_source="")
            observed = set(state["models"]) & {"打不同", "二加一"}
            self.assertEqual(observed, expected(prefix), prefix)
            self.assertEqual(t.bets, 0)
            self.assertEqual(t.tier, 0)
        return t

    def test_original_examples_and_exact_timing(self):
        for road, name in (
            ("PPBPPBBPPBPB", "打不同"),
            ("PPBPBPPBBPPBPBPPB", "二加一"),
            ("PBBBPPPBPBBBPBBBPPBPB", "打不同"),
            ("PBPB PBB PBBB PBPBPB".replace(" ", ""), "二加一"),
        ):
            t = self.check_road(road)
            self.assertIn(name, t.modes())
            self.assertNotIn(name, t.consume("B", 0)["models"])

    def test_long_reference_and_gap_tie_boundaries(self):
        road = "PBPB" + ("PPBB" * 30) + "PPPBPBPB"
        t = self.check_road(road)
        self.assertIn("二加一", t.modes())
        before = t.preview()
        self.assertEqual(t.consume("T", 0), before)
        self.assertNotIn("二加一", t.consume("P", 0)["models"])
        self.assertNotIn("二加一", t.consume("B", 0)["models"])

    def test_exhaustive_short_completed_groups(self):
        for k in range(7):
            for groups in itertools.product((1, 2, 3), repeat=k):
                self.check_road("P" + "".join("B"*n + "P" for n in groups) + "B")

    def test_random_replay_and_all_active_names_visible(self):
        rng = random.Random(176)
        for _ in range(20):
            road = "".join(rng.choices("BP", k=180))
            self.check_road(road)
        t = self.check_road("PBPBPBBPBBPBPBPB")
        state = t.preview()
        names = bank_signals(state, {}, True, None)
        self.assertIn("二加一", names)
        self.assertIn(("庄", "二加一"), detail_rows(state, {"name":"拍拍连"}, names, ()))
        self.assertNotIn("二加一", bank_signals(state, {"二加一":False}, True, None))


if __name__ == "__main__":
    unittest.main()
