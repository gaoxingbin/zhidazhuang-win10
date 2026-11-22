"""B133 eight-entry full-board extension regression; original seven and funds remain frozen."""
import tempfile
import unittest
from pathlib import Path
from decimal import Decimal
from types import SimpleNamespace

from all_board_three_133 import NAME, SIX, signal, load, save, DEFAULT_AMOUNT
from six_model_61 import PATTERNS
from four_entry_120 import FourEntryTracker
from eight_entry_133 import EIGHT_NAMES, choose_eight_entry
from seven_entry_132 import SEVEN_NAMES, choose_seven_entry


def preview(road,stake="40"):
    t=FourEntryTracker((stake,"80","160"))
    for s in road:t.consume(s,0,bet_source="")
    return t.preview()


class FullBoardEight133(unittest.TestCase):
    def test_exact_six_formulas_and_exclusions(self):
        self.assertEqual(set(PATTERNS),SIX)
        for p in ("BBP","BPB","BPP","PBP","PPB","PPP"):
            with self.subTest(pattern=p):
                self.assertEqual(signal(p),p)
                self.assertEqual(preview(p)["full_board_pattern"],p)
                self.assertIn(NAME,preview(p)["all_eight_models"])
        for p in ("BBB","PBB","PP","",None):
            with self.subTest(pattern=p):
                self.assertEqual(signal(p),"")
                self.assertEqual(preview(p or "")["full_board_pattern"],"")
        self.assertEqual(len(EIGHT_NAMES),8)
        self.assertEqual(EIGHT_NAMES[:7],SEVEN_NAMES)

    def test_no_one_two_banker_or_modulo_gate(self):
        disabled=preview("PPPP")
        self.assertFalse(disabled["models"])
        self.assertFalse(disabled["active"])
        self.assertEqual(disabled["full_board_pattern"],"PPP")
        self.assertEqual(choose_eight_entry(disabled,{},"20")["name"],NAME)
        fourth=preview("BBBP")
        self.assertNotIn("三珠路",fourth["models"])
        self.assertEqual(fourth["count"],4)
        self.assertEqual(fourth["full_board_pattern"],"BBP")
        self.assertEqual(choose_eight_entry(fourth,{},"20")["name"],NAME)

    def test_each_new_bar_rolls_and_ties_do_not_advance(self):
        tracker=FourEntryTracker(("40","80","160"))
        road=""
        for s in "BPPBPBBPPPPBBBPBPBBPP":
            before=tracker.preview()
            self.assertEqual(before["full_board_pattern"],signal(road))
            self.assertEqual(tracker.consume("T",0,bet_source=""),before)
            tracker.consume(s,0,bet_source="")
            road+=s
            self.assertEqual(tracker.preview()["full_board_pattern"],signal(road))
            self.assertEqual(tracker.preview()["all_models"],
                             tuple(tracker.preview()["models"])+tracker.preview()["graph_models"])

    def test_arbiter_max_ties_and_manual_stake(self):
        s=preview("BPP")
        self.assertIn("三珠路",s["models"])
        self.assertEqual(s["full_board_pattern"],"BPP")
        amounts={"拍拍连":"10","单拍连":"100","闲转庄":"5"}
        original=choose_seven_entry(s,amounts)
        self.assertEqual(original["name"],"三珠路")
        self.assertEqual(choose_eight_entry(s,amounts,"20"),original)
        win=choose_eight_entry(s,amounts,"20000")
        self.assertEqual(win,{"name":NAME,"amount":"20000","group":"full_board"})
        self.assertEqual(choose_eight_entry(s,amounts,"40"),original)
        for bad in ("0","","NaN","invalid","-1"):
            self.assertEqual(choose_eight_entry(s,amounts,bad),original)

    def test_fullboard_selected_never_advances_original_shared_four_stake(self):
        t=FourEntryTracker(("40","80","160"))
        for x in "BPP":t.consume(x,0,bet_source="")
        self.assertIn("三珠路",t.preview()["models"])
        self.assertEqual(t.tier,0)
        t.consume("B",20000,bet_source=NAME)
        self.assertEqual(t.tier,0)
        self.assertEqual(t.bets,0)
        self.assertEqual(t.model_net,Decimal("0"))
        self.assertEqual(t.count,4)

    def test_eighth_source_records_true_real_funds(self):
        import sys
        root=Path(__file__).resolve().parents[1]
        sys.path[:0]=[str(root),str(root/"core")]
        from app_controller import Controller
        with tempfile.TemporaryDirectory(prefix="full-133-ledger-",ignore_cleanup_errors=True) as path:
            c=Controller(path)
            try:
                c.set_initial("1000")
                for side in "BPP":c.record(side,"0",bet_source="")
                self.assertEqual(c.six_model_snapshot()["full_board_pattern"],"BPP")
                v=c.record("B","150",bet_source=NAME)
                self.assertEqual(Decimal(v["funds"]),Decimal("1142.50"))
                self.assertEqual(c.six_model_snapshot()["bets"],0)
                self.assertEqual(v["six_model"]["full_board_pattern"],"PPB")
                self.assertTrue(v["modification"]["current"]["money_target_audit_ok"])
                c._six_model_cache=None
                assert c.six_model_snapshot()["bets"]==0
            finally:
                c.close(False)
                c.workspace.audit.close()

    def test_eighth_setting_is_independent_and_persistent(self):
        with tempfile.TemporaryDirectory(prefix="full-133-stakes-") as folder:
            self.assertEqual(load(folder),DEFAULT_AMOUNT)
            self.assertEqual(save(folder,"20000"),"20000")
            self.assertEqual(load(folder),"20000")
            self.assertEqual(save(folder,""),"")
            self.assertEqual(load(folder),"")
            self.assertEqual(save(folder,"0.1"),"0.1")
            for bad in ("-1","NaN","ABC"):
                with self.assertRaises(ValueError):save(folder,bad)
            self.assertEqual(load(folder),"0.1")


if __name__=="__main__":
    unittest.main()
