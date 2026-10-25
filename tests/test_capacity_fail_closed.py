"""81858-1 capacity rejection must not mutate real or virtual ledgers.

Synthetic two-hand limit stands in for 3,000,000; no personal database,
installer, or Windows 10 machine is involved.
"""
from pathlib import Path
from unittest import TestCase, main, mock
import sys
import tempfile
from decimal import Decimal

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "core"))
from app_controller import Controller


class CapacityFailClosedTests(TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="81858-capacity-guard-")
        self.c = Controller(Path(self.tmp.name) / "workspace")
        self.c.ledger.store.limit = 2
        self.c.record("B", 1, request_id="first")
        self.c.record("P", 1, request_id="second")

    def tearDown(self):
        try:
            self.c.close(False)
        finally:
            self.tmp.cleanup()

    def signature(self):
        db = self.c.ledger.store.db
        return (
            db.execute("SELECT COUNT(*),MAX(id) FROM events").fetchone(),
            db.execute("SELECT COUNT(*) FROM virtual_sessions").fetchone()[0],
            db.execute("SELECT COUNT(*) FROM virtual_entries").fetchone()[0],
            db.execute("SELECT value FROM configuration WHERE key='virtual.revision'").fetchone(),
            self.c.ledger.store.status(),
            db.total_changes,
        )

    def test_new_bp_rejected_before_any_virtual_or_real_write(self):
        before = self.signature()
        # If the old path were used, session() would run before Store.append
        # discovered the capacity limit; that would be an unwanted side effect.
        with mock.patch.object(
            self.c.virtual, "session",
            side_effect=AssertionError("virtual session touched before capacity check"),
        ):
            for result in ("B", "P"):
                with self.subTest(result=result):
                    with self.assertRaisesRegex(ValueError, "300万口容量"):
                        self.c.record(result, 10, manual=True, cash=100,
                                      request_id="new-" + result)
        self.assertEqual(self.signature(), before)

    def test_existing_request_remains_idempotent_at_capacity(self):
        before = self.signature()
        self.c.record("P", 1, request_id="second")
        self.assertEqual(self.signature(), before)
        with self.assertRaisesRegex(ValueError, "提交编号冲突"):
            self.c.record("P", 2, request_id="second")
        self.assertEqual(self.signature(), before)

    def test_cash_only_event_does_not_consume_a_hand(self):
        self.c.record(None, cash=5, request_id="cash-at-capacity")
        state = self.c.ledger.store.status()["state"]
        self.assertEqual(state["S"], 2)
        self.assertEqual(Decimal(self.c.snapshot()["funds"]), Decimal("2004.95"))
        self.assertEqual(
            self.c.ledger.store.db.execute(
                "SELECT COUNT(*) FROM events WHERE valid=1"
            ).fetchone()[0], 2
        )


if __name__ == "__main__":
    main()
