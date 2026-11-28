"""B143: frozen 18 signals plus one read-only stop condition."""
import random
import unittest
from decimal import Decimal
from four_entry_120 import FourEntryTracker
from rolling_entry_143 import proposal, input_amount, ledger_source, display
from eight_entry_133 import EIGHT_NAMES
from casino_road_141 import matched_patterns

OFF = dict.fromkeys(EIGHT_NAMES, False)
REF = "PPBPPBPPBBBPPBPPBPPB"

def feed(road, tracker=None):
    t = tracker or FourEntryTracker(("40","80","160"))
    for s in road:
        t.consume(s, 0, bet_source="")
    return t

def pick(state, amount="80", enabled=OFF):
    return proposal(state, {"拍拍连":"160"}, "80", enabled, None, amount, True)

class Rolling19(unittest.TestCase):
    def test_failure_repeat_release(self):
        t = feed("PBPBPPPB")
        self.assertFalse(t.preview()["reverse_single_signal"])
        for gap in (1, 5, 100):
            feed("P"*gap+"B", t)
            state = t.preview()
            self.assertTrue(state["reverse_single_signal"])
            self.assertIn("突破打单跳", state["all_nineteen_models"])
            self.assertEqual(t.consume("T",0,bet_source=""), state)
        feed("B",t)
        self.assertFalse(t.preview()["reverse_single_signal"])
        self.assertEqual(t.bets,0)
        self.assertEqual(t.model_net,Decimal("0"))

    def test_success_does_not_arm(self):
        t = feed("BBBPPBB")
        self.assertFalse(t.preview()["reverse_double_signal"])
        feed("PPBB",t)
        self.assertTrue(t.preview()["reverse_double_signal"])
        feed("PBB",t)
        self.assertTrue(t.preview()["reverse_double_signal"])
        feed("B",t)
        self.assertFalse(t.preview()["reverse_double_signal"])
        feed("PBB",t)
        self.assertFalse(t.preview()["reverse_double_signal"])

    def test_configured_amounts_and_direction(self):
        for road, side, amount in (("BBPP","B","80"),("PPBB","P","160")):
            p = pick(feed(road).preview(), amount)
            self.assertEqual(p["direction"],side)
            self.assertEqual(input_amount(p), amount)
            self.assertEqual(ledger_source(p),"")
        self.assertEqual(input_amount(pick(feed("BBPP").preview(),"")), "")
        self.assertEqual(input_amount(None),"")
        t = feed("BPP")
        enabled = dict(OFF, **{"全盘三珠路":True})
        p = proposal(t.preview(), {}, "160", enabled, None, "80", False)
        self.assertEqual(input_amount(p),"160")
        self.assertEqual(ledger_source(p),"全盘三珠路")

    def test_every_prefix_and_replay(self):
        import re
        rng = random.Random(81858143)
        t = FourEntryTracker()
        road = ""
        for i in range(3000):
            outcome = rng.choice("BP")
            road += outcome
            state = t.consume(outcome,0,bet_source="")
            runs = [(m.group()[0],len(m.group())) for m in re.finditer(r"B+|P+",road)]
            bank = [n for side,n in runs if side=="B"]
            single = road.endswith("B") and len(bank)>=4 and bank[-4:]==[1]*4
            prior = bank[:-1]
            double = road.endswith("BB") and bank[-1]==2 and next((n==2 for n in reversed(prior) if n>=2),False)
            self.assertEqual(state["reverse_single_signal"],single)
            self.assertEqual(state["reverse_double_signal"],double)
            if i % 101 == 0:
                self.assertEqual(t.consume("T",0,bet_source=""),state)

    def test_ui_amount_source(self):
        from six_model_ui_63 import SixModelUI
        from types import SimpleNamespace
        class Var:
            def set(self, value): self.value=value
        ui=SixModelUI.__new__(SixModelUI)
        ui.app=SimpleNamespace(bet=Var(),direction=Var(),full_board_amount="80")
        ui.enabled=OFF
        ui.casino_amount="160"
        ui.casino_enabled=True
        ui._last_signal_signature=None
        state=feed("BBPP").preview()
        p=ui._sync_original_bet(state)
        self.assertEqual(ui.app.bet.value,"160")
        self.assertEqual(ui.selected_source,"")
        ui.app.bet.set("33")
        ui._sync_original_bet(state)
        self.assertEqual(ui.app.bet.value,"33")
        from player_entry_165 import quotes
        state=feed("BPBPBPB").preview()
        self.assertIn(("突破打单跳","40"),quotes(state,100,{},{}))
        self.assertIn(("突破打单跳","70"),quotes(state,100,{}, {}, linked_basis=100,linked_percent=70))
        self.assertIn(("突破打单跳","75"), quotes(state, 100, {"突破打单跳": "75"}, {},
                                                 linked_basis=100, linked_percent=70))
        self.assertIn(("突破打单跳",""), quotes(state, "—", {}, {}, linked_basis="—", linked_percent=70))
        self.assertNotIn("突破打单跳",dict(quotes(state,100,{}, {},reverse_enabled={"突破打单跳":False})))

if __name__ == "__main__":
    unittest.main()
