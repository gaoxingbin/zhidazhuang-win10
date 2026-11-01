"""Banker settings, virtual corrections and independent-clock boundaries."""
from pathlib import Path
from decimal import Decimal as D, ROUND_HALF_UP
from unittest.mock import patch
import sys, tempfile, unittest
from types import SimpleNamespace
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT/'core')]
from desktop_app import boot


class MoreControls(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        with patch('edition.DIRECTION', 'B'):
            self.c = boot(self.directory.name)

    def tearDown(self):
        self.c.close(False)
        self.c.workspace.audit.close()
        self.directory.cleanup()

    def test_independent_goals_and_manual_tiers(self):
        c = self.c
        for _ in range(20):
            c.record('P', 15)
        before = c.snapshot()
        for current, history in [('0.1','987.65'),('1234.56','2000'),('99999.99','0.01')]:
            c.modification.set('current.goal', current)
            c.modification.set('history.goal', history)
            after = c.snapshot()
            self.assertEqual(after['funds'], before['funds'])
            self.assertEqual(after['state'], before['state'])
            for side, goal in [('current',current),('history',history)]:
                r = after['modification'][side]
                target = D(goal)*D('1.1')
                avg = (300+target)/20
                self.assertEqual(D(r['target']), target)
                self.assertEqual(r['average'], str(int(avg.quantize(D(1), rounding=ROUND_HALF_UP))))
                self.assertEqual(r['dynamic'], [int((avg*D(i)/10).quantize(D(1), rounding=ROUND_HALF_UP)) for i in range(13,26)])
        c.set_tiers([15,85,200,250],[30,100,300,400])
        c.modification.set('current.goal','4000')
        tiers = c.snapshot()['tiers']
        self.assertEqual(tiers['current'], ['15','85','200','250'])
        self.assertEqual(tiers['history'], ['30','100','300','400'])

    def test_clock_locked_history_and_current_recalculation(self):
        c = self.c
        c.modification.set('clock.rate','100')
        for _ in range(20):
            c.record('P',1)
        c.modification.finish_clock()
        for _ in range(10):
            c.record('B',1)
        c.modification.set('clock.rate','90')
        clocks = c.snapshot()['modification']['clock']
        self.assertEqual((clocks[0]['count'],clocks[0]['rate']), (10,'90'))
        self.assertEqual((clocks[1]['count'],clocks[1]['rate']), (20,'100'))
        self.assertEqual(D(clocks[0]['time']['hours_decimal']), D(10)/90)
        self.assertEqual(D(clocks[1]['time']['hours_decimal']), D('0.2'))

    def test_virtual_revision_reset_and_real_account_unchanged(self):
        c = self.c
        c.record('P',15)
        before = c.snapshot()
        c.append_virtual(100,'first')
        c.append_virtual('12.34','second')
        self.assertEqual(D(c.snapshot()['virtual']['target']), D('112.34'))
        c.revise_virtual('second','99.99')
        self.assertEqual(D(c.snapshot()['virtual']['target']), D('199.99'))
        c.remove_virtual_entries(['first','second'])
        self.assertEqual(D(c.snapshot()['virtual']['target']), 0)
        c.append_virtual(100)
        c.reset_virtual()
        after = c.snapshot()
        self.assertEqual(D(after['virtual']['target']), 0)
        self.assertEqual(after['funds'],before['funds'])
        self.assertEqual(after['state'],before['state'])
        self.assertEqual(c.backup_now()['verification']['status'],'passed')

    def test_invalid_inputs_do_not_change_ledger(self):
        c = self.c
        before = c.snapshot()
        for text in ('abc','NaN','Infinity','1000000001','1.001'):
            with self.subTest(text=text), self.assertRaises(ValueError):
                c.record('P',text)
        for key in ('current.goal','history.goal','wage.rate','clock.rate'):
            for text in ('abc','NaN','Infinity','-1','0'):
                with self.subTest(key=key,text=text), self.assertRaises(ValueError):
                    c.modification.set(key,text)
        after = c.snapshot()
        self.assertEqual(after['state'],before['state'])
        self.assertEqual(after['funds'],before['funds'])

    def test_addition_after_natural_zero_survives_next_hand(self):
        c = self.c
        c.record('P',15)
        c.record('B',15)
        c.append_virtual(100)
        for result in ('P','P','B'):
            v = c.record(result,15)
            self.assertEqual(D(v['virtual']['target']),100)
        # A settings change forces full replay; do not rely only on cache.
        c.modification.set('history.goal','1234.56')
        self.assertEqual(D(c.snapshot()['virtual']['target']),100)
        self.assertEqual(c.backup_now()['verification']['status'],'passed')

    def preview(self, goal, stake):
        from modification_ui import ModificationUI
        class Value:
            def __init__(self, value=''):
                self.value = value
            def get(self):
                return self.value
            def set(self, value):
                self.value = value
        ui = object.__new__(ModificationUI)
        ui.data = self.c.snapshot()['modification']
        ui.goal = Value(goal)
        ui.dynamic = Value()
        groups = {k: {s: Value() for s in ('win','loss')} for k in
                  ('preview_totals','preview_averages','history_totals','history_averages')}
        ui.app = SimpleNamespace(view=self.c.snapshot(), bet=Value(stake),
                                 sides={'current':{'average':Value(),'interval':Value()}}, **groups)
        with patch('modification_ui.DIRECTION','B'):
            ui.live()
        return ui

    def test_preview_natural_zero_matches_next_record(self):
        self.c.record('P',15)
        ui = self.preview('1000','20')
        self.assertEqual(D(ui.app.preview_totals['win'].get()),0)
        self.assertEqual(D(ui.app.history_totals['win'].get()),4)
        actual = self.c.record('B',20)
        self.assertEqual(D(actual['virtual']['profit']),D(ui.app.preview_totals['win'].get()))

    def test_live_goal_preview_keeps_previously_reached_nodes(self):
        for result in 'P'*20+'B'*10:
            self.c.record(result,15)
        ui = self.preview('2000','15')
        self.assertEqual(ui.app.sides['current']['average'].get(),'236')
        self.assertEqual(D(ui.app.preview_totals['loss'].get()),D('-2372.50'))
        self.c.modification.set('current.goal','2000')
        actual = self.c.record('P',15)
        self.assertEqual(D(actual['virtual']['profit']),D(ui.app.preview_totals['loss'].get()))


if __name__ == '__main__':
    unittest.main()
