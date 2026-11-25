import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'core')]
from small_round_144 import SmallRound

def db_at(path, rows):
    db=sqlite3.connect(path)
    db.execute('CREATE TABLE events(id INTEGER PRIMARY KEY,request_id TEXT,payload TEXT,state TEXT,global_count INTEGER,valid INTEGER)')
    net=0
    for i,(request,side,profit) in enumerate(rows,1):
        net+=profit
        db.execute('INSERT INTO events VALUES(?,?,?,?,?,1)',(i,request,json.dumps({'a':side}),json.dumps({'D':profit,'L':net,'V':0}),i))
    db.commit()
    return db

class Recovery(unittest.TestCase):
    def test_legacy_marker_reopens_corrected_database_without_reset(self):
        with tempfile.TemporaryDirectory() as d:
            old=str(Path(d)/'old.db'); new=str(Path(d)/'new.db')
            a=db_at(old,[('a','B',95),('b','P',-50)])
            b=db_at(new,[('a','B',95),('b','P',-50),('c','B',95)])
            try:
                s=SmallRound(d)
                s.path.write_text(json.dumps(dict(count=2,initial='1045',revision=[old,''])),encoding='utf-8')
                before=b.execute('SELECT * FROM events').fetchall()
                v=s.view(b,3,'1140',(new,'r1'))
                self.assertTrue(v['active'])
                self.assertEqual((v['hands'],v['net'],v['initial']),(1,'95','1045'))
                self.assertEqual(b.execute('SELECT * FROM events').fetchall(),before)
                self.assertEqual(s.view(b,3,'1140',(new,'r1')),v)
            finally:
                a.close(); b.close()

    def test_stable_anchor_renumber_and_recompute_start_balance(self):
        with tempfile.TemporaryDirectory() as d:
            old=str(Path(d)/'old.db'); new=str(Path(d)/'new.db')
            a=db_at(old,[('a','B',95),('b','P',-50)])
            b=db_at(new,[('b','P',-50),('c','B',95)])
            try:
                s=SmallRound(d)
                s.restart(a,2,'1045',(old,''))
                v=s.view(b,2,'1045',(new,'r2'))
                self.assertTrue(v['active'])
                self.assertEqual((v['start_count'],v['hands'],v['initial'],v['net']),(1,1,'950','95'))
            finally:
                a.close(); b.close()

    def test_missing_anchor_never_resets_or_fabricates_history(self):
        with tempfile.TemporaryDirectory() as d:
            old=str(Path(d)/'old.db'); new=str(Path(d)/'new.db')
            a=db_at(old,[('a','B',95)])
            b=db_at(new,[('other','B',95)])
            try:
                s=SmallRound(d)
                s.restart(a,1,'1095',(old,''))
                marker=s.path.read_bytes()
                v=s.view(b,1,'1095',(new,'r3'))
                self.assertFalse(v['active'])
                self.assertEqual(v['account_assets'],'1095')
                self.assertEqual(s.path.read_bytes(),marker)
            finally:
                a.close(); b.close()
