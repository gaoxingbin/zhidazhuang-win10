import unittest
from pathlib import Path
import sys
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'core')]
from downwind_recovery import Downwind,rate_value

class RecoveryTests(unittest.TestCase):
    def play(self,sequence,direction='B'):
        d=Downwind()
        for r in sequence:d.record(r,direction)
        return d
    def test_ignored_favorable_prefix_and_one_round(self):
        d=self.play('BBBBPB')
        self.assertEqual(len(d.rounds),1)
        r=d.rounds[0]
        self.assertEqual((r['peak'],r['to_peak'],r['peak_to_half'],r['total_half'],r['total_zero']),(1,1,1,2,2))
    def test_two_stages(self):
        d=self.play('PPPPPBBBPPBBBB')
        r=d.rounds[0]
        self.assertEqual((r['peak'],r['to_peak'],r['peak_to_half'],r['total_half'],r['peak_to_zero'],r['total_zero']),(5,5,3,8,9,14))
    def test_new_peak_invalidates_prior_half(self):
        d=self.play('PPPBBPPPBBBB')
        r=d.rounds[0]
        self.assertEqual((r['peak'],r['to_peak'],r['peak_to_half'],r['total_half'],r['total_zero']),(4,8,2,10,12))
    def test_unfinished_and_sort(self):
        d=self.play('PBPP')
        self.assertTrue(d.active)
        self.assertIsNone(d.view()[0]['total_zero'])
    def test_player_symmetry(self):
        b=self.play('PPPBBPPPBBBB','B')
        p=self.play('BBBPPBBBPPPP','P')
        self.assertEqual(b.rounds,p.rounds)
    def test_rate(self):
        self.assertEqual(rate_value('110'),'110')
        for bad in ('',0,-1,'nan'):
            with self.assertRaises(ValueError):rate_value(bad)
if __name__=='__main__':unittest.main()
