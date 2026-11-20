"""B116: 1/2/3 editable stake slots; B115 accounting/road rules unchanged."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "core")]

from six_model_61 import SixModelTracker, validate_stakes
from desktop_app import boot


class PartialSixModelStakes116(unittest.TestCase):
    def test_validation_one_two_three_and_sparse_slots(self):
        self.assertEqual(validate_stakes(["20", "", ""]), ("20", "", ""))
        self.assertEqual(validate_stakes(["20", "40", ""]), ("20", "40", ""))
        self.assertEqual(validate_stakes(["20", "40", "80"]), ("20", "40", "80"))
        self.assertEqual(validate_stakes(["", "20", ""]), ("", "20", ""))
        self.assertEqual(validate_stakes(["20", "", "80"]), ("20", "", "80"))
        self.assertEqual(validate_stakes(["", "", "80"]), ("", "", "80"))
        self.assertEqual(validate_stakes([" 20.50 ", " ", "80.00"]), ("20.5", "", "80"))
        for invalid in (["", "", ""], ["  ", " ", ""],
                        ["20", "nope", ""], ["20", "-1", ""],
                        ["0", "", ""], ["20", "0", ""],
                        ["20", "1.123", ""], ["NaN", "", ""]):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                validate_stakes(invalid)
        with self.assertRaises(ValueError):
            validate_stakes(["20", "40"])

    @staticmethod
    def _ready(model):
        for letter in "BPP":
            model.consume(letter)
        assert model.preview()["pattern"] == "BPP"

    def test_one_slot_reuses_same_amount_without_zero_bet(self):
        model = SixModelTracker(("20", "", ""))
        self._ready(model)
        self.assertEqual(model.preview()["stake"], "20")
        model.consume("P")  # one configured loss completes the cycle
        self.assertEqual(model.preview()["tier_index"], 0)
        self.assertEqual(model.preview()["full_losses"], 1)
        model.consume("P")
        model.consume("P")
        self.assertEqual((model.preview()["pattern"], model.preview()["stake"]), ("PPP", "20"))

    def test_two_slots_cycle_20_40_without_needing_third(self):
        model = SixModelTracker(("20", "40", ""))
        self._ready(model)
        self.assertEqual(model.preview()["stake"], "20")
        model.consume("P")
        self.assertEqual(model.preview()["tier_index"], 1)
        model.consume("P")
        model.consume("P")
        self.assertEqual((model.preview()["pattern"], model.preview()["stake"]), ("PPP", "40"))
        model.consume("P")  # PPP failure pauses, but loss-cycle resets safely
        self.assertEqual(model.preview()["tier_index"], 0)
        self.assertEqual(model.preview()["full_losses"], 1)
        self.assertFalse(model.preview()["active"])
        self.assertEqual(model.preview()["stake"], "")

    def test_sparse_inputs_use_configured_stakes_in_visible_order(self):
        model = SixModelTracker(("", "20", "80"))
        self._ready(model)
        self.assertEqual(model.preview()["stake"], "20")
        model.consume("P")
        model.consume("P")
        model.consume("P")
        self.assertEqual(model.preview()["stake"], "80")

    def test_complete_three_slot_rule_remains_intact(self):
        model = SixModelTracker(("20", "40", "80"))
        self._ready(model)
        model.consume("P")
        self.assertEqual(model.preview()["tier_index"], 1)
        model.consume("P")
        model.consume("P")
        self.assertEqual(model.preview()["stake"], "40")
        self.assertEqual(model.preview()["full_losses"], 0)

    def test_settings_survive_restart_and_original_ledger_is_untouched(self):
        with tempfile.TemporaryDirectory(prefix="zdb116-stakes-") as temp:
            location = Path(temp) / "ZhiDaZhuang81858-B-77"
            controller = boot(location, auto_import=False)
            try:
                before = controller.snapshot()
                self.assertEqual(before["state"]["S"], 0)
                controller.set_six_model_stakes(["20", "", ""])
                saved = controller.snapshot()
                self.assertEqual(tuple(saved["six_model"]["stakes"]), ("20", "", ""))
                self.assertEqual(saved["state"]["S"], 0)
                self.assertEqual(before["funds"], saved["funds"])
            finally:
                controller.close(False)
                controller.workspace.audit.close()
            reopened = boot(location, auto_import=False)
            try:
                state = reopened.snapshot()
                self.assertEqual(tuple(state["six_model"]["stakes"]), ("20", "", ""))
                self.assertEqual(state["state"]["S"], 0)
            finally:
                reopened.close(False)
                reopened.workspace.audit.close()


if __name__ == "__main__":
    unittest.main()
