import sys,tempfile,unittest
from pathlib import Path
from decimal import Decimal as D
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'core'),str(ROOT)]
from app_controller import Controller
from target_progression import build_plan

class CheckpointTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name)/'book';self.c=Controller(self.path);self.c.set_target_goal('1000')
    def tearDown(self):self.c.close(False);self.tmp.cleanup()
    def test_scaling_and_four_increments(self):
        for goal in ('500','1000','2000','3000'):
            p=build_plan(goal);ratio=D(goal)/1000
            self.assertEqual([r['hand'] for r in p['rows'] if r['added']],[5,10,15,20])
            self.assertEqual(p['virtual_total'],D('1100')*ratio)
            self.assertEqual(p['tiers'],tuple(D(v)*ratio for v in ('15','100','200','250')))
    def test_mixed_counts_no_repeat_real_isolation_and_reopen(self):
        for _ in range(100):self.c.record('B','0')
        for _ in range(105):v=self.c.record('P','0')
        self.assertEqual(v['state']['F'],-5);self.assertEqual(D(v['virtual']['target']),5)
        self.assertEqual(D(v['display']['current']['average']),-1)
        self.assertEqual(D(v['funds']),2000)
        self.c.record('B','0');v=self.c.record('P','0')
        self.assertEqual(D(v['virtual']['target']),5)
        self.c.close(False);self.c=Controller(self.path)
        self.assertEqual(D(self.c.snapshot()['virtual']['target']),5)
        for _ in range(15):v=self.c.record('P','0')
        self.assertEqual(D(v['virtual']['target']),1100)
        self.assertEqual(D(v['display']['current']['average']),-55)
        self.assertEqual(D(v['display']['current']['lower']),D('82.50'))
        before=v['state'].copy();v=self.c.set_target_goal('2000')
        self.assertEqual(v['state'],before);self.assertEqual(D(v['funds']),2000)
        self.assertEqual(D(v['virtual']['target']),2200)
        self.assertEqual(list(map(D,v['tiers']['current'])),list(map(D,('30','200','400','500'))))
        v=self.c.record('P','0');self.assertEqual(D(v['virtual']['target']),2200)
    def test_settlement_commission_and_manual_addition(self):
        for _ in range(5):v=self.c.record('P','15')
        self.assertEqual(D(v['virtual']['profit']),-80)
        self.assertEqual(D(v['display']['current']['average']),-16)
        v=self.c.append_virtual('20');self.assertEqual(D(v['virtual']['target']),25)
        v=self.c.record('B','100');self.assertEqual(D(v['state']['L']),20)
        self.assertEqual(D(v['funds']),2020);self.assertEqual(D(v['virtual']['profit']),-5)
    def test_round_reset_and_new_checkpoint(self):
        for _ in range(5):self.c.record('P','0')
        for _ in range(5):self.c.record('B','0')
        for _ in range(5):v=self.c.record('P','0')
        self.assertEqual(D(v['virtual']['target']),5)
    def test_invalid_goal(self):
        for value in ('NaN','Infinity','0','-1','0.001'):
            with self.assertRaises(ValueError):self.c.set_target_goal(value)

if __name__=='__main__':unittest.main()
