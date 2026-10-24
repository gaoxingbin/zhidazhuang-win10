"""Unit tests for the isolated 81858-1 calculator. Run: python -m unittest tests.test_twenty_hand_target"""
import unittest
from decimal import Decimal
from twenty_hand_target import (
    money, scale_reference, weighted_average_loss,
    build_twenty_hand_preview, validate_reference,
)


class TwentyHandTargetTests(unittest.TestCase):
    def test_reference_average_is_80(self):
        self.assertEqual(weighted_average_loss("458.15", "1061.85"), Decimal("80.00"))

    def test_reference_target_scales(self):
        ref = scale_reference("1061.85")
        self.assertEqual(ref["minimum_stake"], Decimal("15.00"))
        self.assertEqual(ref["reference_recovery_stake"], Decimal("80.00"))

    def test_double_target(self):
        scaled = scale_reference(Decimal("2123.70"))
        self.assertEqual(scaled["minimum_stake"], Decimal("30.00"))
        self.assertEqual(scaled["reference_recovery_stake"], Decimal("160.00"))

    def test_twenty_rows_preserve_real_and_virtual_separation(self):
        stakes = ["15"] * 3 + ["20"] * 17
        virtual = ["0"] * 19 + ["450"]
        rows = build_twenty_hand_preview(stakes, virtual, "1061.85")
        self.assertEqual(len(rows), 20)
        self.assertEqual(rows[2].actual_loss_if_all_lost, money("45"))
        self.assertEqual(rows[-1].actual_loss_if_all_lost, money("385"))
        self.assertEqual(rows[-1].virtual_cumulative, money("450"))

    def test_mismatched_reference_must_fail_validation(self):
        result = validate_reference(["15"] * 20, ["0"] * 20)
        self.assertFalse(result["valid"])
        self.assertEqual(result["calculated_loss"], money("300"))

    def test_invalid_target(self):
        with self.assertRaises(ValueError):
            scale_reference("0")
        with self.assertRaises(ValueError):
            build_twenty_hand_preview(["15"], ["0"], "1061.85")


if __name__ == "__main__":
    unittest.main()
