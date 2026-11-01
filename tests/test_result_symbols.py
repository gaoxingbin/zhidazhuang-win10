"""P edition B=Player win/P=Banker loss; canonical old ledgers stay intact."""
from pathlib import Path
from decimal import Decimal as D
from unittest.mock import patch
import csv, json, sys, tempfile, unittest
from types import SimpleNamespace
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'core')]
from desktop_app import boot
from result_symbols import actual_result,result_symbol
from history_edit import prepare_edit,finish_edit


class Symbols(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.root=Path(self.temp.name)
        self.c=self.open(self.root/'P','P')

    def open(self,root,direction):
        with patch('edition.DIRECTION',direction):return boot(root)

    def tearDown(self):
        if not self.c.closed:self.c.close(False)
        self.c.workspace.audit.close()
        self.temp.cleanup()

    def raw(self,c):
        return c.ledger.store.db.execute('SELECT id,request_id,payload,state,global_count,valid FROM events ORDER BY id').fetchall()

    def test_symbol_roundtrip_and_no_banker_change(self):
        for direction in ('B','P'):
            for actual in ('B','P','T',None):
                self.assertEqual(actual_result(result_symbol(actual,direction),direction),actual)
        b=self.open(self.root/'B','B')
        try:
            for symbol in 'BBBP':b.record_symbol(symbol,15)
            self.assertEqual(D(b.snapshot()['funds']),D('2027.75'))
            self.assertEqual([r['result'] for r in b.batch_rows()['rows']],list('BBBP'))
            self.assertEqual(b.self_check(True)['status'],'passed')
        finally:b.close(False);b.workspace.audit.close()

    def test_preferences_do_not_query_worker_database_on_ui_thread(self):
        from desktop_app import Desktop
        class Value:
            def set(self,value):self.value=value
        app=SimpleNamespace(bet=Value(),direction=Value())
        # No database-capable object is supplied to this UI callback.
        controller=SimpleNamespace(desktop_preferences={'preview.amount':'15','preview.direction':'庄'})
        for direction,expected in [('P','闲'),('B','庄')]:
            with patch('edition.DIRECTION',direction):Desktop.load_preferences(app,controller)
            self.assertEqual(app.direction.value,expected)
            self.assertEqual(app.bet.value,'15')
            self.assertFalse(app.suppress_live)

    def test_player_BBBP_full_win_without_commission(self):
        for symbol in 'BBBP':self.c.record_symbol(symbol,15)
        v=self.c.snapshot()
        self.assertEqual(D(v['funds']),2030)
        self.assertEqual(v['state']['S'],4)
        rows=self.c.batch_rows()['rows']
        self.assertEqual([r['result'] for r in rows],list('PPPB'))
        self.assertEqual([result_symbol(r['result'],'P') for r in rows],list('BBBP'))
        self.assertEqual([D(r['profit']) for r in rows],[15,15,15,-15])
        self.assertEqual(v['modification']['history']['diff'],2)
        self.assertEqual(self.c.self_check(True)['status'],'passed')

    def test_decimal_zero_and_tie_inputs(self):
        for symbol,stake in [('B','0.1'),('B','15.01'),('P','1.11'),('B',0),('P','')]:
            self.c.record_symbol(symbol,stake)
        self.c.record_symbol('T',100)
        self.assertEqual(D(self.c.snapshot()['funds']),D('2014.00'))
        self.assertEqual(self.c.snapshot()['state']['S'],5)

    def test_downwind_nodes_reset_and_postzero_addition(self):
        for _ in range(20):v=self.c.record_symbol('P',15)
        self.assertEqual(D(v['virtual']['target']),1100)
        self.assertEqual(v['modification']['current']['average'],'70')
        self.assertEqual(v['modification']['current']['dynamic'],list(range(91,176,7)))
        for _ in range(20):v=self.c.record_symbol('B',15)
        self.assertEqual(D(v['funds']),2000)
        self.assertEqual(D(v['virtual']['target']),0)
        self.c.append_virtual(100)
        v=self.c.record_symbol('P',15)
        self.assertEqual(D(v['virtual']['target']),100)
        self.c.reset_virtual()
        self.assertEqual(D(self.c.snapshot()['virtual']['target']),0)

    def test_old_records_reopen_backup_and_new_input(self):
        # Previous P release recorded actual P wins and actual B losses.
        for actual,stake in [('P',15),('P',20),('B','8.75'),('P','0.1')]:
            self.c.record(actual,stake)
        rows=self.raw(self.c)
        before=self.c.snapshot()
        archive=self.c.backup_now()
        w=self.c.workspace;self.c.close(False)
        w.restore_backup(archive['path']);w.audit.close()
        self.c=self.open(w.root,'P')
        self.assertEqual(self.raw(self.c),rows)
        after=self.c.snapshot()
        for key in ('state','funds','virtual','modification'):self.assertEqual(after[key],before[key])
        self.assertEqual([result_symbol(r['result'],'P') for r in self.c.batch_rows()['rows']],list('BBPB'))
        self.c.record_symbol('B','11.11')
        self.assertEqual(D(self.c.snapshot()['funds']),D('2037.46'))
        self.assertEqual(self.raw(self.c)[:4],rows)
        self.assertEqual(self.c.self_check(True)['status'],'passed')

    def test_symbol_history_correction_delete_and_recovery(self):
        for symbol in 'BPB':self.c.record_symbol(symbol,15)
        original=self.c.backup_now()
        w=self.c.workspace;self.c.close(False)
        plan=prepare_edit(w,{2:{'a':actual_result('B','P'),'b':20}},reason='generated symbol test')
        finish_edit(w,plan['ticket'],confirm_virtual=True)
        w.audit.close();self.c=self.open(w.root,'P')
        self.assertEqual(D(self.c.snapshot()['funds']),2050)
        w=self.c.workspace;self.c.close(False)
        plan=prepare_edit(w,deletes=[3],reason='generated symbol deletion')
        finish_edit(w,plan['ticket'],confirm_virtual=True)
        w.audit.close();self.c=self.open(w.root,'P')
        self.assertEqual(self.c.snapshot()['state']['S'],2)
        self.assertEqual(D(self.c.snapshot()['funds']),2035)
        w=self.c.workspace;self.c.close(False)
        w.restore_backup(original['path']);w.audit.close();self.c=self.open(w.root,'P')
        self.assertEqual(D(self.c.snapshot()['funds']),2015)
        self.assertEqual([result_symbol(r['result'],'P') for r in self.c.batch_rows()['rows']],list('BPB'))

    def test_exports_turnover_and_complete_import(self):
        from turnover_periods import dated_report
        from turnover_report import report
        from complete_transfer import import_complete
        from upgrade_core import Workspace
        for symbol in 'BBP':self.c.record_symbol(symbol,15)
        path=self.root/'history.csv';self.c.export(path)
        with path.open(encoding='utf-8-sig',newline='') as f:rows=list(csv.reader(f))
        self.assertIn('B=闲赢',rows[0][2])
        self.assertEqual([r[2] for r in rows[1:]],list('BBP'))
        self.assertEqual([D(r[3]) for r in rows[1:]],[15,15,-15])
        self.assertEqual([r[4] for r in dated_report(self.c.ledger.path,symbol_direction='P')['rows']],list('BBP'))
        self.assertEqual([r[1] for r in report(self.c.ledger.path,symbol_direction='P')['rows']],list('BBP'))
        archive=self.c.backup_now();before=self.raw(self.c)
        destination=Workspace(self.root/'imported')
        try:import_complete(destination,archive['path'])
        finally:destination.audit.close()
        other=self.open(self.root/'imported','P')
        try:
            self.assertEqual(self.raw(other),before)
            self.assertEqual(D(other.snapshot()['funds']),2015)
            other.record_symbol('B',15)
            self.assertEqual(D(other.snapshot()['funds']),2030)
            self.assertEqual(other.self_check(True)['status'],'passed')
        finally:other.close(False);other.workspace.audit.close()

    def test_boundary_settings_and_period_change_reopen_can_record(self):
        from turnover_periods import new_period
        for direction in ('B','P'):
            with self.subTest(direction=direction):
                c=self.open(self.root/('boundary-'+direction),direction)
                try:
                    c.modification.set('clock.rate','100')
                    for _ in range(2500):c.record_symbol('B',0)
                    self.assertFalse(c.snapshot()['backup_blocked'])
                    old_archive=c.snapshot()['backup']['file']
                    c.modification.finish_clock()
                    c.modification.set('current.goal','1234.56')
                    c.modification.set('wage.rate','90')
                    new_period(c)
                    w=c.workspace;c.close(False);w.audit.close()
                    c=self.open(w.root,direction)
                    v=c.snapshot()
                    self.assertFalse(v['backup_blocked'],v['backup'])
                    self.assertNotEqual(v['backup']['file'],old_archive)
                    self.assertEqual(v['modification']['clock'][1]['count'],2500)
                    self.assertEqual(v['modification']['settings']['current.goal'],'1234.56')
                    self.assertEqual(v['modification']['wage_total']['count'],2500)
                    self.assertTrue(Path(old_archive).exists())
                    c.record_symbol('P',0)
                    self.assertEqual(c.snapshot()['state']['S'],2501)
                    self.assertEqual(c.self_check(True)['status'],'passed')
                finally:
                    if not c.closed:c.close(False)
                    c.workspace.audit.close()


if __name__=='__main__':unittest.main()
