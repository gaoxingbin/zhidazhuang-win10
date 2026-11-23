"""B136 visual isolation: purple-up/yellow-down diamonds and thicker BOLL lines."""
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))

from stock_kline_ui import (StockKLineWindow, BOLL_MIDDLE_WIDTH,
                            BOLL_OUTER_WIDTH, DIRECTION_UP_PURPLE,
                            DIRECTION_DOWN_YELLOW)


class FakeCanvas:
    def __init__(self):
        self.polygons = []
        self.texts = []

    def create_polygon(self, *coords, **kwargs):
        self.polygons.append((coords, kwargs))

    def create_text(self, *coords, **kwargs):
        self.texts.append((coords, kwargs))


class TestBollVisibility136(unittest.TestCase):
    def test_bollinger_lines_are_bolder(self):
        self.assertGreaterEqual(BOLL_OUTER_WIDTH, 2.8)
        self.assertGreater(BOLL_MIDDLE_WIDTH, BOLL_OUTER_WIDTH)
        # Ensure these widths are used by the actual K-line drawing path.
        source = Path(ROOT / "stock_kline_ui.py").read_text(encoding="utf-8")
        self.assertIn('self._plot_series(series, first, last, color, line_width)', source)

    def test_new_direction_diamonds_have_separate_colours_and_tags(self):
        canvas = FakeCanvas()
        fake = SimpleNamespace(
            boll_sideways_hands=SimpleNamespace(get=lambda: "5"),
            model=SimpleNamespace(boll_direction_signals={5: [1, -1]},
                                  highs=[4, 5], lows=[2, 3]),
            axis={"top": 0, "bottom": 300},
            canvas=canvas,
            _x=lambda i: 100 + 30 * i,
            _y=lambda price: 100 + price,
        )
        StockKLineWindow.draw_boll_direction_starts(fake, 0, 2)
        self.assertEqual(len(canvas.polygons), 2)
        self.assertEqual(len(canvas.texts), 2)
        self.assertEqual(canvas.polygons[0][1]["fill"], DIRECTION_UP_PURPLE)
        self.assertEqual(canvas.polygons[1][1]["fill"], DIRECTION_DOWN_YELLOW)
        self.assertIn("boll_direction_diamond", canvas.polygons[0][1]["tags"])
        self.assertEqual(canvas.texts[0][1]["text"], "上")
        self.assertEqual(canvas.texts[1][1]["text"], "下")
        self.assertLess(canvas.polygons[0][0][1], canvas.polygons[1][0][1])
        self.assertNotEqual(DIRECTION_UP_PURPLE, DIRECTION_DOWN_YELLOW)


if __name__ == "__main__":
    unittest.main()
