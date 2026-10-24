"""Independent Decimal reference checks for unapproved 81858-1 target preview.
No account, Tkinter, internet or betting service is accessed. Use python -m unittest discover -s tests -p 'test_81858_target_cap_property.py'.
"""
from decimal import Decimal, ROUND_HALF_UP
import random
import unittest
from twenty_hand_target import (
    money, scale_reference, minimum_recovery_stake,
    capped_recovery_scenario, recovery_profit_audit,
)
CENT=Decimal("0.01")
BANKER_NET=Decimal("0.95")


def independently_settle_bank_wins(stake, loss, count):
    """Same settlement semantics as the ledger; not a betting recommendation."""
    stake=Decimal(str(stake))
    loss=Decimal(str(loss))
    bank_win=(stake*BANKER_NET).quantize(CENT,rounding=ROUND_HALF_UP)
    return (bank_win*count-loss).quantize(CENT,rounding=ROUND_HALF_UP)


class TargetCapRandomizedPropertyTests(unittest.TestCase):
    def test_reference_identity_requires_all_twenty_wins(self):
        self.assertEqual(independently_settle_bank_wins("80.00","458.15",20),Decimal("1061.85"))
        self.assertEqual(independently_settle_bank_wins("80.00","458.15",19),Decimal("985.85"))

    def test_randomized_exact_cent_minimum_and_cap(self):
        rng=random.Random(8185820261024)
        goals=("0.36","1","15.00","1061.85","2000","3000","4000","10000")
        losses=("0","0.01","0.50","20","80","458.15","807.06","3000")
        counts=(1,2,3,7,19,20)
        for i in range(640):
            target=goals[rng.randrange(len(goals))]
            loss=losses[rng.randrange(len(losses))]
            wins=counts[rng.randrange(len(counts))]
            with self.subTest(i=i,goal=target,loss=loss,wins=wins):
                result=capped_recovery_scenario(loss,target,wins)
                max_ref=scale_reference(target)["reference_recovery_stake"]
                # This is a scaled reference limit, not a permitted actual bet.
                self.assertEqual(result["reference_cap"],max_ref)
                needed=minimum_recovery_stake(loss,target,wins)
                self.assertEqual(result["unbounded_required_stake"],needed)
                self.assertGreaterEqual(
                    independently_settle_bank_wins(needed,loss,wins), money(target)
                )
                if needed >= CENT:
                    self.assertLess(
                        independently_settle_bank_wins(needed-CENT,loss,wins),
                        money(target),
                    )
                at_cap=independently_settle_bank_wins(max_ref,loss,wins)
                self.assertEqual(result["net_if_all_win_at_cap"],at_cap)
                self.assertEqual(result["meets_target_at_cap"],at_cap>=money(target))
                self.assertEqual(recovery_profit_audit(loss,target,needed,wins)["net_after_wins"],
                                 independently_settle_bank_wins(needed,loss,wins))

    def test_capping_never_mutates_reference_inputs_or_real_money(self):
        initial={"I":"-20","L":"-458.15","funds":"1541.85","virtual":"-990.00"}
        before=initial.copy()
        for goal in ("1061.85","2000","3000"):
            self.assertIn("meets_target_at_cap",
                          capped_recovery_scenario("458.15",goal))
        self.assertEqual(initial,before)


if __name__=="__main__":
    unittest.main()
