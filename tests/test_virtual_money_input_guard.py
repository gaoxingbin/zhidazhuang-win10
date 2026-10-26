"""Synthetic fail-closed checks for direct virtual-account money writes.

No real user database, archived installer, or original 81858 branch is used.
The Controller's amount guard does not protect direct VirtualAccounts callers.
"""
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, main
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "core"))
from app_controller import Controller


class VirtualMoneyInputGuardTests(TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory(prefix="81858-virtual-money-guard-")
        self.controller = Controller(Path(self.temp.name) / "workspace")
        self.controller.snapshot()  # Make session creation deterministic.
        self.controller.append_virtual("12.34", "valid-virtual-entry")

    def tearDown(self):
        try:
            self.controller.close(False)
        finally:
            self.temp.cleanup()

    def signature(self):
        db = self.controller.ledger.store.db
        return (
            db.execute("SELECT COUNT(*) FROM events").fetchone()[0],
            tuple(db.execute(
                "SELECT request_id, amount FROM virtual_entries ORDER BY request_id"
            ).fetchall()),
            self.controller.virtual.view()["target"],
            self.controller.snapshot()["funds"],
        )

    def test_invalid_direct_append_never_changes_virtual_or_real_ledger(self):
        before = self.signature()
        for value in ("not-money", "NaN", "Infinity", "-0.01", "0",
                      "0.001", "1000000000.01", "1e100000", "1e-100000",
                      None, True):
            with self.subTest(value=repr(value)):
                with self.assertRaises(ValueError):
                    self.controller.virtual.append(value, "bad-" + repr(value))
                self.assertEqual(self.signature(), before)

    def test_invalid_direct_revision_never_changes_virtual_or_real_ledger(self):
        before = self.signature()
        for value in ("bad", "NaN", "-1", "0", "0.001",
                      "1000000000.01", "1e100000", "1e-100000"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    self.controller.virtual.revise("valid-virtual-entry", value)
                self.assertEqual(self.signature(), before)

    def test_invalid_direct_total_never_changes_virtual_or_real_ledger(self):
        before = self.signature()
        for value in ("bad", "NaN", "-1", "0.001",
                      "1000000000.01", "1e100000", "1e-100000"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    self.controller.virtual.set_total(value)
                self.assertEqual(self.signature(), before)

    def test_valid_cents_and_zero_total_remain_supported(self):
        self.controller.virtual.append(Decimal("0.01"), "cent-entry")
        self.assertEqual(Decimal(self.controller.virtual.view()["target"]),
                         Decimal("12.35"))
        self.controller.virtual.set_total("0.00")
        self.assertEqual(Decimal(self.controller.virtual.view()["target"]),
                         Decimal("0.00"))
        self.assertEqual(self.controller.snapshot()["funds"], "2000")


if __name__ == "__main__":
    main()
