"""B137: dynamic gray frame follows live BOLL boundaries (read-only)."""
import math
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))

from boll_mid_frame_137 import frame_levels, position_hint
from stock_kline_ui import (StockKLineWindow, DIRECTION_UP_PURPLE,
                            DIRECTION_DOWN_YELLOW)


class RecordingCanvas:
    def __init__(self):
        self.lines = []
        self.texts = []

    def create_line(self, *coords, **attrs):
        self.lines.append((coords, attrs))

    def create_text(self, *coords, **attrs):
        self.texts.append((coords, attrs))


def make_fake():
    canvas = RecordingCanvas()
    fake = SimpleNamespace(
        canvas=canvas,
        model=SimpleNamespace(
            bb_lower=[0., 1., 2., 3., 4.],
            bb_upper=[10., 11., 12., 13., 14.],
            boll_direction_signals={5: [0, 1, -1, 0, 0]},
        ),
        axis={"top": 0, "bottom": 300, "right": 280},
        boll_sideways_hands=SimpleNamespace(get=lambda: "5"),
        _x=lambda i: 70 + 40 * i,
        _y=lambda v: 185. - 10 * v,
    )
    fake._draw_mid_frame_segment = lambda key, pts: StockKLineWindow._draw_mid_frame_segment(fake, key, pts)
    return fake


class TestBollMidFrame137(unittest.TestCase):
    def test_exact_three_boundaries_and_original_boll_unchanged(self):
        self.assertEqual(frame_levels(0, 10), (2.5, 5.0, 7.5))
        self.assertEqual(frame_levels(10, 30), (15.0, 20.0, 25.0))
        self.assertTrue(all(math.isnan(x) for x in frame_levels(3, 3)))
        self.assertTrue(all(math.isnan(x) for x in frame_levels(float("nan"), 10)))

    def test_text_reports_location_and_current_move_not_future(self):
        self.assertEqual(position_hint(.62, .55), "横盘框内偏上｜本口向上移动")
        self.assertEqual(position_hint(.55, .63), "横盘框内偏上｜本口向下移动")
        self.assertEqual(position_hint(.40, .42), "横盘框内偏下｜本口向下移动")
        self.assertIn("已向上越过横盘上限", position_hint(.80, .65))
        self.assertIn("已向下越过横盘下限", position_hint(.10, .45))
        self.assertEqual(position_hint(float("nan")), "数据不足")

    def test_three_gray_lines_are_dynamic_and_labels_are_numeric(self):
        fake = make_fake()
        StockKLineWindow.draw_boll_mid_frame(fake, 0, 5)
        boundaries = [x for x in fake.canvas.lines
                      if "boll_mid_frame_line" in x[1].get("tags", ())]
        self.assertEqual(len(boundaries), 3)
        dashed = [x for x in boundaries if x[1].get("dash") == (5, 4)]
        solid = [x for x in boundaries if "dash" not in x[1]]
        self.assertEqual(len(dashed), 2)
        self.assertEqual(len(solid), 1)
        # Moving Bollinger bands must move all three gray levels each hand.
        for coords, attrs in boundaries:
            self.assertNotEqual(coords[1], coords[-1])
        labels = [x[1]["text"] for x in fake.canvas.texts]
        self.assertIn("上限 .75", labels)
        self.assertIn("中线 .50", labels)
        self.assertIn("下限 .25", labels)

    def test_arrows_use_new_purple_yellow_not_old_confluence_colours(self):
        fake = make_fake()
        StockKLineWindow.draw_boll_mid_frame_arrows(fake, 0, 5)
        arrows = [a for _, a in fake.canvas.lines
                  if "boll_mid_frame_arrow" in a.get("tags", ())]
        self.assertEqual(len(arrows), 2)
        self.assertEqual([a["fill"] for a in arrows],
                         [DIRECTION_UP_PURPLE, DIRECTION_DOWN_YELLOW])
        self.assertTrue(all(a["arrow"] == "last" for a in arrows))


if __name__ == "__main__":
    unittest.main()
