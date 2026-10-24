import unittest,ast,tempfile,sys
from pathlib import Path
from types import SimpleNamespace
from copy import deepcopy
from unittest.mock import Mock
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'core'))
from app_controller import Controller
class Variable:
    def __init__(self,value=''):self.value=value
    def get(self):return self.value
    def set(self,value):self.value=value
class Grid:
    def __init__(self):self.rows={}
    def item(self,key,values):self.rows[key]=values
class RebuiltUiTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.c=Controller(Path(self.temp.name)/'book')
        self.c.set_target_goal('1061.85')
        for _ in range(3):self.c.record('P','15')
        self.view=self.c.snapshot();self.app=SimpleNamespace(expected_profit=Variable('1061.85'),view=self.view,target_summary=Variable(),target_next_stake=Variable(),bet=Variable('37'))
        self.cells=Grid();self.ns={'app':self.app,'target_rows':self.cells,'target_details':Variable(),'target_row_status':Variable(),'clear_target_rows':lambda:self.cells.rows.clear()}
        source=(ROOT/'desktop_layout.py').read_text();tree=ast.parse(source)
        fn=next(n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=='refresh_rebuilt_plan')
        exec(compile(ast.fix_missing_locations(ast.Module(body=[fn],type_ignores=[])),'desktop_layout.py','exec'),self.ns)
        self.render=self.ns['refresh_rebuilt_plan']
    def tearDown(self):self.c.close(False);self.temp.cleanup()
    def test_default_rows_actual_advice_and_hidden_window_refresh(self):
        before=deepcopy(self.view);self.render()
        self.assertEqual(self.cells.rows['target-hand-4'][1:3],('16.95','16.10'))
        self.assertEqual(self.cells.rows['target-hand-20'][4:6],('1061.85','458.15'))
        self.assertEqual(str(self.app._rebuilt_live['stake']),'16.95')
        self.app.view=self.c.record('P','16.95');self.render()
        self.assertEqual(str(self.app._rebuilt_live['stake']),'18.04')
        self.assertEqual(self.app.bet.get(),'37');self.assertEqual(self.view,before)
    def test_following_is_opt_in_and_only_changes_the_tracking_input(self):
        self.app.follow_target=Variable(False);self.app.direction=Variable('闲')
        count=self.c.ledger.store.db.execute('SELECT COUNT(*) FROM events').fetchone()[0]
        self.render();self.assertEqual(self.app.bet.get(),'37')
        self.app.follow_target.set(True);self.render()
        self.assertEqual(self.app.bet.get(),'16.95');self.assertEqual(self.app.direction.get(),'庄')
        self.assertEqual(self.c.ledger.store.db.execute('SELECT COUNT(*) FROM events').fetchone()[0],count)

    def test_goal_rescales_without_double_counting_automatic_virtual_target(self):
        signature=(self.c.ledger.store.db.execute('SELECT COUNT(*) FROM events').fetchone()[0],self.c.snapshot()['funds'])
        self.app.expected_profit.set('2000');self.render()
        self.assertEqual(str(self.app._rebuilt_live['manual_target']),'0.00')
        self.assertEqual(str(self.app._rebuilt_live['planned_target']),'6.22')
        self.assertEqual(signature,(self.c.ledger.store.db.execute('SELECT COUNT(*) FROM events').fetchone()[0],self.c.snapshot()['funds']))
        self.app.expected_profit.set('invalid');self.render();self.assertFalse(self.cells.rows);self.assertIsNone(self.app._rebuilt_live)
    def test_record_persists_goal_before_committing_real_hand(self):
        from desktop_app import Desktop
        fake=Mock();fake.rebuilt_plan_active=True;fake.progression_goal=Variable('2000');fake.bet=Variable('15');fake.manual=Variable(False)
        fake.tiers={s:[Variable(v) for v in ('30','100','200','300')] for s in ('current','history')}
        fake.submit=lambda task,done,notice:done(task());calls=[]
        fake.controller.set_target_goal.side_effect=lambda value:calls.append(('goal',value))
        fake.controller.record.side_effect=lambda *args:calls.append(('record',args)) or {'state':{}}
        fake.controller.batch_rows.return_value=[]
        Desktop.record(fake,'P');self.assertEqual(calls,[('goal','2000'),('record',('P','15',False))])
    def test_build_snapshot_contains_plan_and_standalone_test_dependencies(self):
        source=(ROOT/'build/windows_build.py').read_text()
        self.assertIn("'weighted_loss_plan.py','test_weighted_loss_plan.py'",source)
        self.assertIn("source/'core/target_progression.py'",source)
        self.assertIn('if not progression_module.is_file()',source)
if __name__=='__main__':unittest.main()
