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


    def test_modern_negative_and_nonfinite_bets_cannot_become_zero(self):
        # Direct Ledger callers must get the same fail-closed protection as
        # Controller callers. This is not a change to legacy replay rules.
        before = self.signature()
        for bet in (-1, "-0.01", "-100.00", "NaN", "Infinity", "-Infinity", "invalid"):
            with self.subTest(bet=repr(bet)):
                with self.assertRaisesRegex(ValueError, "下注金额无效"):
                    self.ledger.record(
                        "invalid-stake-" + str(bet),
                        dict(self.event, b=bet),
                    )
                self.assertEqual(self.signature(), before)

    def test_modern_subcent_and_overlimit_stakes_do_not_change_ledger(self):
        # Direct Ledger users bypass Controller.amount(), but must not
        # persist fractional cents or amounts above the UI's $1bn ceiling.
        # In particular a P loss of 0.001 must never enter real balances.
        before = self.signature()
        for bet in ("0.001", "10.005", "0.0000001",
                    "1000000000.01", "1000000001", "1e1000"):
            with self.subTest(bet=bet):
                with self.assertRaisesRegex(ValueError, "下注金额无效"):
                    self.ledger.record(
                        "invalid-precision-" + bet,
                        dict(self.event, a="P", b=bet),
                    )
                self.assertEqual(self.signature(), before)

    def test_modern_exact_cent_stakes_remain_valid(self):
        self.ledger.record("one-cent", dict(self.event, a="P", b="0.01"))
        self.assertEqual(self.ledger.store.status()["state"]["L"], "-0.01")
        self.assertEqual(self.ledger.store.status()["count"], 1)


    def test_modern_zero_observation_remains_valid(self):
        self.ledger.record("zero-observation", dict(self.event, b=0))
        self.assertEqual(self.ledger.store.status()["count"], 1)
        self.assertEqual(self.ledger.store.status()["state"]["D"], "0.00")
        before = self.signature()
        self.ledger.record("zero-observation", dict(self.event, b=0))
        self.assertEqual(self.signature(), before)


    def test_direct_decimal_strings_persist_numeric_values_for_replay(self):
        # ledger_engine.numeric() intentionally ignores strings; modern
        # direct-entry amounts must be normalized before persistence.
        self.ledger.record("string-stake", dict(self.event, a="P", b="0.01"))
        row = self.ledger.store.db.execute(
            "SELECT payload,state FROM events WHERE request_id='string-stake'"
        ).fetchone()
        import json
        from ledger_engine import step, zero
        payload = json.loads(row[0])
        saved = json.loads(row[1])
        self.assertEqual(payload["b"], 0.01)
        self.assertEqual(saved["L"], "-0.01")
        replayed, valid = step(zero(), payload, 11, self.ledger.initial)
        self.assertTrue(valid)
        self.assertEqual(replayed["L"], saved["L"])
        before = self.signature()
        self.ledger.record("string-stake", dict(self.event, a="P", b="0.01"))
        self.assertEqual(self.signature(), before)

    def test_modern_cash_string_is_not_silently_ignored(self):
        self.ledger.record("cash-cent", dict(self.event, a=None, b=None, u="0.01"))
        self.assertEqual(self.ledger.store.status()["state"]["V"], "0.01")
        self.ledger.record("cash-negative", dict(self.event, a=None, b=None, u="-0.01"))
        self.assertEqual(self.ledger.store.status()["state"]["V"], "0.00")
        before = self.signature()
        self.ledger.record("cash-negative", dict(self.event, a=None, b=None, u="-0.01"))
        self.assertEqual(self.signature(), before)

    def test_direct_decimal_values_are_normalized_before_json_storage(self):
        from decimal import Decimal
        import json
        self.ledger.record(
            "decimal-money",
            dict(self.event, a="P", b=Decimal("0.01"), u=Decimal("0.02")),
        )
        payload = json.loads(self.ledger.store.db.execute(
            "SELECT payload FROM events WHERE request_id='decimal-money'"
        ).fetchone()[0])
        self.assertEqual(payload["b"], 0.01)
        self.assertEqual(payload["u"], 0.02)
        state = self.ledger.store.status()["state"]
        self.assertEqual(state["L"], "-0.01")
        self.assertEqual(state["V"], "0.02")

    def test_modern_invalid_cash_does_not_change_real_ledger(self):
        before = self.signature()
        for cash in ("0.001", "NaN", "Infinity", "not-money",
                     "1000000000.01", "-1000000000.01", "", None):
            with self.subTest(cash=repr(cash)):
                with self.assertRaises(ValueError):
                    self.ledger.record("bad-cash-" + repr(cash),
                                       dict(self.event, a=None, b=None, u=cash))
                self.assertEqual(self.signature(), before)


if __name__ == "__main__":
    main()
