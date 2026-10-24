"""Regression checks for the isolated 81858-1 planning model."""
import unittest
from decimal import Decimal
from weighted_loss_plan import plan

class PlanningTests(unittest.TestCase):
    def test_twenty_rows_and_first_three(self):
        result = plan("1061.85")
        self.assertEqual(len(result["rows"]), 20)
        self.assertEqual([r["stake"] for r in result["rows"][:3]],
                         [Decimal("15")] * 3)
        self.assertEqual(result["virtual_total"], Decimal("1100.00"))

    def test_goal_scaling_and_invalid_values(self):
        self.assertGreater(plan("2000")["start"], plan("1061.85")["start"])
        self.assertGreater(plan("3000")["recovery"], plan("2000")["recovery"])
        for bad in ("0", "-5", "NaN"):
            with self.assertRaises(ValueError):
                plan(bad)

    def test_recovery_is_not_80_under_current_formula(self):
        result = plan("1061.85")
        self.assertNotEqual(result["recovery"], Decimal("80"))
        self.assertEqual(result["recovery"], Decimal("113.92"))
        # Historical unbounded trial is NOT an approved recovery stake.
        self.assertFalse(result["approved_for_betting"])
        self.assertFalse(result["target_reachable_at_cap"])
        self.assertEqual(result["baseline_recovery"], Decimal("80.00"))
        self.assertEqual(result["loss_total"], Decimal("1064.32"))
        self.assertEqual(result["cap_net_if_all_win"], Decimal("455.68"))
        self.assertEqual(result["status"], "目标暂时无法达到")

if __name__ == "__main__":
    unittest.main()
