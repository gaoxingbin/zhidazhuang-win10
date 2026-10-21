"""Synthetic cross-version transfers; no user database is accessed."""
from pathlib import Path
import json, sqlite3, sys, tempfile, unittest, subprocess, threading, queue
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'core'))
from app_controller import Controller
from upgrade_core import Workspace
from complete_transfer import import_complete,complete_fingerprint,edition_directory
from backup_core import file_sha256,restore

class TransferTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
        a=Controller(self.root/'old');a.set_initial('12345')
        for result,bet,manual in [('P',30,False),('P',40,False),('B',50,False),('B',60,True),('P',0,False)]:a.record(result,bet,manual=manual)
        a.record(None,cash=200);a.record(None,cash=-25)
        a.append_virtual(250,'target-1');a.append_virtual(75,'target-2')
        a.set_tiers([33,111,222,333],[44,155,299,499]);a.save_preview(9999,'闲')
        a.ledger.store.db.execute('CREATE TABLE preserved_future_notes(id INTEGER PRIMARY KEY,note TEXT,raw BLOB)')
        a.ledger.store.db.execute('INSERT INTO preserved_future_notes VALUES(?,?,?)',(1,'额外资料不能丢失',b'\x00\xff'))
        a.ledger.store.db.commit()
        self.view=a.snapshot();self.old_db=a.ledger.path;self.archive=Path(a.backup_now()['path']);a.close(False)
        self.fingerprint=complete_fingerprint(self.old_db);self.old_hash=file_sha256(self.old_db)
        b=Controller(self.root/'new');b.record('B',12);self.target_db=b.ledger.path;b.close(False)
        self.target_hash=file_sha256(self.target_db);self.workspace=Workspace(self.root/'new')
    def tearDown(self):
        self.workspace.audit.close()
        import gc
        gc.collect()
        self.temp.cleanup()
    def assert_import(self,outcome):
        self.assertEqual(complete_fingerprint(self.workspace.active_path()),self.fingerprint)
        self.assertEqual(file_sha256(self.old_db),self.old_hash)
        self.assertEqual(file_sha256(self.target_db),self.target_hash)
        self.assertTrue(Path(outcome['safety_backup']).is_file())
        restored=self.root/'check-safety.sqlite';restore(outcome['safety_backup'],restored)
        self.assertEqual(complete_fingerprint(restored),complete_fingerprint(self.target_db))
        b=Controller(self.root/'new')
        self.assertEqual(b.snapshot()['state'],self.view['state'])
        self.assertEqual(b.snapshot()['virtual'],self.view['virtual'])
        self.assertEqual(b.snapshot()['funds'],self.view['funds'])
        self.assertEqual(b.controls.tiers('current'),self.view['tiers']['current'])
        self.assertEqual(b.controls.tiers('history'),self.view['tiers']['history'])
        b.record('B',10);self.assertEqual(b.snapshot()['state']['S'],6);b.close(False)
    def test_profile(self):self.assert_import(import_complete(self.workspace,self.root/'old'/'active.json'))
    def test_database(self):self.assert_import(import_complete(self.workspace,self.old_db))
    def test_zip(self):self.assert_import(import_complete(self.workspace,self.archive))
    def test_duplicate(self):
        import_complete(self.workspace,self.archive);before=self.workspace.active_path()
        outcome=import_complete(self.workspace,self.archive)
        self.assertEqual(outcome['status'],'already_current');self.assertEqual(self.workspace.active_path(),before)
        self.assertEqual(complete_fingerprint(before),self.fingerprint)
    def test_active_source_rejected(self):
        a=Controller(self.root/'old')
        try:
            with self.assertRaises(RuntimeError):import_complete(self.workspace,self.root/'old'/'active.json')
            self.assertEqual(self.workspace.active_path(),self.target_db)
        finally:a.close(False)
    def test_rollback(self):
        for phase in ('source_verified','before_activation','after_activation'):
            def fail(current):
                if current==phase:raise OSError('injected '+phase)
            with self.assertRaises(OSError):import_complete(self.workspace,self.archive,fail)
            self.assertEqual(self.workspace.active_path(),self.target_db)
            self.assertEqual(file_sha256(self.target_db),self.target_hash)
    def test_backup_failure(self):
        with patch('upgrade_core.backup',side_effect=OSError('injected disk full')):
            with self.assertRaises(OSError):import_complete(self.workspace,self.archive)
        self.assertEqual(self.workspace.active_path(),self.target_db)
        self.assertEqual(file_sha256(self.target_db),self.target_hash)
    def test_process_crash_recovery(self):
        code="""import sys
from upgrade_core import Workspace
from complete_transfer import import_complete
def hook(phase):
    if phase=='after_activation':
        print('READY',flush=True)
        sys.stdin.buffer.read(1)
import_complete(Workspace(sys.argv[1]),sys.argv[2],hook)
"""
        import os
        child=subprocess.Popen([sys.executable,'-c',code,str(self.workspace.root),str(self.archive)],env=dict(os.environ,PYTHONPATH=str(ROOT/'core')),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
        messages=queue.Queue();threading.Thread(target=lambda:messages.put(child.stdout.readline()),daemon=True).start()
        try:
            self.assertEqual(messages.get(timeout=30).strip(),'READY')
        finally:
            child.kill();child.wait(timeout=30)
            child.stdin.close();child.stdout.close();child.stderr.close()
        recovered=Workspace(self.workspace.root)
        self.assertEqual(recovered.active_path(),self.target_db)
        self.assertEqual(file_sha256(self.target_db),self.target_hash)
        self.assertEqual(file_sha256(self.old_db),self.old_hash)
    def test_bad_archive(self):
        bad=self.root/'broken.zip';bad.write_bytes(b'bad data')
        with self.assertRaises(Exception):import_complete(self.workspace,bad)
        self.assertEqual(self.workspace.active_path(),self.target_db)
    def test_nonledger(self):
        bad=self.root/'other.sqlite';db=sqlite3.connect(bad);db.execute('CREATE TABLE x(a)');db.close()
        with self.assertRaises(Exception):import_complete(self.workspace,bad)
        self.assertEqual(self.workspace.active_path(),self.target_db)
    def test_profile_escape(self):
        bad=self.root/'active.json';bad.write_text(json.dumps({'format':1,'database':'../escape.sqlite'}))
        with self.assertRaises(ValueError):import_complete(self.workspace,bad)
        self.assertEqual(self.workspace.active_path(),self.target_db)
    def test_separate_default(self):self.assertEqual(edition_directory().name,'ZhiDaZhuang16-Compact-v0521')

if __name__=='__main__':unittest.main(verbosity=2)
