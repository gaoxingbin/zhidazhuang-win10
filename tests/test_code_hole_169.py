import json
import tempfile
import unittest
import sys
from pathlib import Path
from decimal import Decimal
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'core')]
from small_round_144 import summarize
from code_hole_169 import present, value, save, load

def project(rows):
    result=summarize([(json.dumps({'a':s,'b':b}),json.dumps({'D':p})) for s,b,p in rows],'1000')
    return dict(result,active=True)

class CodeHoleTests(unittest.TestCase):
    def test_confirmed_loss_and_offset(self):
        rows=[('P',50,-50)]*10
        self.assertEqual(present(project(rows),'100'),('-500','#1558bb'))
        rows.append(('B',120,114))
        self.assertEqual(present(project(rows),'100'),('-480','#1558bb'))
        self.assertEqual(present(project([('P',80,-80)]),'100'),('-20','#1558bb'))
    def test_profit_and_zero(self):
        self.assertEqual(present(project([('B',400,380),('P',180,-180)]),'100'),('200','#bd1935'))
        self.assertEqual(present(project([]),'100'),('0','#222222'))
        self.assertEqual(present(project([('B',0,0)]),'100'),('0','#222222'))
        self.assertIsNone(value(project([]),''))
        self.assertIsNone(value(dict(project([]),active=False),'100'))
    def test_change_base_replays_same_projection_and_preferences(self):
        v=project([('P',50,-50)])
        before=dict(v)
        self.assertEqual(value(v,'100'),Decimal('-50'))
        self.assertEqual(value(v,'80'),Decimal('-30'))
        self.assertEqual(v,before)
        with tempfile.TemporaryDirectory() as d:
            save(d,'100')
            self.assertEqual(load(d),'100')
            save(d,'')
            self.assertEqual(load(d),'')
    def test_unknown_nominal_does_not_fabricate(self):
        v=summarize([(json.dumps({'a':'P'}),json.dumps({'D':-50}))],'1000')
        self.assertIsNone(value(dict(v,active=True),'100'))
