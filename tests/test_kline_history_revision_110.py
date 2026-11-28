"""B-110: historical B/P edits, zero wagers and removals reload the K-line.

These tests do not alter the user's real data, money/virtual rules or drawings.
"""
import tempfile
import unittest
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))

from app_controller import Controller
from history_edit import prepare_edit, finish_edit
from stock_kline_engine import StockKLine
from stock_kline_ui import StockKLineWindow


class KLineHistoryRevision110Test(unittest.TestCase):
    def test_point_two_counts_in_ledger_and_skips_chart(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as root:
            controller = Controller(root)
            try:
                controller.record("B", "40")
                initial = controller.kline_read()
                baseline = controller.snapshot()
                for result in "BP" * 5:
                    controller.record(result, "0.20")
                skipped = controller.kline_read(1, initial["last_id"])
                self.assertEqual(skipped["symbols"], "")
                self.assertEqual(skipped["skipped"], 10)
                self.assertEqual(skipped["total"], 11)
                current = controller.snapshot()
                self.assertEqual(current["state"]["S"], 11)
                self.assertEqual(current["state"]["J"], baseline["state"]["J"] + 5)
                self.assertEqual(current["strength"], baseline["strength"])
                self.assertEqual(current["six_model"], baseline["six_model"])
                self.assertEqual({k: v for k,v in current["three_bead_road"].items() if k != "latest_event_id"},
                                 {k: v for k,v in baseline["three_bead_road"].items() if k != "latest_event_id"})
                controller._strength_cache = controller._six_model_cache = None
                self.assertEqual(controller.snapshot()["strength"], baseline["strength"])
                self.assertEqual(controller.snapshot()["six_model"], baseline["six_model"])
                controller.record("P", "40")
                resumed = controller.kline_read(11, skipped["last_id"])
                self.assertEqual(resumed["start"], 11)
                self.assertEqual(resumed["symbols"], "P")
                self.assertEqual(controller.kline_read()["symbols"], "BP")
            finally:
                controller.close(False)

    def test_middle_hand_flip_to_zero_stake_then_remove(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True, prefix="b110-revision-") as root:
            controller = Controller(root)
            for result in "BBPB":
                controller.record(result, "10")
            before = controller.kline_read()
            start_revision = controller.snapshot()["kline_revision"]
            self.assertEqual(before["symbols"], "BBPB")
            middle = controller.ledger.store.db.execute(
                "SELECT id FROM events WHERE valid=1 AND global_count=2"
            ).fetchone()[0]
            controller.close(False)

            # Change the *middle* B to P and zero the wager: four valid
            # hands and the last event ID remain unchanged.
            staged = prepare_edit(
                controller.workspace,
                edits={middle: {"a": "P", "b": 0}},
                reason="B110 zero-wager correction test",
            )
            finish_edit(
                controller.workspace, staged["ticket"], True,
                confirm_virtual=staged["requires_confirmation"],
            )
            corrected = Controller(root)
            data = corrected.kline_read()
            self.assertEqual(data["symbols"], "BPPB")
            self.assertEqual(data["total"], before["total"])
            self.assertEqual(data["last_id"], before["last_id"])
            self.assertNotEqual(data["kline_revision"], before["kline_revision"])
            self.assertEqual(data["kline_revision"], corrected.snapshot()["kline_revision"])
            self.assertNotEqual(start_revision, corrected.snapshot()["kline_revision"])
            self.assertEqual(
                corrected.ledger.store.db.execute(
                    "SELECT json_extract(payload, '$.b') FROM events WHERE id=?",
                    (middle,)
                ).fetchone()[0], 0
            )
            previous_chart = StockKLine()
            previous_chart.extend(before["symbols"])
            current_chart = StockKLine()
            current_chart.extend(data["symbols"])
            self.assertNotEqual(previous_chart.closes[-1], current_chart.closes[-1])
            self.assertNotEqual(previous_chart.dif[-1], current_chart.dif[-1])
            corrected.close(False)

            # Deleting the formerly corrected entry removes one candle,
            # compresses the effective hand numbers and rebuilds indicators.
            staged = prepare_edit(
                corrected.workspace, deletes=(middle,),
                reason="B110 deleted-hand K-line test",
            )
            finish_edit(
                corrected.workspace, staged["ticket"], True,
                confirm_virtual=staged["requires_confirmation"],
            )
            shortened = Controller(root)
            after_delete = shortened.kline_read()
            self.assertEqual(after_delete["symbols"], "BPB")
            self.assertEqual(after_delete["total"], 3)
            self.assertNotEqual(after_delete["kline_revision"], data["kline_revision"])
            shortened.close(False)

    def test_zero_stake_only_keeps_candle_but_updates_revision(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True, prefix="b110-zero-only-") as root:
            c = Controller(root)
            for result in "BPBP":
                c.record(result, "15")
            prior = c.kline_read()
            target = c.ledger.store.db.execute(
                "SELECT id FROM events WHERE valid=1 AND global_count=3"
            ).fetchone()[0]
            c.close(False)
            staged = prepare_edit(
                c.workspace, edits={target: {"b": 0}},
                reason="B110 zero-stake only refresh",
            )
            finish_edit(
                c.workspace, staged["ticket"], True,
                confirm_virtual=staged["requires_confirmation"],
            )
            c = Controller(root)
            updated = c.kline_read()
            self.assertEqual(updated["symbols"], prior["symbols"])
            self.assertEqual(updated["total"], prior["total"])
            self.assertEqual(updated["last_id"], prior["last_id"])
            self.assertNotEqual(updated["kline_revision"], prior["kline_revision"])
            # A zero wager still counts as a B/P K-line: the money changes,
            # but the observed sequence does not.
            self.assertEqual(c.ledger.store.status()["count"], 4)
            c.close(False)

    def test_refresh_follows_live_edge_and_preserves_history(self):
        for start, selected, expected_window, expected_selected in (
                (4, 11, (5, 13), 12),
                (4, 9, (5, 13), 12),
                (None, None, (5, 13), 12),
                (1, 5, (1, 9), 5)):
            with self.subTest(start=start, selected=selected):
                chart = StockKLineWindow.__new__(StockKLineWindow)
                chart.model = StockKLine()
                chart.model.extend("BP" * 6)
                chart.bars = 8
                chart.start = start
                chart.selected = selected
                chart.last_id = 12
                chart.loading = False
                chart._refresh_requested = False
                chart.alive = lambda: True
                chart.request_draw = lambda: None
                data = {"start": 12, "total": 13, "last_id": 13, "symbols": "B"}

                def submit(task, done, message):
                    done(task())
                    return True

                chart.app = SimpleNamespace(
                    busy=False, submit=submit,
                    controller=SimpleNamespace(kline_read=lambda **kwargs: data))
                chart.refresh()
                self.assertEqual(chart.visible(), expected_window)
                self.assertEqual(chart.selected, expected_selected)

    def test_same_count_same_last_id_requires_full_replay(self):
        class Window:
            def __init__(self):
                self.pending = []
            def winfo_exists(self):
                return True
            def after(self, delay, callback):
                self.pending.append(callback)

        chart = StockKLineWindow.__new__(StockKLineWindow)
        chart.window = Window()
        chart.model = SimpleNamespace(count=4)
        chart.last_id = 9
        chart.history_revision = ("original.sqlite", "old")
        chart.loading = False
        chart._refresh_force = False
        chart._refresh_after_id = None
        chart._refresh_requested = False
        calls = []
        chart.refresh = lambda force=False: calls.append(force)
        unchanged = {"state": {"S": 4},
                     "three_bead_road": {"latest_event_id": 9},
                     "kline_revision": ("original.sqlite", "old")}
        chart.on_main_refresh(unchanged)
        self.assertEqual(chart.window.pending, [])
        changed = dict(unchanged, kline_revision=("corrected.sqlite", "new"))
        chart.on_main_refresh(changed)
        self.assertEqual(len(chart.window.pending), 1)
        chart.window.pending.pop()()
        self.assertEqual(calls, [True])
        # An ordinary appended hand still uses the incremental read path.
        chart.history_revision = changed["kline_revision"]
        append = dict(changed, state={"S": 5})
        chart.on_main_refresh(append)
        chart.window.pending.pop()()
        self.assertEqual(calls, [True, False])


if __name__ == "__main__":
    unittest.main()
