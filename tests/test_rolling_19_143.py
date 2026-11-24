"""B143: frozen 18 signals plus one read-only stop condition."""
import random
import unittest
from decimal import Decimal
from four_entry_120 import FourEntryTracker
from rolling_entry_143 import STOP, proposal, input_amount, ledger_source, display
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
        t = feed(REF)
        self.assertIn("二加一", t.preview()["models"])
        self.assertFalse(t.preview()["breakthrough_signal"])
        t.consume("P", 0, bet_source="")
        self.assertTrue(t.preview()["breakthrough_blocked"])
        self.assertFalse(t.preview()["breakthrough_signal"])
        for _ in range(20):
            feed("PPB", t)
            state = t.preview()
            self.assertTrue(state["breakthrough_signal"])
            self.assertIn(STOP, state["all_nineteen_models"])
            p = pick(state, "160", dict.fromkeys(EIGHT_NAMES, True))
            self.assertEqual(display(p), STOP)
            self.assertEqual(input_amount(p), "0")
            self.assertEqual(ledger_source(p), "")
            self.assertEqual(t.consume("T",0,bet_source=""), state)
            feed("P",t)
            self.assertTrue(t.preview()["breakthrough_blocked"])
        feed("PPBB",t)
        self.assertFalse(t.preview()["breakthrough_blocked"])
        self.assertFalse(t.preview()["breakthrough_signal"])
        self.assertNotIn(STOP,t.preview()["all_nineteen_models"])
        self.assertEqual(t.bets, 0)
        self.assertEqual(t.model_net, Decimal("0"))

    def test_success_does_not_arm(self):
        t = feed(REF+"B")
        self.assertFalse(t.preview()["breakthrough_blocked"])

    def test_configured_amounts_and_direction(self):
        for road, side, amount in (("BBPP","B","80"),("PPBB","P","160")):
            p = pick(feed(road).preview(), amount)
            self.assertEqual(p["direction"],side)
            self.assertEqual(input_amount(p), amount)
            self.assertEqual(ledger_source(p),"")
        self.assertEqual(input_amount(pick(feed("BBPP").preview(),"")), "0")
        self.assertEqual(input_amount(None),"0")
        t = feed("BPP")
        enabled = dict(OFF, **{"全盘三珠路":True})
        p = proposal(t.preview(), {}, "160", enabled, None, "80", False)
        self.assertEqual(input_amount(p),"160")
        self.assertEqual(ledger_source(p),"全盘三珠路")

    def test_every_prefix_and_replay(self):
        rng = random.Random(81858143)
        t = FourEntryTracker()
        road = ""
        blocked = False
        for i in range(10000):
            before = t.preview()
            outcome = rng.choice("BP")
            if outcome == "P" and "二加一" in before["models"]:
                blocked = True
            elif outcome == "B" and road.endswith("B"):
                blocked = False
            road += outcome
            state = t.consume(outcome,0,bet_source="")
            signal = blocked and road.endswith("PB")
            self.assertEqual(state["breakthrough_blocked"], blocked)
            self.assertEqual(state["breakthrough_signal"], signal)
            expected = state["all_eight_models"] + tuple(
                "赌场图形:%s:%s" % (s,p) for s,p in matched_patterns(road)
            ) + ((STOP,) if signal else ())
            self.assertEqual(state["all_nineteen_models"],expected)
            if signal:
                self.assertEqual(input_amount(pick(state,"160")),"0")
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
        state=feed(REF+"PPB").preview()
        p=ui._sync_original_bet(state)
        self.assertEqual(p["name"],STOP)
        self.assertEqual(ui.app.bet.value,"0")
        self.assertEqual(ui.selected_source,"")

if __name__ == "__main__":
    unittest.main()
