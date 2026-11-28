import unittest
import tempfile
from boll_entry_161 import BollEntry, _Side, NAME, quote, label
from entry_switches_134 import load, save
from entry_amounts_153 import defaults
from entry_catalog_ui_153 import catalogue
from single_player_entry_193 import NAME as SINGLE_PLAYER

class BollEntryTests(unittest.TestCase):
    def test_six_mirrored_entries(self):
        for side in ('B','P'):
            t = _Side()
            self.assertEqual(t.consume(True, 3, 1), (True, False, False))
            t.consume(False, 1, 1)
            self.assertTrue(t.consume(True, 1.5, 1)[0])
            t = _Side()
            t.consume(False, -1, 1)
            self.assertTrue(t.consume(True, 0, 1)[1])
            t = _Side()
            t.consume(True, 1, 1)
            t.consume(False, 0, 1)
            t.consume(False, -1, 1)
            self.assertTrue(t.consume(True, -.5, 1)[1])
            t = _Side()
            self.assertTrue(t.consume(True, -2, 1)[2])
            t = _Side()
            t.consume(False, -2, 1)
            self.assertTrue(t.consume(True, -1, 1)[2])
            self.assertFalse(t.consume(True, -.5, 1)[2])

    def test_mirror_and_ties(self):
        road = 'BBPPBP' * 20 + 'BBBBBBBPPPPPPPPBBPP'
        a, b = BollEntry(), BollEntry()
        seen = set()
        for i, s in enumerate(road):
            x, y = a.consume(s), b.consume('P' if s=='B' else 'B')
            if i < 19:
                self.assertIsNone(x)
            if x:
                seen.add(x[0])
                self.assertEqual(y[0], 'P' if x[0]=='B' else 'B')
                self.assertEqual(y[1],tuple({'上轨':'下轨','下轨':'上轨','中轨':'中轨'}[v] for v in x[1]))
            else:
                self.assertIsNone(y)
            self.assertEqual(a.consume('T'),x)
        self.assertEqual(seen,{'B','P'})

    def test_quote_and_persisted_switch(self):
        state = {'boll_entry_161': ('P', ('中轨',))}
        with tempfile.TemporaryDirectory() as folder:
            self.assertFalse(load(folder)[NAME])
            self.assertIsNone(quote(state,load(folder),defaults(),100,60))
            flags=save(folder,dict(load(folder),**{NAME:True}))
            self.assertEqual(load(folder),flags)
            for basis in (100,120,300):
                q = quote(state,flags,defaults(),basis,60)
                from entry_ratio_154 import amount
                self.assertEqual(q['amount'],amount(basis,60))
                self.assertTrue(label(q).startswith('布林线买闲'))
            self.assertEqual(quote(state,flags,{NAME:'12.5'},100,None)['amount'],'12.5')
            self.assertEqual(quote(state,flags,defaults(),'—',60)['amount'],'0')
            self.assertIsNone(quote({},flags,defaults(),100,60))
        self.assertEqual(len(catalogue()),22)
        self.assertEqual(tuple(row[2] for row in catalogue()[-2:]), (NAME, SINGLE_PLAYER))
