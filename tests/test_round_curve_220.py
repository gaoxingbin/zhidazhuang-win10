"""B220: 本回合 funds curve is read-only and click readout shows +win / -loss."""
from pathlib import Path
from decimal import Decimal
import sys, tempfile, unittest
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'core')]
from app_controller import Controller
import click_readout


class RoundCurve(unittest.TestCase):
    def setUp(self):
        self.c = Controller(Path(tempfile.mkdtemp(prefix='zdb-round-curve-220-')))

    def tearDown(self):
        self.c.close(False)

    def snapshot_rows(self):
        return self.c.ledger.store.db.execute('SELECT * FROM events ORDER BY id').fetchall()

    def test_empty_and_live_round(self):
        empty = self.c.current_round_curve()
        self.assertFalse(empty['ended'])
        self.c.record('P', 100)
        self.c.record('P', 100)
        before = self.snapshot_rows()
        data = self.c.current_round_curve()
        self.assertEqual(self.snapshot_rows(), before)  # read only
        self.assertFalse(data['ended'])
        self.assertEqual(Decimal(data['points'][-1][1]), Decimal(self.c.snapshot()['funds']))
        self.assertEqual(Decimal(data['base']), Decimal(self.c.snapshot()['funds']) + 200)

    def test_round_end_and_next_round_baseline(self):
        self.c.record('P', 100)
        self.c.record('B', 100)  # back to even -> round settled
        state = self.c.snapshot()['state']
        data = self.c.current_round_curve()
        if state['F'] == 0:
            self.assertTrue(data['ended'])
        settled = Decimal(self.c.snapshot()['funds'])
        self.c.record('P', 50)
        nxt = self.c.current_round_curve()
        self.assertFalse(nxt['ended'])
        self.assertEqual(nxt['round'], self.c.snapshot()['state']['R'])
        self.assertEqual(Decimal(nxt['base']), settled)
        self.assertEqual(Decimal(nxt['points'][-1][1]), settled - 50)


class Readout(unittest.TestCase):
    def test_signs(self):
        self.assertEqual(click_readout.signed('95'), '+95.00')
        self.assertEqual(click_readout.signed('-1161.5'), '-1,161.50')
        self.assertEqual(click_readout.signed(0), '0.00')
        self.assertIn('（赢）', click_readout.outcome(Decimal('10')))
        self.assertIn('-10.00（输）', click_readout.outcome(Decimal('-10')))

    def test_nearest(self):
        pts = [(10, 0, ['a']), (20, 0, ['b']), (40, 0, ['c'])]
        self.assertEqual(click_readout.nearest(pts, 26)[2], ['b'])
        self.assertEqual(click_readout.nearest(pts, 33)[2], ['c'])
        self.assertEqual(click_readout.nearest(pts, -5)[2], ['a'])


if __name__ == '__main__':
    unittest.main()
