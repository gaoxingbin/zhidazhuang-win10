"""Fail-closed request-ID tests for the lower-level real-event ledger.

Only synthetic temporary data is used.  The desktop Controller already
rejects blank IDs; direct Ledger callers must not bypass that safeguard.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, main
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "core"))
from application_core import Ledger


class LedgerRequestIdGuardTests(TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory(prefix="81858-ledger-id-guard-")
        self.ledger = Ledger(Path(self.temp.name) / "records.sqlite")
        self.event = {"a": "B", "b": 10, "c": 0, "_rules": "20261020"}

    def tearDown(self):
        try:
            self.ledger.close()
        finally:
            self.temp.cleanup()

    def signature(self):
        db = self.ledger.store.db
        return (
            db.execute("SELECT COUNT(*), COALESCE(MAX(id),0) FROM events").fetchone(),
            self.ledger.store.status()["count"],
            db.execute("SELECT COUNT(*) FROM batches").fetchone()[0],
        )

    def test_empty_and_whitespace_only_ids_do_not_create_events(self):
        before = self.signature()
        for request_id in ("", " ", "\t", "\r\n", " \t "):
            with self.subTest(request_id=repr(request_id)):
                with self.assertRaisesRegex(ValueError, "缺少唯一提交编号"):
                    self.ledger.record(request_id, self.event)
                self.assertEqual(self.signature(), before)

    def test_nonstring_ids_do_not_create_events(self):
        before = self.signature()
        for request_id in (None, 0, False):
            with self.subTest(request_id=repr(request_id)):
                with self.assertRaisesRegex(ValueError, "缺少唯一提交编号"):
                    self.ledger.record(request_id, self.event)
                self.assertEqual(self.signature(), before)

    def test_valid_retry_is_idempotent_and_conflict_is_rejected(self):
        self.ledger.record("valid-001", self.event)
        before = self.signature()
        self.ledger.record("valid-001", dict(self.event))
        self.assertEqual(self.signature(), before)
        with self.assertRaisesRegex(ValueError, "提交编号冲突"):
            self.ledger.record("valid-001", dict(self.event, b=11))
        self.assertEqual(self.signature(), before)


if __name__ == "__main__":
    main()
