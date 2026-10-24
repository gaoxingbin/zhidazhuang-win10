"""Read-only feasibility and settlement regressions for 81858-1.

Synthetic mathematical scenarios only; never connects to a casino, modifies
a real ledger, or certifies Windows 10 or an installer.
"""
import sys
import unittest
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))
from target_progression import build_plan

CENT = Decimal("0.01")


def settled(value):
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


class ProgressionFeasibilityTests(unittest.TestCase):
    def test_small_goals_explicitly_report_unreachable(self):
        # Cent-level rounding and the scaled $80 cap can make small goals
        # mathematically impossible even under the all-win assumption.
        for goal in ("0.36", "15.00"):
            with self.subTest(goal=goal):
                plan = build_plan(goal)
                self.assertFalse(plan["target_reachable_at_cap"])
                self.assertLess(plan["cap_net_if_all_win"], plan["target"])
                self.assertLess(plan["difference_from_target"], Decimal("0"))
                self.assertIn("无法达到", plan["status"])
                self.assertEqual(plan["recovery"], plan["baseline_recovery"])
                self.assertFalse(plan["approved_for_betting"])

    def test_reference_identity_and_scaled_goal_settlement(self):
        for goal in ("1061.85", "2000", "3000", "4000"):
            with self.subTest(goal=goal):
                plan = build_plan(goal)
                self.assertEqual(len(plan["rows"]), 20)
                self.assertEqual(plan["rows"][-1]["loss_total"], plan["loss_total"])
                self.assertEqual(plan["rows"][-1]["virtual_total"], plan["target"])
                self.assertTrue(plan["target_reachable_at_cap"])
                self.assertFalse(plan["approved_for_betting"])
                self.assertLessEqual(plan["recovery"], plan["baseline_recovery"])
                independent_net = settled(
                    settled(plan["recovery"] * Decimal("0.95")) * 20
                    - plan["loss_total"]
                )
                self.assertEqual(independent_net, plan["cap_net_if_all_win"])
                self.assertEqual(
                    independent_net - plan["target"], plan["difference_from_target"]
                )
        baseline = build_plan("1061.85")
        self.assertEqual(baseline["loss_total"], Decimal("458.15"))
        self.assertEqual(baseline["recovery"], Decimal("80.00"))
        self.assertEqual(baseline["cap_net_if_all_win"], Decimal("1061.85"))

    def test_every_row_tracks_actual_loss_separately_from_virtual(self):
        for goal in ("0.36", "1061.85", "2000"):
            plan = build_plan(goal)
            prior_loss = Decimal("0")
            prior_virtual = Decimal("0")
            for number, row in enumerate(plan["rows"], 1):
                with self.subTest(goal=goal, hand=number):
                    self.assertEqual(row["hand"], number)
                    self.assertGreater(row["stake"], Decimal("0"))
                    self.assertLessEqual(row["stake"], plan["baseline_recovery"])
                    self.assertEqual(row["win_net"], settled(row["stake"] * Decimal("0.95")))
                    self.assertEqual(row["loss_total"], settled(prior_loss + row["stake"]))
                    self.assertEqual(row["virtual_total"], prior_virtual + row["added"])
                    self.assertGreaterEqual(row["added"], Decimal("0"))
                    prior_loss, prior_virtual = row["loss_total"], row["virtual_total"]
            self.assertEqual(prior_virtual, plan["target"])


    def test_ui_shows_unreachable_status_and_shortfall(self):
        # A cap-limited failure must not look like a successful preview.
        # This checks source wiring only, not native Tk execution.
        source = (ROOT / "desktop_layout.py").read_text(encoding="utf-8")
        self.assertIn("result['difference_from_target']", source)
        self.assertIn("result['target_reachable_at_cap']", source)
        self.assertIn("result['status']", source)


if __name__ == "__main__":
    unittest.main()
