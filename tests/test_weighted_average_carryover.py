"""Synthetic carryover check: the weighted average includes real losses and virtual additions.
No original 81858 branch, real database, or installer is used.
"""
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, main
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "core"))
from app_controller import Controller


class WeightedAverageCarryoverTests(TestCase):
    def test_carried_real_loss_and_virtual_target_affect_average_not_real_cash(self):
        with TemporaryDirectory(prefix="81858-carryover-") as folder:
            controller = Controller(Path(folder) / "workspace")
            try:
                controller.record("P", "100")
                controller.record("B", "0")  # B=P resets the current round.
                controller.record("P", "20")
                controller.append_virtual("30", "carryover-virtual")
                before = controller.snapshot()
                self.assertEqual(Decimal(before["state"]["L"]), Decimal("-120"))
                self.assertEqual(Decimal(before["virtual"]["real_round_profit"]), Decimal("-20"))
                self.assertEqual(Decimal(before["display"]["current"]["average"]), Decimal("-50"))
                original_funds = before["funds"]
                original_count = before["status"]["count"]

                controller.set_target_goal("1061.85")
                after = controller.snapshot()
                self.assertEqual(Decimal(after["target_progression"]["planned_target"]), Decimal("0"))
                self.assertEqual(Decimal(after["target_progression"]["manual_target"]), Decimal("30"))
                self.assertEqual(Decimal(after["target_progression"]["effective_real_profit"]), Decimal("-120"))
                self.assertEqual(Decimal(after["target_progression"]["net_shortfall"]), Decimal("150"))
                self.assertEqual(Decimal(after["target_progression"]["net_average"]), Decimal("150"))
                self.assertEqual(Decimal(after["display"]["current"]["average"]), Decimal("-150"))
                # The existing preview uses current-round virtual P/L and must
                # not be silently redefined as the carried-loss average.
                self.assertEqual(Decimal(after["strategy_state"]["I"]), Decimal("-50"))
                self.assertEqual(after["funds"], original_funds)
                self.assertEqual(after["status"]["count"], original_count)
            finally:
                controller.close(False)

    def test_desktop_refresh_uses_same_carryover_aware_average(self):
        source = (ROOT / "desktop_app.py").read_text(encoding="utf-8")
        self.assertIn("data['average']=-live['net_average']", source)


if __name__ == "__main__":
    main()
