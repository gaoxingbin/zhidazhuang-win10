"""87: the copied two-hour balance is independent of real account calculations."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from idle_asset_snapshot import FILE_NAME, HOLD_SECONDS, IdleAssetSnapshot


class IdleAssetSnapshot87Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.directory = Path(self.tmp.name)

    def test_only_after_two_hours_of_unchanged_account_balance(self):
        watcher = IdleAssetSnapshot(self.directory)
        self.assertIsNone(watcher.observe("35000.00", now=100))
        self.assertIsNone(watcher.observe("35000", now=100 + HOLD_SECONDS - 1))
        self.assertEqual(watcher.observe("35000.0", now=100 + HOLD_SECONDS), "35000")
        captured = watcher.snapshot_at
        self.assertEqual(watcher.observe("35000", now=100 + HOLD_SECONDS * 3), "35000")
        self.assertEqual(watcher.snapshot_at, captured)

    def test_any_funds_change_restarts_clock_but_keeps_old_copy(self):
        watcher = IdleAssetSnapshot(self.directory)
        watcher.observe("50000.00", now=10)
        self.assertEqual(watcher.observe("50000", now=10 + HOLD_SECONDS), "50000")
        self.assertEqual(watcher.observe("49950", now=10 + HOLD_SECONDS + 1), "50000")
        self.assertEqual(watcher.observe("49950", now=10 + HOLD_SECONDS * 2), "50000")
        self.assertEqual(watcher.observe("49950", now=10 + HOLD_SECONDS * 2 + 1), "49950")
        self.assertEqual(watcher.snapshot_balance, "49950")
        self.assertEqual(json.loads((self.directory / FILE_NAME).read_text(encoding="utf-8"))["snapshot_balance"], "49950")

    def test_clock_and_copy_survive_restart_and_do_not_write_to_ledger(self):
        watcher = IdleAssetSnapshot(self.directory)
        self.assertIsNone(watcher.observe("45123.25", now=20))
        stored = (self.directory / FILE_NAME).read_bytes()
        restarted = IdleAssetSnapshot(self.directory)
        self.assertEqual(restarted.observe("45123.250", now=20 + 500), None)
        self.assertEqual((self.directory / FILE_NAME).read_bytes(), stored)
        self.assertEqual(restarted.observe("45123.25", now=20 + HOLD_SECONDS), "45123.25")
        persisted = IdleAssetSnapshot(self.directory)
        self.assertEqual(persisted.observe("45123.25", now=20 + HOLD_SECONDS + 200), "45123.25")
        self.assertEqual(persisted.snapshot_at, 20 + HOLD_SECONDS)
        self.assertEqual([p.name for p in self.directory.iterdir()], [FILE_NAME])

    def test_balances_revert_after_change_and_restart_time_from_last_change(self):
        watcher = IdleAssetSnapshot(self.directory)
        watcher.observe("100", now=1)
        watcher.observe("110", now=500)
        watcher.observe("100", now=900)
        self.assertIsNone(watcher.observe("100", now=1 + HOLD_SECONDS))
        self.assertEqual(watcher.observe("100", now=900 + HOLD_SECONDS), "100")

    def test_clock_rollback_cannot_force_early_copy(self):
        watcher = IdleAssetSnapshot(self.directory)
        watcher.observe("100", now=1000)
        self.assertIsNone(watcher.observe("100", now=100))
        self.assertIsNone(watcher.observe("100", now=100 + HOLD_SECONDS - 1))
        self.assertEqual(watcher.observe("100", now=100 + HOLD_SECONDS), "100")

    def test_display_file_failure_never_raises_or_touches_real_funds(self):
        watcher = IdleAssetSnapshot(self.directory)
        watcher.observe("150", now=0)
        with patch("idle_asset_snapshot.os.replace", side_effect=PermissionError("blocked")):
            self.assertEqual(watcher.observe("150", now=HOLD_SECONDS), "150")
        self.assertEqual(watcher.snapshot_balance, "150")
        self.assertIsNotNone(watcher.last_error)
        self.assertEqual(watcher.current_balance, "150")
        self.assertNotEqual(json.loads((self.directory / FILE_NAME).read_text())["snapshot_balance"], "150")

    def test_invalid_optional_file_does_not_break_new_account(self):
        (self.directory / FILE_NAME).write_text("not JSON", encoding="utf-8")
        watcher = IdleAssetSnapshot(self.directory)
        self.assertIsNone(watcher.observe("20", now=0))
        self.assertEqual(watcher.observe("20", now=HOLD_SECONDS), "20")


if __name__ == "__main__":
    unittest.main()
