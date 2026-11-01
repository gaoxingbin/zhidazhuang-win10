"""Independent checks for visible Player B=win/P=loss and unchanged old data."""
from pathlib import Path
from decimal import Decimal as D
from unittest.mock import patch
import csv, json, sys, tempfile, unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'core')]
from desktop_app import boot, displayed_result
from result_notation import translate
from history_edit import prepare_edit, finish_edit

class ResultNotation(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.c=self.open('P')
    def open(self,direction):
        with patch('edition.DIRECTION',direction):return boot(self.tmp.name)
    def close(self):
        self.c.close(False);self.c.workspace.audit.close()
    def tearDown(self):
        if not self.c.closed:self.close()
        self.tmp.cleanup()
    def events(self):
        return self.c.ledger.store.db.execute('SELECT id,payload,state FROM events ORDER BY id').fetchall()
    def test_full_amount_zero_cents_tie_and_cash(self):
        expected=D(2000)
        for visible,stake,sign,raw in [('B','15',1,'P'),('P','15',-1,'B'),('B','0.10',1,'P'),('P','0.01',-1,'B'),('B','0',1,'P')]:
            v=self.c.record_input(visible,stake);expected+=D(stake)*sign
            self.assertEqual(D(v['funds']),expected)
            self.assertEqual(v['state']['E'],raw)
            self.assertEqual(D(v['state']['D']),D(stake)*sign)
        before=self.c.snapshot();self.c.record_input('T',100)
        self.assertEqual(self.c.snapshot()['state'],before['state'])
        self.c.record_input(None,cash=50)
        self.assertEqual(D(self.c.snapshot()['funds']),expected+50)
        self.assertEqual(self.c.self_check(True)['status'],'passed')
    def test_legacy_reopen_restore_export_no_double_swap(self):
        # Original Player data used raw P for a win and raw B for a loss.
        self.c.record('P',15);self.c.record('B',7)
        old=self.events();snapshot=self.c.snapshot();archive=self.c.backup_now()
        for restore in (False,True,False):
            workspace=self.c.workspace;self.c.close(False)
            if restore:workspace.restore_backup(archive['path'])
            workspace.audit.close()
            self.c=self.open('P')
            self.assertEqual(self.events(),old)
            for key in ('state','funds','virtual','modification'):
                self.assertEqual(self.c.snapshot()[key],snapshot[key])
            with patch('edition.DIRECTION','P'):
                self.assertEqual([displayed_result(r['result']) for r in self.c.batch_rows()['rows']],['B','P'])
        path=Path(self.tmp.name)/'export.csv';self.c.export(path,'history')
        with path.open(encoding='utf-8-sig',newline='') as stream:rows=list(csv.reader(stream))
        self.assertIn('B=闲赢/P=庄输',rows[0][2])
        self.assertEqual([r[2] for r in rows[1:]],['B','P'])
        self.assertEqual([D(r[3]) for r in rows[1:]],[D(15),D(-7)])
        self.assertEqual(self.events(),old)
        self.assertEqual(D(self.c.record_input('B',15)['funds']),D(2023))
    def test_visible_correction_and_delete_replay(self):
        self.c.record_input('P',15);self.c.record_input('P',10);self.c.record_input('B',5)
        workspace=self.c.workspace;self.c.close(False)
        plan=prepare_edit(workspace,{1:{'a':translate('B','P'),'b':15}},reason='visible B wins')
        finish_edit(workspace,plan['ticket'],True,confirm_virtual=True)
        workspace.audit.close()
        self.c=self.open('P')
        self.assertEqual(D(self.c.snapshot()['funds']),D(2010))
        self.assertEqual(self.c.self_check(True)['status'],'passed')
        workspace=self.c.workspace;self.c.close(False)
        plan=prepare_edit(workspace,deletes=[2],reason='delete visible loss')
        finish_edit(workspace,plan['ticket'],True,confirm_virtual=True)
        workspace.audit.close()
        self.c=self.open('P')
        self.assertEqual(D(self.c.snapshot()['funds']),D(2020))
        self.assertEqual(self.c.self_check(True)['status'],'passed')
    def test_mapping_and_invalid_results(self):
        for direction in ('B','P'):
            for result in ('B','P','T',None,''):
                self.assertEqual(translate(translate(result,direction),direction),result)
        for invalid in ('庄','X',1,'BB'):
            with self.assertRaises(ValueError):self.c.record_input(invalid,15)
        self.assertEqual(self.c.snapshot()['state']['S'],0)
    def test_banker_still_charges_five_percent(self):
        self.close();self.c=self.open('B')
        self.assertEqual(D(self.c.record_input('B',15)['state']['D']),D('14.25'))
        self.assertEqual(D(self.c.record_input('P',15)['state']['D']),D(-15))
        self.assertEqual(D(self.c.snapshot()['funds']),D('1999.25'))

if __name__=='__main__':unittest.main()
