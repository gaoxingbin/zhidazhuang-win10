"""B114: exact inclusive B/P counts between arbitrary selected candles.

No wagers, bankroll state, existing historical rows, or drawing files are
read or modified by this isolated chart measurement.
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))

from stock_kline_engine import StockKLine
from stock_kline_ui import StockKLineWindow


class _Text:
    def __init__(self):
        self.value = ""
    def set(self, value):
        self.value = value
    def get(self):
        return self.value


class _Button:
    def __init__(self):
        self.label = ""
    def configure(self, **kw):
        if "text" in kw:
            self.label = kw["text"]


class KLineRangeCount114Test(unittest.TestCase):
    def setUp(self):
        self.model = StockKLine()
        self.model.extend("BBPPBPB")

    def test_inclusive_interval_and_reverse_order(self):
        expected = {"start": 2, "end": 6, "hands": 5,
                    "banker": 2, "player": 3, "difference": -1}
        self.assertEqual(self.model.range_summary(1, 5), expected)
        self.assertEqual(self.model.range_summary(5, 1), expected)
        self.assertEqual(self.model.range_summary(0, 6),
                         {"start": 1, "end": 7, "hands": 7,
                          "banker": 4, "player": 3, "difference": 1})
        self.assertEqual(self.model.range_summary(2, 2)["player"], 1)

    def test_reject_missing_and_out_of_bounds(self):
        for a, b in ((-1, 3), (0, 7), (0, 100)):
            with self.assertRaises(IndexError):
                self.model.range_summary(a, b)
        for a, b in ((1.5, 4), ("0", 3), (True, 2)):
            with self.assertRaises(ValueError):
                self.model.range_summary(a, b)
        with self.assertRaises(IndexError):
            StockKLine().range_summary(0, 0)

    def test_editing_middle_candle_recomputes_without_old_cache(self):
        original = self.model.range_summary(0, 6)
        newer = StockKLine()
        newer.extend("BBPPPPB")
        corrected = newer.range_summary(0, 6)
        self.assertEqual(original["banker"], 4)
        self.assertEqual(corrected["banker"], 3)
        self.assertEqual(corrected["player"], 4)
        self.assertEqual(corrected["difference"], -1)

    def test_ui_two_clicks_report_and_reset(self):
        chart = StockKLineWindow.__new__(StockKLineWindow)
        chart.model = self.model
        chart.range_first = None
        chart.range_last = None
        chart.range_choosing = True
        chart.range_status = _Text()
        chart.range_button = _Button()
        selections = []
        chart._select_hand = selections.append
        chart.draw = lambda: None
        chart._pick_range_hand(5)
        self.assertEqual(chart.range_first, 5)
        self.assertIsNone(chart.range_last)
        chart._pick_range_hand(1)
        self.assertFalse(chart.range_choosing)
        self.assertEqual(selections, [5, 1])
        self.assertIn("区间第2—6口", chart.range_status.get())
        self.assertIn("庄2", chart.range_status.get())
        self.assertIn("闲3", chart.range_status.get())
        self.assertIn("闲比庄多1口", chart.range_status.get())
        self.assertEqual(chart.range_button.label, "重新选择区间")
        # An updated source B/P history re-evaluates the same endpoints.
        changed = StockKLine()
        changed.extend("BBBBBBB")
        chart.model = changed
        chart._update_range_stats()
        self.assertIn("庄5", chart.range_status.get())
        shortened = StockKLine()
        shortened.extend("BP")
        chart.model = shortened
        chart._update_range_stats()
        self.assertIsNone(chart.range_first)
        self.assertIsNone(chart.range_last)
        self.assertIn("原区间已失效", chart.range_status.get())


if __name__ == "__main__":
    unittest.main()
