"""Read-only four-checkpoint virtual allocation regression.

These are provisional UI-preview arithmetic checks, NOT authorization to
write virtual ledger events or a verified user-approved betting schedule.
The four amounts are independent additions; at a 1000 goal their total is
1100, not 1000. Changing that business rule requires a separate review.
"""
import inspect
import sys
import unittest
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from virtual_profit_allocation import allocation_rows, attach_allocation_panel


class VirtualProfitPreviewTests(unittest.TestCase):
    def test_four_independent_reference_additions(self):
        self.assertEqual(
            allocation_rows("1000"),
            [(5, Decimal("5.00"), Decimal("5.00")),
             (10, Decimal("25.00"), Decimal("30.00")),
             (15, Decimal("70.00"), Decimal("100.00")),
             (20, Decimal("1000.00"), Decimal("1100.00"))],
        )

    def test_scale_preserves_checkpoints(self):
        self.assertEqual(
            allocation_rows("2000"),
            [(5, Decimal("10.00"), Decimal("10.00")),
             (10, Decimal("50.00"), Decimal("60.00")),
             (15, Decimal("140.00"), Decimal("200.00")),
             (20, Decimal("2000.00"), Decimal("2200.00"))],
        )

    def test_each_increment_rounded_before_accumulation(self):
        rows = allocation_rows("1234.56")
        self.assertEqual([r[1] for r in rows],
                         [Decimal("6.17"), Decimal("30.86"),
                          Decimal("86.42"), Decimal("1234.56")])
        self.assertEqual(rows[-1][2], sum((r[1] for r in rows), Decimal("0")))

    def test_invalid_values_fail_closed(self):
        for bad in ("", "abc", "0", "-1", "NaN", "Infinity",
                    "-Infinity", None, "1e99999", "0.0001", "1e-99999"):
            with self.subTest(value=repr(bad)), self.assertRaises(ValueError):
                allocation_rows(bad)

    def test_panel_explains_it_is_not_a_ledger_write(self):
        source = inspect.getsource(attach_allocation_panel)
        self.assertIn("仅供试算，不自动记账", source)
        self.assertIn("不自动追加或改动账户", source)
        self.assertNotIn("append_virtual(", source)
        self.assertNotIn("record(", source)


if __name__ == "__main__":
    unittest.main()
