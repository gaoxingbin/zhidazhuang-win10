"""B132: separate model stakes, one editable winner and source-only caption."""
import unittest
from decimal import Decimal
from types import SimpleNamespace
from seven_entry_132 import choose_seven_entry
from four_entry_120 import FourEntryTracker
from pattern_entry_121 import NAMES


def state(four=("三珠路",), graph=(), amount="80", count=12):
    return dict(models=list(four), graph_models=tuple(graph), stake=amount,
                count=count, active=True, pattern=four[0] if four else "",
                stakes=["40", "80", "160"], direction="庄", tier_index=1)


class SevenEntry132Tests(unittest.TestCase):
    def test_max_one_mode_one_name_only(self):
        s=state(graph=("拍拍连", "单拍连"))
        self.assertEqual(choose_seven_entry(s, {"拍拍连":"200","单拍连":"20"}),
                         {"name":"拍拍连", "amount":"200", "group":"graph"})
        self.assertEqual(choose_seven_entry(s, {"拍拍连":"2","单拍连":"20000"}),
                         {"name":"单拍连", "amount":"20000", "group":"graph"})
        self.assertEqual(choose_seven_entry(s, {"拍拍连":"1","单拍连":"2"}),
                         {"name":"三珠路", "amount":"80", "group":"four"})

    def test_graph_only_and_arbitrary_amounts(self):
        s=state(four=(), graph=("闲转庄",), amount="")
        self.assertEqual(choose_seven_entry(s, {"闲转庄":"20000"}),
                         {"name":"闲转庄","amount":"20000","group":"graph"})
        self.assertEqual(choose_seven_entry(s, {"闲转庄":"20"}),
                         {"name":"闲转庄","amount":"20","group":"graph"})
        self.assertEqual(choose_seven_entry(s, {"闲转庄":"0.1"})["amount"],"0.1")
        self.assertIsNone(choose_seven_entry(s, {"闲转庄":""}))
        self.assertIsNone(choose_seven_entry(state(four=(),graph=()), {"拍拍连":"200"}))

    def test_ties_stable_order_and_display_only(self):
        s=state(four=("三珠路","单跳"),graph=("拍拍连","单拍连"),amount="20000")
        before=dict(s)
        val=choose_seven_entry(s, {"拍拍连":"20000","单拍连":"20000"})
        self.assertEqual(val,{"name":"三珠路","amount":"20000","group":"four"})
        self.assertEqual(s,before)
        s=state(four=(),graph=("单拍连","拍拍连"),amount="")
        self.assertEqual(choose_seven_entry(s,{"拍拍连":"200","单拍连":"200"})["name"],"拍拍连")

    def test_graph_selected_does_not_advance_four_shared_tier(self):
        t=FourEntryTracker(("40","80","160"))
        # Guaranteed two four-mode signals after this history.
        for result in "PPBPBP":t.consume(result,0)
        self.assertIn("三珠路",t.preview()["models"])
        self.assertIn("单跳",t.preview()["models"])
        t.consume("B",20000,bet_source="拍拍连")
        self.assertEqual(t.tier,0)
        self.assertEqual(t.bets,0)
        self.assertEqual(t.model_net,Decimal("0"))
        self.assertEqual(t.count,7)

    def test_four_selected_uses_manually_changed_true_stake(self):
        t=FourEntryTracker(("40","80","160"))
        for result in "PPBPBP":t.consume(result,0)
        t.consume("B",150,bet_source="三珠路")
        self.assertEqual(t.tier,1)
        self.assertEqual(t.bets,1)
        self.assertEqual(t.model_net,Decimal("142.50"))

    def test_pre132_legacy_historical_events_replay_unchanged(self):
        t=FourEntryTracker(("40","80","160"))
        for result in "PPBPBP":t.consume(result,0)
        t.consume("B",150)
        self.assertEqual(t.tier,1)
        self.assertEqual(t.bets,1)

    def test_manual_override_same_hand_not_erased_by_snapshot(self):
        import tkinter as tk
        from tkinter import ttk
        from six_model_ui_63 import SixModelUI
        root=tk.Tk()
        try:
            app=SimpleNamespace(tk=tk,ttk=ttk,root=root,
                                bet=tk.StringVar(root,"0"),
                                direction=tk.StringVar(root,"庄"),
                                pattern_entry_ui=SimpleNamespace(
                                    values={"拍拍连":"200","单拍连":"20","闲转庄":"20000"}))
            ui=SixModelUI(app,root)
            first=state(graph=("拍拍连",),amount="80")
            ui.update(first)
            self.assertEqual(app.bet.get(),"200")
            self.assertEqual(ui.compact_source.get(),"拍拍连 200")  # B158: only the priority name and manual quote
            self.assertEqual(ui.selected_source,"拍拍连")
            app.bet.set("150") # user changes actual stake for current hand
            ui.update(first)
            self.assertEqual(app.bet.get(),"150")
            self.assertEqual(ui.selected_source,"拍拍连")
            after=state(four=("打不同",),graph=(),amount="80",count=13)
            ui.update(after)
            self.assertEqual(app.bet.get(),"80")
            self.assertEqual(ui.compact_source.get(),"打不同")
            none=state(four=(),graph=(),amount="",count=14)
            ui.update(none)
            self.assertEqual(app.bet.get(),"")
            self.assertEqual(ui.compact_source.get(),"")
            ui.frame.destroy()
        finally:
            root.destroy()


if __name__=="__main__":
    unittest.main()
