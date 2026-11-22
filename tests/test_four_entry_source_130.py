"""B130: explanatory box is presentation only; four-style stake logic is frozen."""
import unittest
from four_entry_120 import FourEntryTracker
from six_model_ui_63 import format_four_entry_source


class FourEntrySource130Tests(unittest.TestCase):
    def state(self, names, stake="80"):
        return dict(active=True, pattern=names[0] if names else "",
                    models=names, stake=stake, last_bet={"models": ["错误历史信号"], "stake": "999"})

    def test_each_of_the_four_formulas_displays_its_current_amount(self):
        for name in ("三珠路", "单跳", "打不同", "二加一"):
            with self.subTest(name=name):
                self.assertEqual(format_four_entry_source(self.state([name])), f"{name} 80")

    def test_overlap_lists_all_triggers_but_only_one_stake(self):
        s = self.state(["三珠路", "单跳", "二加一"])
        before = dict(s)
        self.assertEqual(format_four_entry_source(s), "三珠路 / 单跳 / 二加一 80")
        self.assertEqual(s, before)

    def test_no_signal_clears_and_never_uses_last_bet(self):
        self.assertEqual(format_four_entry_source(None), "")
        self.assertEqual(format_four_entry_source({**self.state(["单跳"]), "active": False}), "")
        self.assertEqual(format_four_entry_source(self.state([])), "")
        self.assertEqual(format_four_entry_source(self.state(["打不同"], stake="")), "")
        self.assertEqual(format_four_entry_source({**self.state(["二加一"]), "models": []}), "")

    def test_real_tracker_preview_uses_current_shared_stake_not_graph_signals(self):
        t = FourEntryTracker(("40", "80", "160"))
        for hand in "PPBPBP":
            t.consume(hand, 0)
        before = t.preview()
        self.assertIn("单跳", before["models"])
        self.assertIn("三珠路", before["models"])
        self.assertEqual(format_four_entry_source(before),
                         " / ".join(before["models"]) + " 40")
        # One actual wager of 40 wins; then a zero-stake observation. When
        # the next four-style hint appears, its source must show tier 2 = 80.
        t.consume("B")
        t.consume("P", 0)
        after = t.preview()
        self.assertTrue(after["models"])
        self.assertEqual(after["stake"], "80")
        self.assertEqual(format_four_entry_source(after),
                         " / ".join(after["models"]) + " 80")
        self.assertEqual(t.tier, 1)
        self.assertEqual(t.bets, 1)
        self.assertEqual(after, t.preview())


if __name__ == "__main__":
    unittest.main()
