"""Seeded mixed B/P ledger oracle, including real/virtual isolation.

Uses only newly created temporary profiles. Complements (does not replace)
the 3-million-hand all-B and deterministic 4B/1P capacity tests: those
patterns rarely or never exercise B=P round resets. This is NOT a Windows 10
physical-client certificate or an assertion of gambling profitability.
"""
import random
import sys
import tempfile
import unittest
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "core"))
from app_controller import Controller

CENT = Decimal("0.01")
STAKES = ("0", "0.01", "0.03", "1.01", "12.34", "15", "80", "100.05")


class MixedRoundOracleTests(unittest.TestCase):
    def test_seeded_round_resets_commission_cash_and_virtual_separation(self):
        for seed in (7, 17, 31, 53, 97, 151):
            with self.subTest(seed=seed), tempfile.TemporaryDirectory() as folder:
                c = Controller(Path(folder) / "synthetic")
                try:
                    rng = random.Random(seed)
                    count = banker = round_number = previous_diff = 0
                    historical_diff = 0
                    historical_profit = Decimal("0")
                    cumulative_round_profit = Decimal("0")
                    cash_total = Decimal("0")
                    virtual_entries = 0
                    automatic_resets = 0
                    for hand in range(1, 181):
                        outcome = "P" if rng.random() < 0.55 else "B"
                        stake = Decimal(rng.choice(STAKES))
                        manual = hand % 31 == 0
                        delta = ((stake * Decimal("0.95")).quantize(
                            CENT, rounding=ROUND_HALF_UP)
                            if outcome == "B" else -stake)
                        restart = previous_diff == 0 or manual
                        if count == 0:
                            round_number = 1
                        elif restart:
                            round_number += 1
                        new_diff = (0 if restart else previous_diff) + (
                            1 if outcome == "B" else -1)
                        if new_diff == 0:
                            automatic_resets += 1
                        cumulative_round_profit = (
                            delta if count == 0 or restart
                            else cumulative_round_profit + delta)
                        historical_profit += delta
                        historical_diff += 1 if outcome == "B" else -1
                        banker += outcome == "B"
                        count += 1
                        view = c.record(outcome, str(stake), manual=manual)
                        state = view["state"]
                        self.assertEqual(state["S"], count)
                        self.assertEqual(state["J"], banker)
                        self.assertEqual(state["K"], historical_diff)
                        self.assertEqual(state["F"], new_diff)
                        self.assertEqual(state["R"], round_number)
                        self.assertEqual(Decimal(str(state["D"])), delta)
                        self.assertEqual(Decimal(str(state["L"])), historical_profit)
                        self.assertEqual(Decimal(str(state["T"])),
                                         cumulative_round_profit)
                        self.assertEqual(Decimal(str(view["funds"])),
                                         Decimal("2000") + historical_profit + cash_total)
                        previous_diff = new_diff
                        if hand % 29 == 0:
                            adjustment = Decimal("-3.25" if hand % 2 else "7.50")
                            before = c.snapshot()
                            after = c.record(None, cash=str(adjustment))
                            cash_total += adjustment
                            self.assertEqual(after["state"]["S"], before["state"]["S"])
                            self.assertEqual(after["state"]["L"], before["state"]["L"])
                            self.assertEqual(Decimal(str(after["funds"])),
                                             Decimal("2000") + historical_profit + cash_total)
                        if hand % 37 == 0:
                            before = c.snapshot()
                            after = c.append_virtual("12.34")
                            virtual_entries += 1
                            self.assertEqual(after["state"], before["state"])
                            self.assertEqual(after["funds"], before["funds"])
                        if hand % 47 == 0:
                            before = c.snapshot()
                            after = c.record("T")
                            self.assertEqual(after["state"], before["state"])
                    self.assertGreater(automatic_resets, 0)
                    self.assertEqual(c.ledger.store.db.execute(
                        "SELECT COUNT(*) FROM virtual_entries").fetchone()[0],
                        virtual_entries)
                    self.assertEqual(c.self_check(True)["status"], "passed")
                    final = c.snapshot()
                    c.close(False)
                    c = Controller(Path(folder) / "synthetic")
                    reopened = c.snapshot()
                    self.assertEqual(reopened["state"], final["state"])
                    self.assertEqual(reopened["funds"], final["funds"])
                    self.assertEqual(c.ledger.store.db.execute(
                        "SELECT COUNT(*) FROM virtual_entries").fetchone()[0],
                        virtual_entries)
                finally:
                    c.close(False)


if __name__ == "__main__":
    unittest.main()
