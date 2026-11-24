import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'core'))
from casino_road_141 import PATTERNS, signal, hint, format_hint, load, save
from stock_kline_ui import StockKLineWindow, MID_FRAME_EDGE_COLOR

class CasinoRoad141Tests(unittest.TestCase):
    def test_all_ten_frozen_patterns(self):
        self.assertEqual(sum(map(len, PATTERNS.values())), 10)
        for side, patterns in PATTERNS.items():
            for pattern in patterns:
                self.assertEqual(signal(pattern), side, pattern)
                self.assertEqual(signal("T".join(pattern)), side, pattern)
        self.assertEqual(signal("BB"), "")
    def test_priority_and_overlap(self):
        state={"active": True, "models": ["单跳", "单跳"],
               "graph_models": ["拍拍连"], "full_board_pattern": "BBB"}
        road={"symbols":"PBP", "last_group": True}
        old={"name":"单跳", "amount":"200", "group":"four"}
        proposal=hint(state, {"拍拍连":"40"}, "0", {}, road, "100", True, old)
        self.assertEqual(format_hint(proposal, old), "拍拍连③ 买庄 40")
        self.assertEqual(old["amount"], "200")
        state["graph_models"]=[]
        proposal=hint(state, {}, "0", {}, road, "100", True, old)
        self.assertEqual(format_hint(proposal, old), "赌场图形② 买庄 100")
        proposal=hint({}, {}, "0", {}, {"symbols":"BPB","last_group":True}, "100", True, None)
        self.assertEqual(format_hint(proposal), "赌场图形 买闲 100")
        self.assertIsNone(hint({}, {}, "0", {}, road, "100", False, None))
        self.assertIsNone(hint({}, {}, "0", {}, {"symbols":"PBP","last_group":False}, "100", True, None))
    def test_independent_preferences(self):
        with TemporaryDirectory() as directory:
            self.assertEqual(load(directory), ("", True))
            self.assertEqual(save(directory, "100", False), ("100", False))
            self.assertEqual(load(directory), ("100", False))
            self.assertEqual([p.name for p in Path(directory).iterdir()], ["casino_road_141.json"])
    def test_visual_only(self):
        class Canvas:
            def create_line(self, *args, **kwargs):
                self.args, self.kwargs = args, kwargs
        class Fake:
            canvas=Canvas()
        f=Fake()
        StockKLineWindow._draw_mid_frame_segment(f,"upper",(1,2,3,4))
        self.assertEqual(f.canvas.args,(1,2,3,4))
        self.assertEqual(f.canvas.kwargs["dash"],(5,4))
        self.assertEqual(f.canvas.kwargs["fill"],MID_FRAME_EDGE_COLOR)
        self.assertEqual(f.canvas.kwargs["width"],2.6)
        StockKLineWindow._draw_mid_frame_segment(f,"middle",(1,2,3,4))
        self.assertNotIn("dash",f.canvas.kwargs)
        self.assertEqual(f.canvas.kwargs["width"],1.9)
if __name__ == "__main__":
    unittest.main()
