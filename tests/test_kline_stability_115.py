"""B115: no K-line refresh storms or stuck loading after worker errors."""
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))
from stock_kline_engine import StockKLine
from stock_kline_ui import StockKLineWindow


class FakeWindow:
    def __init__(self):
        self.tasks = {}
        self.next_id = 0
    def winfo_exists(self):
        return True
    def after(self, delay, callback):
        self.next_id += 1
        self.tasks[self.next_id] = (delay, callback)
        return self.next_id
    def after_cancel(self, identifier):
        self.tasks.pop(identifier, None)
    def run_next(self):
        identifier = next(iter(self.tasks))
        _, callback = self.tasks.pop(identifier)
        callback()


class KLineStability115Test(unittest.TestCase):
    def make_chart(self):
        chart = StockKLineWindow.__new__(StockKLineWindow)
        chart.window = FakeWindow()
        chart.model = StockKLine()
        chart.model.extend("BBPPBP")
        chart.loading = False
        chart.last_id = 42
        chart.history_revision = "old"
        chart._refresh_force = False
        chart._refresh_requested = False
        chart._refresh_after_id = None
        chart._redraw_after_id = None
        return chart

    def test_refresh_storm_is_coalesced_and_force_is_preserved(self):
        chart = self.make_chart()
        calls = []
        chart.refresh = lambda force=False: calls.append(force)
        changed = {"state": {"S": 6}, "three_bead_road": {"latest_event_id": 42},
                   "kline_revision": "new"}
        for _ in range(100):
            chart.on_main_refresh(changed)
        self.assertEqual(len(chart.window.tasks), 1)
        chart.window.run_next()
        self.assertEqual(calls, [True])
        self.assertEqual(chart.window.tasks, {})

    def test_redraw_storm_is_coalesced(self):
        chart = self.make_chart()
        calls = []
        chart.draw = lambda: calls.append("draw")
        for _ in range(100):
            chart.request_draw()
        self.assertEqual(len(chart.window.tasks), 1)
        chart.window.run_next()
        self.assertEqual(calls, ["draw"])

    def test_loading_defers_updates_instead_of_discarding(self):
        chart = self.make_chart()
        chart.loading = True
        chart._queue_refresh(force=True)
        self.assertTrue(chart._refresh_requested)
        self.assertTrue(chart._refresh_force)
        self.assertEqual(chart.window.tasks, {})

    def test_read_failure_releases_loading_and_allows_manual_retry(self):
        chart = self.make_chart()
        errors = []
        chart.status = SimpleNamespace(set=errors.append)
        def broken_read(**kwargs):
            raise OSError("temporary read error")
        def submit(task, done, message):
            done(task())
            return True
        chart.app = SimpleNamespace(
            busy=False, controller=SimpleNamespace(kline_read=broken_read),
            submit=submit)
        chart.refresh(force=True)
        self.assertFalse(chart.loading)
        self.assertIn("可点刷新庄闲历史重试", errors[-1])
        chart.refresh(force=True)
        self.assertFalse(chart.loading)
        self.assertEqual(len(errors), 2)


if __name__ == "__main__":
    unittest.main()
