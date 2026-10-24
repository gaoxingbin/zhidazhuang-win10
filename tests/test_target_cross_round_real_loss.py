"""81858-1: cross-round historical loss, mixed results and virtual isolation.

These are synthetic temporary-database regressions, not a Windows 10 client
certificate and not a promise that a hypothetical all-win recovery occurs.
"""
import sys
import tempfile
import unittest
from decimal import Decimal as D
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))

from app_controller import Controller
from twenty_hand_target import minimum_recovery_stake


class TargetCrossRoundRealLossTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.controller = Controller(Path(self.temp.name) / "synthetic")
        self.controller.set_target_goal("1061.85")

    def tearDown(self):
        try:
            self.controller.close(False)
        finally:
            self.temp.cleanup()

    def test_prior_real_loss_survives_round_reset_in_recovery_reference(self):
        c = self.controller
        c.record("P", "100")
        settled = c.record("B", "100")
        self.assertEqual(D(str(settled["state"]["F"])), 0)
        self.assertEqual(D(str(settled["state"]["L"])), D("-5.00"))
        for _ in range(3):
            c.record("P", "15")
        view = c.snapshot()
        live = view["target_progression"]
        self.assertEqual(D(str(view["state"]["L"])), D("-50.00"))
        self.assertEqual(D(view["virtual"]["real_round_profit"]), D("-45.00"))
        self.assertEqual(D(live["effective_real_profit"]), D("-50.00"))
        self.assertEqual(D(live["realized_loss"]), D("50.00"))
        self.assertEqual(D(live["planned_target"]), D("3.30"))
        self.assertEqual(D(live["required_stake"]),
                         minimum_recovery_stake("0", "53.30", 3))
        self.assertEqual(D(str(view["funds"])), D("1950.00"))

    def test_manual_virtual_target_and_cash_never_enter_real_loss(self):
        c = self.controller
        for _ in range(3):
            c.record("P", "15")
        before = c.snapshot()
        events_before = c.ledger.store.db.execute(
            "SELECT COUNT(*) FROM events").fetchone()[0]
        view = c.append_virtual("25.00")
        self.assertEqual(c.ledger.store.db.execute(
            "SELECT COUNT(*) FROM events").fetchone()[0], events_before)
        self.assertEqual(view["state"], before["state"])
        self.assertEqual(view["funds"], before["funds"])
        self.assertEqual(D(view["target_progression"]["planned_target"]), D("3.30"))
        self.assertEqual(D(view["target_progression"]["manual_target"]), D("25.00"))
        self.assertEqual(D(view["target_progression"]["effective_target"]), D("28.30"))
        self.assertEqual(D(view["target_progression"]["realized_loss"]), D("45.00"))
        self.assertEqual(D(view["virtual"]["profit"]), D("-73.30"))
        cash_view = c.record(None, cash="100")
        self.assertEqual(D(str(cash_view["funds"])), D("2055.00"))
        self.assertEqual(D(cash_view["target_progression"]["realized_loss"]), D("45.00"))
        self.assertEqual(D(cash_view["target_progression"]["effective_target"]), D("28.30"))

    def test_mixed_results_preserve_peak_once_then_reset_on_zero(self):
        c = self.controller
        for _ in range(4):
            c.record("P", "15")
        self.assertEqual(D(c.snapshot()["target_progression"]["planned_target"]), D("6.60"))
        c.record("B", "15")
        self.assertEqual(D(c.snapshot()["target_progression"]["planned_target"]), D("6.60"))
        c.record("P", "15")
        self.assertEqual(D(c.snapshot()["target_progression"]["planned_target"]), D("6.60"))
        for _ in range(4):
            c.record("B", "15")
        at_zero = c.snapshot()
        self.assertEqual(int(at_zero["state"]["F"]), 0)
        self.assertEqual(D(at_zero["target_progression"]["planned_target"]), 0)
        self.assertEqual(at_zero["target_goal"], "1061.85")
        for _ in range(3):
            c.record("P", "15")
        new_round = c.snapshot()
        self.assertEqual(D(new_round["target_progression"]["planned_target"]), D("3.30"))
        self.assertEqual(c.ledger.store.db.execute(
            "SELECT COUNT(*) FROM virtual_entries").fetchone()[0], 0)


if __name__ == "__main__":
    unittest.main()
