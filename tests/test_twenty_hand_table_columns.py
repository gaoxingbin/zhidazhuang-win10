"""Regression for the 20-hand detail table's eight aligned columns.

Pure formatting tests; no Tk display, real ledger, or betting action.
"""
import sys
import unittest
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from twenty_hand_table import (
    COLUMN_KEYS, trial_table_values, verified_table_values,
)
from twenty_hand_target import (
    TRIAL_REFERENCE_STAKES, build_twenty_hand_preview,
    money, minimum_recovery_stake, weighted_average_from_row,
)


class TwentyHandTableColumnsTests(unittest.TestCase):
    def test_unverified_trial_shows_cumulative_loss_in_loss_column_only(self):
        self.assertEqual(COLUMN_KEYS, (
            "hand", "stake", "win_net", "virtual",
            "cumulative", "loss", "weighted", "minimum",
        ))
        cumulative = Decimal("0")
        for hand, raw in enumerate(TRIAL_REFERENCE_STAKES, 1):
            stake = money(raw)
            cumulative = money(cumulative + stake)
            with self.subTest(hand=hand):
                values = trial_table_values(hand, stake, cumulative)
                self.assertEqual(len(values), len(COLUMN_KEYS))
                data = dict(zip(COLUMN_KEYS, values))
                self.assertEqual(data["hand"], hand)
                self.assertEqual(Decimal(data["stake"]), stake)
                self.assertEqual(Decimal(data["loss"]), cumulative)
                self.assertEqual(data["win_net"], "未核验")
                self.assertEqual(data["virtual"], "—")
                self.assertEqual(data["cumulative"], "—")
                self.assertEqual(data["weighted"], "—")
                self.assertEqual(data["minimum"], "—")
        self.assertEqual(cumulative, Decimal("458.15"))

    def test_verified_rows_align_win_virtual_loss_and_recovery(self):
        stakes = ["15.00"] * 20
        increments = ["1.00"] * 20
        rows = build_twenty_hand_preview(stakes, increments, "1061.85")
        for row in rows:
            with self.subTest(hand=row.hand):
                values = verified_table_values(row, "1061.85")
                self.assertEqual(len(values), 8)
                data = dict(zip(COLUMN_KEYS, values))
                self.assertEqual(data["hand"], row.hand)
                self.assertEqual(Decimal(data["stake"]), row.actual_stake)
                self.assertEqual(Decimal(data["win_net"]),
                                 money(row.actual_stake * Decimal("0.95")))
                self.assertEqual(Decimal(data["virtual"]), row.virtual_increment)
                self.assertEqual(Decimal(data["cumulative"]), row.virtual_cumulative)
                self.assertEqual(Decimal(data["loss"]), row.actual_loss_if_all_lost)
                self.assertEqual(Decimal(data["weighted"]),
                                 weighted_average_from_row(row, "1061.85"))
                self.assertEqual(Decimal(data["minimum"]),
                                 minimum_recovery_stake(row.actual_loss_if_all_lost, "1061.85"))

    def test_invalid_trial_hand_and_cumulative_are_rejected(self):
        for hand in (0, 21, True, "1"):
            with self.subTest(hand=hand):
                with self.assertRaises(ValueError):
                    trial_table_values(hand, "15", "15")
        with self.assertRaises(ValueError):
            trial_table_values(1, "15", "14")

    def test_desktop_layout_uses_shared_column_formatters(self):
        source = (ROOT / "desktop_layout.py").read_text(encoding="utf-8")
        self.assertIn("values=trial_table_values(hand, stake, cumulative)", source)
        self.assertIn("values=verified_table_values(item, app.expected_profit.get())", source)


if __name__ == "__main__":
    unittest.main()
