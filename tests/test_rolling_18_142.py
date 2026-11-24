"""B142: all 18 recognizers are refreshed from the same completed B/P hand."""
import random
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "core")]
from four_entry_120 import FourEntryTracker
from casino_road_141 import PATTERNS, matched_patterns, hint, format_hint
from eight_entry_133 import EIGHT_NAMES, choose_eight_entry
from all_board_three_133 import signal as full_signal

# Explicit frozen specification, independent of the production pattern table.
EXPECTED = (
    ("B", "PBP"), ("B", "BBPP"), ("B", "PBBBP"),
    ("B", "PBBPBBBB"), ("B", "PBPBBPBB"),
    ("P", "BPB"), ("P", "PPBB"), ("P", "BPPPB"),
    ("P", "PPPPPBBB"), ("P", "PBPPPBBB"),
)
AMOUNTS = {"拍拍连": "40", "单拍连": "30", "闲转庄": "20"}

def reference(road):
    return tuple((side, pattern) for side, pattern in EXPECTED
                 if road.endswith(pattern))

class Rolling18Tests(unittest.TestCase):
    def test_all_18_and_every_prefix(self):
        self.assertEqual(len(EIGHT_NAMES), 8)
        self.assertEqual(tuple((s,p) for s,ps in PATTERNS.items() for p in ps), EXPECTED)
        rng = random.Random(81858142)
        tracker = FourEntryTracker()
        road = ""
        seen = set()
        legacy_seen = set()
        for _ in range(10000):
            outcome = rng.choice("BP")
            state = tracker.consume(outcome, 0, bet_source="")
            road += outcome
            self.assertEqual(state["casino_rolling_tail"], road[-8:])
            self.assertEqual(state["casino_rolling_matches"], reference(road))
            self.assertEqual(matched_patterns(road), reference(road))
            self.assertEqual(state["full_board_pattern"], full_signal(road))
            self.assertEqual(tuple(state["all_eight_models"]),
                             tuple(state["models"]) + tuple(state["graph_models"])
                             + (("全盘三珠路",) if full_signal(road) else ()))
            seen.update(state["casino_rolling_matches"])
            legacy_seen.update(state["all_eight_models"])
            old = choose_eight_entry(state, AMOUNTS, "20")
            # Current source must not depend on an older or absent display page.
            current = hint(state, AMOUNTS, "20", {}, None, "100", True, old)
            stale = hint(state, AMOUNTS, "20", {}, {"symbols":"PBP","last_group":False}, "100", True, old)
            self.assertEqual(current, stale)
            self.assertEqual(state, tracker.consume("T", 0, bet_source=""))
        self.assertEqual(seen, set(EXPECTED))
        self.assertEqual(legacy_seen, set(EIGHT_NAMES))

    def test_repeating_double_jump_and_clear(self):
        tracker = FourEntryTracker()
        hints = []
        # Disable eight older suggestions only for this isolated casino test.
        enabled = dict.fromkeys(EIGHT_NAMES, False)
        for i, outcome in enumerate("BBPP" * 5, 1):
            state = tracker.consume(outcome, 0, bet_source="")
            proposal = hint(state, {}, "", enabled, None, "100", True, None)
            if proposal:
                hints.append((i + 1, proposal["direction"]))
                self.assertEqual(proposal["count"], 1)
                self.assertEqual(proposal["name"], "赌场图形")
            else:
                self.assertEqual(format_hint(proposal), "")
        self.assertEqual(hints, [(n, "B" if n % 4 == 1 else "P")
                                 for n in range(5, 22, 2)])
        self.assertIsNone(hint(tracker.preview(), {}, "", enabled,
                               None, "100", False, None))

    def test_preserve_one_display_and_priority(self):
        state = {"active": True, "models": ["单跳"], "graph_models": ["拍拍连"],
                 "casino_rolling_matches": (("B", "PBP"),)}
        old = {"name": "单跳", "amount": "200", "group": "four"}
        proposal = hint(state, AMOUNTS, "0", {}, None, "100", True, old)
        self.assertEqual(format_hint(proposal, old), "拍拍连③ 买庄 40")
        self.assertEqual(old["amount"], "200")
        state["graph_models"] = []
        proposal = hint(state, AMOUNTS, "0", {}, None, "100", True, old)
        self.assertEqual(format_hint(proposal, old), "赌场图形② 买庄 100")

    def test_real_controller_snapshot_and_replay(self):
        from app_controller import Controller
        with TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            c = Controller(folder)
            try:
                c.set_initial("1000")
                road = ""
                for outcome in "BBPP" * 4:
                    v = c.record(outcome, "0", bet_source="")
                    road += outcome
                    self.assertEqual(v["six_model"]["casino_rolling_matches"], reference(road))
                    self.assertEqual(v["six_model"]["casino_rolling_tail"], road[-8:])
                frozen = c.six_model_snapshot()
                c._six_model_cache = None
                self.assertEqual(c.six_model_snapshot(), frozen)
                from decimal import Decimal
                self.assertEqual(Decimal(v["funds"]), Decimal("1000"))
            finally:
                c.close(False)
                c.workspace.audit.close()

if __name__ == "__main__":
    unittest.main()
