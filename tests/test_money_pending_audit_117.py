"""B117 display-only attribution of pending funding-cycle goals.

No money records are modified, no betting/settlement rules are changed.
"""
import sys
import tempfile
import unittest
from pathlib import Path
from decimal import Decimal as D

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/"core")]

from modification_one import Summary
from b9_plan import nodes as b9_nodes
from desktop_app import boot


class FundingTargetAudit117(unittest.TestCase):
    def assert_reconciled(self, v):
        goal=D(v["money_goal"])
        pieces=sum((D(v[k]) for k in
           ("money_manual_added","money_stage_added","money_b9_added","money_other_auto_added")), D(0))
        self.assertEqual(goal,pieces)
        self.assertTrue(v["money_target_audit_ok"])
        self.assertEqual(D(v["money_pending"]),max(D(0),goal-D(v["money_profit"])))
        self.assertEqual(D(v["money_real_loss"]),max(D(0),-D(v["money_profit"])))

    def test_b9_stage_and_manual_sources_reconcile_and_reset(self):
        s=Summary(b9_enabled=True,b9_stake=D(50))
        for _ in range(40):s.record("P",D("-0.1"))
        v=s.view()
        self.assert_reconciled(v)
        self.assertEqual(D(v["money_stage_added"]),sum((x for _,x in b9_nodes(50)),D(0)))
        self.assertGreater(D(v["money_b9_added"]),0)
        self.assertEqual(D(v["money_real_loss"]),D("4.0"))
        s.virtual(D("135.25"))
        v=s.view();self.assert_reconciled(v)
        self.assertEqual(D(v["money_manual_added"]),D("135.25"))
        self.assertEqual(D(v["money_goal"]),D(v["money_stage_added"])+D(v["money_b9_added"])+D("135.25"))
        self.assertEqual(s.count,40)
        s.close_money("manual")
        nxt=s.view();self.assert_reconciled(nxt)
        self.assertEqual(D(nxt["money_goal"]),D(0))
        self.assertEqual(D(nxt["money_manual_added"]),D(0))
        self.assertEqual(D(nxt["money_b9_added"]),D(0))

    def test_large_virtual_goal_is_not_large_cash_loss(self):
        s=Summary(b9_enabled=True,b9_stake=D(50))
        for _ in range(1728):s.record("P",D("-0.1"))
        v=s.view();self.assert_reconciled(v)
        self.assertEqual(v["money_hands"],1728)
        self.assertEqual(D(v["money_real_loss"]),D("172.8"))
        self.assertGreater(D(v["money_goal"]),D(100000))
        self.assertGreater(D(v["money_pending"]),D(100000))
        self.assertEqual(v["money_ordinary_returns"],0)

    def test_real_account_unaffected_and_cumulative_funding_cycle_explained(self):
        with tempfile.TemporaryDirectory(prefix="zdb117-money-audit-") as folder:
            c=boot(Path(folder)/"ZhiDaZhuang81858-B-77",auto_import=False)
            try:
                c.modification.set_b9(False,15)
                c.modification.set_auto_virtual_enabled(True)  # 238: default OFF
                for result in "PPPPPBBBBB":
                    c.record(result,"10")
                first=c.snapshot()
                v=first["modification"]["current"]
                self.assert_reconciled(v)
                self.assertEqual(first["state"]["S"],10)
                self.assertEqual(v["money_hands"],10)
                self.assertEqual(v["money_ordinary_returns"],1)
                self.assertEqual(D(v["money_stage_added"]),D(10))
                self.assertEqual(D(v["money_goal"]),D(10))
                self.assertEqual(D(v["money_profit"]),D("-2.50"))
                self.assertEqual(D(v["money_pending"]),D("12.50"))
                for result in "PPPPP":c.record(result,"10")
                second=c.snapshot()
                w=second["modification"]["current"]
                self.assert_reconciled(w)
                self.assertEqual(w["money_ordinary_returns"],1)
                self.assertEqual(D(w["money_stage_added"]),D(20))
                self.assertEqual(D(w["money_profit"]),D("-52.50"))
                self.assertEqual(D(w["money_pending"]),D("72.50"))
                self.assertEqual(D(second["funds"]),D(first["funds"])-50)
                c.reset_virtual()
                again=c.snapshot()
                d=again["modification"]["current"];self.assert_reconciled(d)
                self.assertEqual(d["money_virtual_resets"],1)
                self.assertEqual(again["funds"],second["funds"])
                self.assertEqual(d["money_goal"],w["money_goal"])
                c.modification.cache=None;c.modification.replay=None
                self.assertEqual(c.snapshot()["modification"]["current"],d)
            finally:
                c.close(False)
                c.workspace.audit.close()

    def test_popup_does_not_display_pending_or_change_accounting(self):
        source=(ROOT/"feature_hubs_43.py").read_text(encoding="utf-8")
        self.assertNotIn("待追回",source)
        self.assertNotIn("pending_detail",source)
        self.assertIn('第{cur["money_number"]}资金回合｜{cur["money_hands"]}口',source)
        # The original auditable fields and settlement still exist in the
        # independent accounting module, but are not displayed in this popup.
        accounting=(ROOT/"core"/"modification_one.py").read_text(encoding="utf-8")
        self.assertIn("money_b9_added",accounting)
        self.assertIn("money_real_loss",accounting)
        self.assertIn("money_target_audit_ok",accounting)


if __name__=="__main__":
    unittest.main()
