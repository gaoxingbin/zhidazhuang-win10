import unittest, tempfile, sys, json
from decimal import Decimal as D
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'core')]
from app_controller import Controller

class SmallRound144Test(unittest.TestCase):
    def test_restart_isolation_and_exact_committed_amounts(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as a, tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as b:
            c,d=Controller(a),Controller(b)
            try:
                for x in (c,d):
                    x.set_initial('13000')
                    x.record('B','100');x.record('P','50')
                def assert_same(v,w):
                    for k in ('state','funds','virtual','strategy_state','display','modification'):
                        self.assertEqual(v[k],w[k],k)
                def events(x):
                    rows=x.ledger.store.db.execute('SELECT payload,state FROM events ORDER BY id').fetchall()
                    def accounting(raw):
                        p=json.loads(raw);p.pop('_commission_played_at',None);return p
                    return [(accounting(raw),state) for raw,state in rows]
                before=events(c)
                v=c.restart_small_round()
                self.assertEqual(events(c),before)
                self.assertEqual(v['hands'],0)
                self.assertEqual(D(v['initial']),D('13045'))
                for side,bet in [('B','150'),('P','150'),('B','0'),('P','0'),('T','900')]:
                    v=c.record(side,bet);w=d.record(side,bet)
                    assert_same(v,w)
                r=v['small_round']
                self.assertEqual((r['hands'],r['wins'],r['losses'],r['zero']),(4,1,1,2))
                self.assertEqual((r['banker'],r['player']),(2,2))
                self.assertEqual(D(r['gained']),D('142.5'))
                self.assertEqual(D(r['lost']),D('150'))
                self.assertEqual(D(r['net']),D('-7.5'))
                self.assertEqual(D(r['avg_net_loss']),D('1.875'))
                self.assertEqual(D(r['win_rate']),D('50'))
                self.assertEqual(v['state']['S'],6)
                self.assertEqual(events(c),events(d))
                before=events(c)
                z=c.restart_small_round()
                self.assertEqual(z['hands'],0)
                self.assertEqual(D(z['initial']),D(v['funds']))
                self.assertEqual(events(c),before)
                v=c.record('P','25');w=d.record('P','25')
                assert_same(v,w)
                self.assertEqual(v['small_round']['hands'],1)
                self.assertEqual(v['state']['S'],7)
                self.assertEqual(events(c),events(d))
                c.close(False);c=Controller(a)
                self.assertEqual(c.snapshot()['small_round']['hands'],1)
            finally:
                c.close(False);d.close(False)
