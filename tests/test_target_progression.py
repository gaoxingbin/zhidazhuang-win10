import unittest,tempfile,sys
from pathlib import Path
from decimal import Decimal as D
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'core'));sys.path.insert(0,str(ROOT))
from app_controller import Controller
from backup_core import restore
from target_progression import build_plan,live_advice
class ProgressionTests(unittest.TestCase):
    def setUp(self):self.temp=tempfile.TemporaryDirectory();self.c=Controller(Path(self.temp.name)/'book')
    def tearDown(self):self.c.close(False);self.temp.cleanup()
    def test_twenty_losses_then_twenty_eighty_wins(self):
        c=self.c;c.set_target_goal('1061.85')
        for row in build_plan('1061.85')['rows']:
            before=c.snapshot();self.assertEqual(D(before['target_progression']['stake']),row['stake'])
            result=c.record('P',str(row['stake']))
            self.assertEqual(D(result['funds']),D('2000')-row['loss_total'])
            self.assertEqual(D(result['virtual']['planned_target']),row['virtual_total'])
        for i in range(20):
            before=c.snapshot();self.assertEqual(D(before['target_progression']['stake']),D('80'))
            c.record('B','80')
        end=c.snapshot();self.assertEqual(D(end['funds']),D('3061.85'));self.assertEqual(D(end['state']['L']),D('1061.85'))
        self.assertEqual(D(end['virtual']['planned_target']),0)
    def test_first_three_follow_the_explicit_flat_rule_not_recovery_formula(self):
        self.c.set_target_goal('1061.85')
        for _ in range(2):
            self.c.record('P','15');live=self.c.snapshot()['target_progression']
            self.assertEqual(D(live['stake']),D('15'));self.assertEqual(live['status'],'前三口固定平注')

    def test_wins_revisiting_a_deficit_do_not_repeat_additions(self):
        c=self.c;c.set_target_goal('1061.85')
        for _ in range(4):c.record('P','15')
        peak=c.snapshot()['target_progression']['planned_target'];c.record('B','15');c.record('P','15')
        self.assertEqual(c.snapshot()['target_progression']['planned_target'],peak)
        self.assertEqual(c.ledger.store.db.execute('SELECT COUNT(*) FROM virtual_entries').fetchone()[0],0)
    def test_goal_edit_cash_and_manual_target_preserve_actual_history(self):
        c=self.c;c.record('P','40');before=c.snapshot();count=c.ledger.store.db.execute('SELECT COUNT(*) FROM events').fetchone()[0]
        c.set_target_goal('2000');c.set_target_goal('3000');c.append_virtual('25')
        after=c.snapshot();self.assertEqual(after['state'],before['state']);self.assertEqual(after['funds'],before['funds'])
        self.assertEqual(c.ledger.store.db.execute('SELECT COUNT(*) FROM events').fetchone()[0],count)
        c.record(None,cash='100');self.assertEqual(c.snapshot()['target_progression']['realized_loss'],'40.00')
    def test_reopen_backup_restore_and_large_loss_cap(self):
        c=self.c;c.set_target_goal('1061.85')
        for _ in range(3):c.record('P','500')
        view=c.snapshot();self.assertEqual(D(view['target_progression']['stake']),D('80'))
        self.assertIn('无法达到',view['target_progression']['status'])
        backup=c.backup_now();path=c.workspace.root;c.close(False);self.c=Controller(path)
        self.assertEqual(self.c.snapshot()['target_progression'],view['target_progression'])
        restored=Path(self.temp.name)/'separate'/'records.sqlite';restore(backup['path'],restored)
        import sqlite3
        db=sqlite3.connect(restored);self.assertEqual(db.execute("SELECT value FROM configuration WHERE key='target.goal'").fetchone()[0],'1061.85');db.close()
    def test_explicit_virtual_reset_disables_automatic_target(self):
        c=self.c;c.set_target_goal('1061.85')
        for _ in range(3):c.record('P','15')
        before=c.snapshot()['state'];after=c.reset_virtual();self.assertEqual(after['state'],before)
        self.assertEqual(after['target_goal'],'');self.assertIsNone(after['target_progression']);self.assertEqual(D(after['virtual']['target']),0)
if __name__=='__main__':unittest.main()
