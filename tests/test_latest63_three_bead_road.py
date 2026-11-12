"""63 fixed-triple casino B/P bead road, ledger, tie, correction, deletion."""
from pathlib import Path
import sys,tempfile,unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/"core")]
from three_bead_road_63 import latest_first_group, road_view, columns
from desktop_app import boot
from history_edit import prepare_edit,finish_edit


class TripleRoadTests(unittest.TestCase):
    def test_exact_fixed_columns_and_incomplete_group(self):
        p=road_view(0,"BPBPPBP",7)
        self.assertEqual(columns(p),[(1,("B","P","B")),(2,("P","P","B")),(3,("P"," "," "))])
        self.assertEqual(p["current_partial"],1)
        self.assertEqual(latest_first_group(301,90),11)
        with self.assertRaises(ValueError):
            road_view(0,"BBT",3)
        with self.assertRaises(ValueError):
            road_view(0,"BP",3)

    def test_canonical_event_source_ties_and_history_edit(self):
        with tempfile.TemporaryDirectory(prefix="zdb63-road-data-") as folder:
            root=Path(folder)/"ZhiDaZhuang81858-B-63"
            c=boot(root,auto_import=False)
            try:
                self.assertEqual(c.snapshot()["three_bead_road"]["symbols"],"")
                for outcome in "BPBPPB":
                    c.record(outcome,"0")
                before=c.snapshot()
                self.assertEqual(before["three_bead_road"]["symbols"],"BPBPPB")
                self.assertEqual(columns(before["three_bead_road"]),
                    [(1,("B","P","B")),(2,("P","P","B"))])
                c.record("T","10")
                self.assertEqual(c.snapshot()["state"]["S"],6)
                self.assertEqual(c.snapshot()["three_bead_road"]["symbols"],"BPBPPB")
                c.record("B","0")
                self.assertEqual(columns(c.snapshot()["three_bead_road"])[-1],
                                 (3,("B"," "," ")))
                # Capture original ledger IDs before isolated safe correction.
                ids=[i for (i,) in c.ledger.store.db.execute(
                    "SELECT id FROM events WHERE valid=1 ORDER BY global_count")]
                c.close(False)
                # Keep this workspace's audit log open THROUGH the existing
                # safe history-edit backup/validation workflow.
                workspace=c.workspace
                # Flip #3 from B to P; delete latest #7. All later numbers shift
                # exactly as in the source UI, with no independently cached road.
                plan=prepare_edit(workspace,edits={ids[2]:{"a":"P"}},
                                  deletes=[ids[6]],reason="63 三珠路历史同步测试")
                self.assertFalse(plan["requires_confirmation"])
                finish_edit(workspace,plan["ticket"],approve=True)
                workspace.audit.close()
                c=boot(root,auto_import=False)
                after=c.snapshot()
                self.assertEqual(after["state"]["S"],6)
                self.assertEqual(after["three_bead_road"]["symbols"],"BPPPPB")
                self.assertEqual(columns(after["three_bead_road"]),
                    [(1,("B","P","P")),(2,("P","P","B"))])
                self.assertEqual(after["six_model"]["count"],6)
                self.assertEqual(after["three_bead_road"]["total_hands"],6)
            finally:
                if not c.closed:
                    c.close(False)
                    c.workspace.audit.close()

    def test_paging_around_full_groups(self):
        with tempfile.TemporaryDirectory(prefix="zdb63-road-paging-") as folder:
            c=boot(Path(folder)/"ZhiDaZhuang81858-B-63",auto_import=False)
            try:
                for k in range(278):
                    c.record("B" if k%4 in (0,1) else "P","0")
                recent=c.snapshot()["three_bead_road"]
                self.assertEqual(recent["total_hands"],278)
                self.assertEqual(recent["total_groups"],93)
                self.assertEqual(recent["first_group"],3)
                self.assertEqual(recent["start_hand"],10)
                self.assertEqual(recent["symbols"][0],"B" if 9%4 in (0,1) else "P")
                first=c.three_bead_page(0)
                self.assertEqual(first["first_group"],0)
                self.assertEqual(first["symbols"][:6],"BBPPBB")
                self.assertEqual(len(first["symbols"]),270)
                self.assertEqual(c.three_bead_page(90)["first_group"],3)
            finally:
                c.close(False)
                c.workspace.audit.close()


if __name__=="__main__":
    unittest.main()
