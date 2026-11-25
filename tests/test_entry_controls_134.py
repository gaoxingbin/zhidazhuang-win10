"""B134: independent per-model toggles and read-only 拍拍连 success labels."""
import tempfile
import unittest

from eight_entry_133 import EIGHT_NAMES, choose_eight_entry
from entry_switches_134 import defaults, load, save
from four_entry_120 import FourEntryTracker


def tracker(road):
    t = FourEntryTracker(("40", "80", "160"))
    for side in road:
        t.consume(side, 0, bet_source="")
    return t


class B134Controls(unittest.TestCase):
    def test_names_and_default_all_on(self):
        self.assertEqual(EIGHT_NAMES, (
            "三珠路", "单跳", "打不同", "二加一",
            "拍拍连", "单拍连", "闲转庄", "全盘三珠路"))
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(load(folder), defaults())
            self.assertTrue(all(load(folder)[name] for name in EIGHT_NAMES))
            self.assertFalse(load(folder)['布林线买点'])
            self.assertTrue(load(folder)['突破打单跳'])
            self.assertTrue(load(folder)['两庄打闲'])

    def test_individual_switch_persists_and_does_not_change_recognizers(self):
        road = tracker("PPBPBP")
        before = road.preview()
        self.assertIn("三珠路", before["models"])
        amounts = {"拍拍连": "200", "单拍连": "20", "闲转庄": "10"}
        all_on = defaults()
        preferred = choose_eight_entry(before, amounts, "1000", all_on)
        self.assertEqual(preferred["name"], "全盘三珠路")
        with tempfile.TemporaryDirectory() as folder:
            modified = dict(all_on, **{"全盘三珠路": False})
            self.assertEqual(save(folder, modified), modified)
            self.assertEqual(load(folder), modified)
            chosen = choose_eight_entry(before, amounts, "1000", load(folder))
            self.assertEqual(chosen["name"], "三珠路")
            self.assertEqual(before, road.preview())  # recognizers untouched
            self.assertEqual(choose_eight_entry(before, amounts, "1000"),
                             preferred)  # B133 API backward compatible
            none = {name: False for name in defaults()}
            self.assertIsNone(choose_eight_entry(before, amounts, "1000", none))
            save(folder, none)
            self.assertTrue(all(not v for v in load(folder).values()))
            save(folder, defaults())
            self.assertEqual(load(folder), defaults())

    def test_graph_only_can_be_disabled_independently(self):
        # Isolate only the candidate chooser: other original modes are absent.
        p = dict(models=(), graph_models=("拍拍连",), active=True,
                 stake="", full_board_pattern="")
        chosen = choose_eight_entry(p, {"拍拍连": "200"}, "0")
        self.assertEqual(chosen["name"], "拍拍连")
        off = dict(defaults(), **{"拍拍连": False})
        self.assertIsNone(choose_eight_entry(p, {"拍拍连": "200"}, "0", off))
        self.assertEqual(chosen, choose_eight_entry(p, {"拍拍连": "200"}, "0"))
        self.assertTrue(defaults()["单拍连"])

    def test_only_settled_eligible_B_second_hand_increments(self):
        # The full original reference remains untouched and is NOT a success.
        t = tracker("PPBBBPBBPBPBBBP")
        self.assertEqual(t.preview()["pat_success_count"], 0)
        t.consume("B", 0, bet_source="")  # first B, next hand is the entry
        self.assertIn("拍拍连", t.preview()["graph_models"])
        self.assertEqual(t.preview()["pat_success_count"], 0)
        t.consume("T", 0, bet_source="")
        self.assertEqual(t.preview()["pat_success_count"], 0)
        t.consume("B", 0, bet_source="")  # win, >=2 B
        self.assertEqual(t.preview()["pat_success_count"], 1)
        for _ in range(9):
            t.consume("B", 0, bet_source="")
        self.assertEqual(t.preview()["pat_success_count"], 1)
        t.consume("P", 0, bet_source="")
        t.consume("P", 0, bet_source="")
        t.consume("B", 0, bet_source="")
        self.assertIn("拍拍连", t.preview()["graph_models"])
        t.consume("B", 0, bet_source="")
        self.assertEqual(t.preview()["pat_success_count"], 2)
        t.consume("P", 0, bet_source="")
        t.consume("B", 0, bet_source="")
        self.assertIn("拍拍连", t.preview()["graph_models"])
        t.consume("P", 0, bet_source="")  # first singleton loses
        self.assertEqual(t.preview()["pat_success_count"], 0)

    def test_first_failure_stays_unrecorded_and_replay_deterministic(self):
        road = "PPBBBPBBPBPBBBPBP"
        t = tracker(road)
        self.assertEqual(t.preview()["pat_success_count"], 0)
        self.assertEqual(t.preview()["pat_success_count"],
                         tracker(road).preview()["pat_success_count"])


if __name__ == "__main__":
    unittest.main()
