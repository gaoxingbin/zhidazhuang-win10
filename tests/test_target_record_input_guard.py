"""81858-1 isolated record-input guard regression (synthetic temporary database).

Zero-dollar B/P observations are allowed; negative bets must not be silently
converted to zero or create virtual/real records. No production data is used.
"""
from pathlib import Path
import sys
import tempfile
import unittest
from decimal import Decimal

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "core"))
from app_controller import Controller


class NegativeStakeIsolationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="81858-negative-stake-")
        self.controller = Controller(Path(self.temp.name) / "workspace")

    def tearDown(self):
        try:
            self.controller.close(False)
        finally:
            self.temp.cleanup()

    def counts(self):
        db = self.controller.ledger.store.db
        return (
            db.execute("SELECT COUNT(*) FROM events").fetchone()[0],
            db.execute("SELECT COUNT(*) FROM virtual_sessions").fetchone()[0],
            db.execute("SELECT COUNT(*) FROM virtual_entries").fetchone()[0],
        )

    def test_negative_bets_rejected_without_writing_real_or_virtual_rows(self):
        # Establish a session first so a subsequent snapshot is read-stable.
        self.controller.snapshot()
        before = self.counts()
        for result in ("B", "P"):
            for bet in ("-0.01", "-1", "-100.00"):
                with self.subTest(result=result, bet=bet):
                    with self.assertRaisesRegex(ValueError, "下注金额不能为负数"):
                        self.controller.record(result, bet)
                    self.assertEqual(self.counts(), before)
        self.assertEqual(self.controller.snapshot()["status"]["count"], 0)

    def test_invalid_cash_rejected_before_creating_virtual_session(self):
        before = self.counts()
        with self.assertRaises(ValueError):
            self.controller.record("B", "10.00", cash="NaN")
        self.assertEqual(self.counts(), before)

    def test_zero_dollar_bp_observation_remains_valid(self):
        self.controller.record("B", 0)
        self.controller.record("P", "0.00")
        snapshot = self.controller.snapshot()
        self.assertEqual(snapshot["status"]["count"], 2)
        self.assertEqual(Decimal(str(snapshot["state"]["L"])), Decimal("0"))


if __name__ == "__main__":
    unittest.main()
