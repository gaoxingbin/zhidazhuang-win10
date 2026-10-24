"""Unit tests for the isolated 81858-1 calculator. Run: python -m unittest tests.test_twenty_hand_target"""
import unittest
from decimal import Decimal
from twenty_hand_target import (
    money, scale_reference, weighted_average_loss,
    build_twenty_hand_preview, validate_reference,
)


class TwentyHandTargetTests(unittest.TestCase):
    def test_boolean_hand_counts_are_rejected_not_treated_as_one(self):
        from twenty_hand_target import (
            weighted_average_loss, minimum_recovery_stake,
            recovery_profit_audit, twenty_hand_loss_scenario,
        )
        for func, args in (
            (weighted_average_loss, ("458.15", "1061.85", True)),
            (minimum_recovery_stake, ("458.15", "1061.85", True)),
            (recovery_profit_audit, ("458.15", "1061.85", "80", True)),
            (twenty_hand_loss_scenario, ("458.15", "1061.85", True)),
        ):
            with self.subTest(function=func.__name__):
                with self.assertRaises(ValueError):
                    func(*args)

    def test_cumulative_real_loss_survives_round_reset_and_ignores_virtual(self):
        from twenty_hand_target import cumulative_real_loss
        self.assertEqual(cumulative_real_loss({"I": "0", "L": "-150.25"}), Decimal("150.25"))
        self.assertEqual(cumulative_real_loss({"I": "-80", "L": "20.00"}), Decimal("0.00"))
        self.assertEqual(cumulative_real_loss({"I": "-30", "L": "-40", "virtual": {"profit": "-900"}}),
                         Decimal("40.00"))
        with self.assertRaises(ValueError):
            cumulative_real_loss({"I": "-20"})
        with self.assertRaises(ValueError):
            cumulative_real_loss({"L": "NaN"})

    def test_weighted_average_ignores_virtual_additions(self):
        from twenty_hand_target import HandRow, weighted_average_from_row
        a = HandRow(1, Decimal("0"), Decimal("0"), Decimal("15"), Decimal("15"))
        b = HandRow(1, Decimal("500"), Decimal("500"), Decimal("15"), Decimal("15"))
        self.assertEqual(weighted_average_from_row(a, "1061.85"),
                         weighted_average_from_row(b, "1061.85"))

    def test_weighted_average_matches_manual_formula_for_varied_losses(self):
        from twenty_hand_target import weighted_average_loss
        cases = [
            ("0", "1061.85", Decimal("55.89")),
            ("458.15", "1061.85", Decimal("80.00")),
            ("458.15", "2123.70", Decimal("135.89")),
            ("100", "2000", Decimal("110.53")),
        ]
        for loss, target, expected in cases:
            with self.subTest(loss=loss, target=target):
                self.assertEqual(weighted_average_loss(loss, target), expected)

    def test_rounded_average_can_underrecover_by_one_cent(self):
        from twenty_hand_target import (weighted_average_loss, minimum_recovery_stake,
                                        recovery_profit_audit)
        loss, target = "458.15", "1061.86"
        rounded = weighted_average_loss(loss, target)
        minimum = minimum_recovery_stake(loss, target)
        self.assertEqual(rounded, Decimal("80.00"))
        self.assertEqual(minimum, Decimal("80.01"))
        self.assertFalse(recovery_profit_audit(loss, target, rounded)["meets_target"])
        self.assertTrue(recovery_profit_audit(loss, target, minimum)["meets_target"])

    def test_original_trial_schedule_totals_458_15_without_approval(self):
        from twenty_hand_target import trial_reference_audit, TRIAL_REFERENCE_STAKES
        result = trial_reference_audit()
        self.assertEqual(result["count"], 20)
        self.assertEqual(result["total"], Decimal("458.15"))
        self.assertTrue(result["matches_spoken_total"])
        self.assertFalse(result["source_approved"])
        self.assertEqual(TRIAL_REFERENCE_STAKES[16], "26.04")

    def test_all_twenty_trial_loss_prefixes_are_arithmetically_consistent_not_approved(self):
        from twenty_hand_target import (TRIAL_REFERENCE_STAKES, trial_reference_audit,
                                        minimum_recovery_stake, recovery_profit_audit)
        from itertools import accumulate
        stakes = [Decimal(value) for value in TRIAL_REFERENCE_STAKES]
        self.assertEqual(stakes[:3], [Decimal("15.00")] * 3)
        self.assertEqual(len(stakes), 20)
        self.assertEqual(trial_reference_audit()["source_approved"], False)
        for hand, loss in enumerate(accumulate(stakes), start=1):
            with self.subTest(hand=hand):
                self.assertEqual(loss, sum(stakes[:hand]))
                recovery = minimum_recovery_stake(loss, "1061.85")
                self.assertTrue(recovery_profit_audit(loss, "1061.85", recovery)["meets_target"])
                self.assertLess(recovery_profit_audit(loss, "1061.85", recovery)["net_after_wins"] -
                                Decimal("1061.85"), Decimal("0.20"))
        self.assertEqual(sum(stakes), Decimal("458.15"))
        self.assertEqual(minimum_recovery_stake(sum(stakes), "1061.85"), Decimal("80.00"))

    def test_reference_eighty_is_conditional_not_twenty_realized_wins(self):
        from twenty_hand_target import recovery_profit_audit
        # 80 is a per-hand hypothetical recovery stake for TWENTY future banker wins.
        # It is not the mean of the preceding twenty stakes or a guaranteed profit.
        self.assertNotEqual(sum(map(Decimal, (
            "15.00", "15.00", "15.00", "16.96", "18.33",
            "19.33", "20.18", "20.91", "21.55", "22.13",
            "22.65", "23.13", "23.56", "23.97", "24.39",
            "23.66", "26.04", "28.28", "30.41", "47.67"
        ))) / Decimal(20), Decimal("80"))
        self.assertFalse(recovery_profit_audit("458.15", "1061.85", "80", 19)["meets_target"])
        self.assertTrue(recovery_profit_audit("458.15", "1061.85", "80", 20)["meets_target"])

    def test_twenty_trial_prefixes_reset_without_reusing_history(self):
        from twenty_hand_target import (TRIAL_REFERENCE_STAKES, next_reference_hand,
                                        weighted_average_loss, minimum_recovery_stake)
        from itertools import accumulate
        amounts = [Decimal(v) for v in TRIAL_REFERENCE_STAKES]
        for recorded, loss in enumerate(accumulate(amounts), 1):
            with self.subTest(recorded=recorded):
                self.assertEqual(next_reference_hand(recorded),
                                 recorded + 1 if recorded < 20 else None)
                self.assertEqual(weighted_average_loss(loss, "1061.85"),
                                 ((loss + Decimal("1061.85")) / Decimal("19")).quantize(Decimal("0.01")))
                self.assertGreaterEqual(minimum_recovery_stake(loss, "1061.85"),
                                        weighted_average_loss(loss, "1061.85"))
        # The next round starts at hand 1, regardless of lifetime record count.
        self.assertEqual(next_reference_hand(0), 1)
        self.assertIsNone(next_reference_hand(20))

    def test_reference_average_is_80(self):
        self.assertEqual(weighted_average_loss("458.15", "1061.85"), Decimal("80.00"))

    def test_reference_target_scales(self):
        ref = scale_reference("1061.85")
        self.assertEqual(ref["minimum_stake"], Decimal("15.00"))
        self.assertEqual(ref["reference_recovery_stake"], Decimal("80.00"))

    def test_tiny_positive_target_cannot_show_zero_cent_starting_stake(self):
        # A target may be positive yet round the first proportional bet to 0.
        for value in ("0.01", "0.10", "0.35"):
            with self.subTest(target=value):
                with self.assertRaisesRegex(ValueError, "起注不足0.01"):
                    scale_reference(value)
        self.assertEqual(scale_reference("0.36")["minimum_stake"], Decimal("0.01"))
        self.assertEqual(scale_reference("2000")["minimum_stake"], Decimal("28.25"))

    def test_target_rejects_subcent_precision(self):
        for value in ("2000.001", "0.001", "1.000"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    scale_reference(value)
        self.assertEqual(scale_reference("2000.01")["target"], Decimal("2000.01"))

    def test_malformed_target_reports_validation_error(self):
        for value in ("", " ", "abc", "$2000", None, "NaN", "Infinity"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    scale_reference(value)

    def test_huge_amount_is_handled_as_validation_error(self):
        from twenty_hand_target import money
        for value in ("1e100000", "9" * 100):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    money(value)
                with self.assertRaises(ValueError):
                    scale_reference(value)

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


    def test_recovery_scenario_is_read_only_and_bounded(self):
        from twenty_hand_target import twenty_hand_loss_scenario
        result = twenty_hand_loss_scenario("458.15", "1061.85", 20)
        self.assertEqual(result["reference_stake"], Decimal("80.00"))
        self.assertEqual(result["realized_loss"], Decimal("458.15"))
        with self.assertRaises(ValueError):
            twenty_hand_loss_scenario("458.15", "1061.85", 21)

    def test_negative_real_loss_or_target_cannot_enter_recovery_scenario(self):
        from twenty_hand_target import twenty_hand_loss_scenario
        for loss, target in (("-1", "1061.85"), ("458.15", "-1")):
            with self.subTest(loss=loss, target=target):
                with self.assertRaisesRegex(ValueError, "不能为负数"):
                    twenty_hand_loss_scenario(loss, target, 20)
        self.assertEqual(twenty_hand_loss_scenario("0", "0", 1)["reference_stake"],
                         Decimal("0.00"))

    def test_manual_trial_uses_same_zero_cent_guard_as_target_preview(self):
        from pathlib import Path
        ui = (Path(__file__).resolve().parents[1] / "desktop_layout.py").read_text(encoding="utf-8")
        trial = ui.split("def show_trial_reference_rows():", 1)[1].split("def clear_target_rows():", 1)[0]
        self.assertIn("scale_reference(app.expected_profit.get())", trial)
        self.assertNotIn("factor=ratio_for_target(", trial)
        with self.assertRaisesRegex(ValueError, "起注不足0.01"):
            scale_reference("0.35")

    def test_settled_profit_is_not_misclassified_as_loss(self):
        from twenty_hand_target import settled_round_loss
        from decimal import Decimal
        self.assertEqual(settled_round_loss('125.30'), Decimal('0.00'))
        self.assertEqual(settled_round_loss('0'), Decimal('0.00'))
        self.assertEqual(settled_round_loss('-410.25'), Decimal('410.25'))
        with self.assertRaises(ValueError):
            settled_round_loss('nan')

    def test_target_2000_scales_proportionally(self):
        result = scale_reference("2000")
        self.assertEqual(result["minimum_stake"], Decimal("28.25"))
        self.assertEqual(result["reference_recovery_stake"], Decimal("150.68"))


    def test_verified_rows_block_unverified_template(self):
        from twenty_hand_target import verified_scaled_rows
        with self.assertRaises(ValueError):
            verified_scaled_rows(["15"] * 20, ["0"] * 20, "2000")

    def test_verified_rows_scale_and_keep_accounts_separate(self):
        from twenty_hand_target import verified_scaled_rows
        # Synthetic audited fixture, not an approved production staking plan.
        stakes = ["15"] * 3 + ["16.50"] + ["15"] * 15 + ["171.65"]
        virtual = ["0"] * 19 + ["450"]
        rows = verified_scaled_rows(stakes, virtual, "2123.70", source_approved=True)
        self.assertEqual(len(rows), 20)
        self.assertEqual(rows[-1].actual_loss_if_all_lost, Decimal("916.30"))
        self.assertEqual(rows[-1].virtual_cumulative, Decimal("900.00"))
        self.assertEqual(rows[0].actual_stake, Decimal("30.00"))


    def test_invalid_nonfinite_money_rejected(self):
        from twenty_hand_target import money, weighted_average_loss
        for value in ("NaN", "Infinity", "-Infinity"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    money(value)
        with self.assertRaises(ValueError):
            weighted_average_loss("10", "20", 1.5)


    def test_zero_stake_is_not_valid(self):
        from twenty_hand_target import verified_scaled_rows
        with self.assertRaises(ValueError):
            verified_scaled_rows(["0"] + ["15"] * 19, ["0"] * 20, "1061.85")

    def test_scaled_preview_does_not_change_input_arrays(self):
        from twenty_hand_target import build_twenty_hand_preview
        stakes = ["15"] * 20
        virtual = ["300"] * 20
        original_stakes, original_virtual = stakes[:], virtual[:]
        rows = build_twenty_hand_preview(stakes, virtual, "2123.70")
        self.assertEqual(rows[0].actual_stake, Decimal("30.00"))
        self.assertEqual(stakes, original_stakes)
        self.assertEqual(virtual, original_virtual)


    def test_recovery_profit_audit_reference(self):
        from twenty_hand_target import recovery_profit_audit
        audit = recovery_profit_audit("458.15", "1061.85", "80", 20)
        self.assertEqual(audit["net_after_wins"], Decimal("1061.85"))
        self.assertTrue(audit["meets_target"])
        self.assertEqual(audit["difference_from_target"], Decimal("0.00"))

    def test_recovery_profit_audit_rejects_shortfall(self):
        from twenty_hand_target import recovery_profit_audit
        audit = recovery_profit_audit("458.15", "1061.85", "79.99", 20)
        self.assertFalse(audit["meets_target"])
        self.assertEqual(audit["difference_from_target"], Decimal("-0.20"))


    def test_each_banker_win_commission_rounds_to_cents(self):
        from twenty_hand_target import recovery_profit_audit, minimum_recovery_stake
        # A 1-cent winning stake settles to 1 cent each time: 20 wins = 20 cents.
        audit = recovery_profit_audit("0", "0.01", "0.01", 20)
        self.assertEqual(audit["net_after_wins"], Decimal("0.20"))
        self.assertEqual(minimum_recovery_stake("0", "0.01", 20), Decimal("0.01"))
        # 79.99 * 0.95 = 75.9905, settled to 75.99 each hand.
        audit = recovery_profit_audit("458.15", "1061.85", "79.99", 20)
        self.assertEqual(audit["net_after_wins"], Decimal("1061.65"))
        self.assertFalse(audit["meets_target"])
        self.assertEqual(minimum_recovery_stake("458.15", "1061.85", 20), Decimal("80.00"))

    def test_minimum_recovery_stake_ceil_and_audit(self):
        from twenty_hand_target import minimum_recovery_stake, recovery_profit_audit
        self.assertEqual(minimum_recovery_stake("458.15", "1061.85"), Decimal("80.00"))
        stake = minimum_recovery_stake("458.15", "1061.86")
        self.assertEqual(stake, Decimal("80.01"))
        self.assertTrue(recovery_profit_audit("458.15", "1061.86", stake)["meets_target"])


    def test_target_2000_rounded_scenario_recovery(self):
        from twenty_hand_target import (unverified_trial_loss, minimum_recovery_stake,
                                        recovery_profit_audit)
        info = scale_reference("2000")
        loss = unverified_trial_loss(info["target"])
        self.assertEqual(loss, Decimal("862.93"))
        stake = minimum_recovery_stake(loss, info["target"])
        audit = recovery_profit_audit(loss, info["target"], stake)
        self.assertTrue(audit["meets_target"])
        self.assertLess(audit["net_after_wins"] - info["target"], Decimal("0.19"))


    def test_unapproved_trial_summary_matches_sum_of_twenty_rounded_rows(self):
        from twenty_hand_target import (
            unverified_trial_loss, TRIAL_REFERENCE_STAKES,
            build_twenty_hand_preview, money, ratio_for_target,
        )
        expected={"1061.85":"458.15", "2000":"862.93",
                  "3000":"1294.40", "4000":"1725.87", "0.36":"0.21"}
        for target,total in expected.items():
            with self.subTest(target=target):
                rows=build_twenty_hand_preview(TRIAL_REFERENCE_STAKES,["0"]*20,target)
                self.assertEqual(len(rows),20)
                self.assertEqual(rows[-1].actual_loss_if_all_lost,Decimal(total))
                self.assertEqual(unverified_trial_loss(target),Decimal(total))
        # The former bulk-rounding code is wrong for these cases.
        for target in ("3000","4000","0.36"):
            self.assertNotEqual(
                unverified_trial_loss(target),
                money(Decimal("458.15")*ratio_for_target(target)),
            )

    def test_target_window_uses_exact_twenty_row_sum_not_bulk_rounding(self):
        from pathlib import Path
        layout=(Path(__file__).resolve().parents[1]/"desktop_layout.py").read_text(encoding="utf-8")
        snippet=layout.split("    def update_target_preview(*_):",1)[1].split("    app.expected_profit.trace_add(",1)[0]
        self.assertIn("scenario_loss=unverified_trial_loss(info['target'])",snippet)
        self.assertNotIn("scenario_loss=money(info['ratio']*Decimal('458.15'))",snippet)

    def test_current_round_hand_index_and_reset(self):
        from twenty_hand_target import next_reference_hand
        self.assertEqual(next_reference_hand(0), 1)
        self.assertEqual(next_reference_hand(18), 19)
        self.assertEqual(next_reference_hand(19), 20)
        self.assertIsNone(next_reference_hand(20))
        self.assertEqual(next_reference_hand(0), 1)
        for bad in (-1, 1.5, True, "19"):
            with self.assertRaises(ValueError):
                next_reference_hand(bad)


    def test_matching_total_with_wrong_first_three_is_rejected(self):
        from twenty_hand_target import verified_scaled_rows
        # Same total $458.15, but the first stake violates the known $15 rule.
        stakes = ["16.00", "15.00", "15.00"] + ["20.00"] * 16 + ["92.15"]
        self.assertEqual(sum(map(Decimal, stakes)), Decimal("458.15"))
        with self.assertRaisesRegex(ValueError, "前3口"):
            verified_scaled_rows(stakes, ["0"] * 20, "1061.85", source_approved=True)


    def test_matching_total_but_fourth_stake_wrong_is_rejected(self):
        from twenty_hand_target import verified_scaled_rows
        stakes = ["15", "15", "15", "20"] + ["20"] * 15 + ["93.15"]
        self.assertEqual(sum(map(Decimal, stakes)), Decimal("458.15"))
        with self.assertRaisesRegex(ValueError, "第4口"):
            verified_scaled_rows(stakes, ["0"] * 20, "1061.85", source_approved=True)


    def test_source_approval_required_even_when_math_matches(self):
        from twenty_hand_target import verified_scaled_rows
        stakes = ["15"] * 3 + ["16.50"] + ["15"] * 15 + ["171.65"]
        with self.assertRaisesRegex(ValueError, "来源未经人工批准"):
            verified_scaled_rows(stakes, ["0"] * 20, "1061.85")



class CappedRecoveryScenarioTests(unittest.TestCase):
    def test_reference_twenty_losses_at_eighty_ceiling(self):
        from twenty_hand_target import capped_recovery_scenario
        result = capped_recovery_scenario("458.15", "1061.85")
        self.assertEqual(result["reference_cap"], Decimal("80.00"))
        self.assertEqual(result["unbounded_required_stake"], Decimal("80.00"))
        self.assertEqual(result["net_if_all_win_at_cap"], Decimal("1061.85"))
        self.assertTrue(result["meets_target_at_cap"])

    def test_extra_actual_loss_cannot_force_over_ceiling(self):
        from twenty_hand_target import capped_recovery_scenario
        result = capped_recovery_scenario("807.06", "1061.85")
        self.assertEqual(result["reference_cap"], Decimal("80.00"))
        self.assertGreater(result["unbounded_required_stake"], Decimal("80.00"))
        self.assertFalse(result["meets_target_at_cap"])
        self.assertEqual(result["status"], "目标暂时无法达到")
        self.assertEqual(result["net_if_all_win_at_cap"], Decimal("712.94"))

    def test_goal_2000_cap_scales_with_reference_instead_of_using_80_hard(self):
        from twenty_hand_target import capped_recovery_scenario
        result = capped_recovery_scenario("20.00", "2000")
        self.assertEqual(result["reference_cap"], Decimal("150.68"))
        self.assertEqual(result["unbounded_required_stake"], Decimal("106.32"))
        self.assertTrue(result["meets_target_at_cap"])

    def test_large_real_loss_without_any_virtual_increments_is_unattainable(self):
        from twenty_hand_target import capped_recovery_scenario
        result = capped_recovery_scenario("3000", "1061.85")
        self.assertEqual(result["reference_cap"], Decimal("80.00"))
        self.assertFalse(result["meets_target_at_cap"])
        self.assertEqual(result["net_if_all_win_at_cap"], Decimal("-1480.00"))

    def test_rejects_malformed_and_zero_targets_without_accounts(self):
        from twenty_hand_target import capped_recovery_scenario
        for loss, goal, wins in (("-1", "1061.85", 20),
                                 ("20", "0", 20), ("20", "2000.001", 20),
                                 ("20", "2000", 0), ("20", "2000", True)):
            with self.subTest(loss=loss, goal=goal, wins=wins):
                with self.assertRaises(ValueError):
                    capped_recovery_scenario(loss, goal, wins)


if __name__ == "__main__":
    unittest.main()
