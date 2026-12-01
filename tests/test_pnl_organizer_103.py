"""103: red/blue olive sorting only affects the organizer's display."""
import copy
import unittest
from decimal import Decimal

from pnl_organizer import (
    PnlOrganizer, ordered_organizer_entries, sort_organizer_entries,
    moved_organizer_entries,
)


class OliveOrganizer103Tests(unittest.TestCase):
    def setUp(self):
        self.rows = [
            {'id': '1', 'profit': '-3', 'bet': '3', 'funds': '900'},
            {'id': '2', 'profit': '8', 'bet': '8', 'funds': '908'},
            {'id': '3', 'profit': '-17', 'bet': '17', 'funds': '891'},
            {'id': '4', 'profit': '30', 'bet': '30', 'funds': '921'},
            {'id': '5', 'profit': '0', 'bet': '0', 'funds': '921'},
            {'id': '6', 'profit': '-0.1', 'bet': '0.1', 'funds': '920.9'},
            {'id': '7', 'profit': '11', 'bet': '11', 'funds': '931.9'},
            {'id': '8', 'profit': '-4', 'bet': '4', 'funds': '927.9'},
            {'id': '9', 'profit': '2', 'bet': '2', 'funds': '929.9'},
        ]
        self.entries = ordered_organizer_entries(self.rows)

    def ids(self, entries):
        return [rid for rid, _ in entries]

    def test_normal_keeps_original_mixed_order(self):
        self.assertEqual(self.ids(sort_organizer_entries(self.entries)), ['1','2','3','4','7','8','9'])
        self.assertEqual(self.ids(sort_organizer_entries(self.entries,'normal')), self.ids(self.entries))

    def test_red_on_top_biggest_win_and_loss_meet(self):
        ordered = sort_organizer_entries(self.entries,'win_top')
        self.assertEqual(self.ids(ordered), ['9','2','7','4','3','8','1'])
        amounts = [a for _,a in ordered]
        self.assertEqual((amounts[3],amounts[4]),(Decimal('30'),Decimal('-17')))

    def test_red_on_bottom_biggest_win_and_loss_meet(self):
        ordered = sort_organizer_entries(self.entries,'loss_top')
        self.assertEqual(self.ids(ordered), ['1','8','3','4','7','2','9'])
        amounts = [a for _,a in ordered]
        self.assertEqual((amounts[2],amounts[3]),(Decimal('-17'),Decimal('30')))

    def test_three_modes_dont_modify_ledger_or_saved_manual_order(self):
        before = copy.deepcopy(self.rows)
        entries = list(self.entries)
        for mode in ('normal','win_top','loss_top'):
            sorted_entries = sort_organizer_entries(entries,mode)
            self.assertEqual({k:v for k,v in sorted_entries},{k:v for k,v in entries})
        self.assertEqual(self.rows, before)
        self.assertEqual(entries,self.entries)

    def test_equal_amounts_keep_existing_relative_order(self):
        items = [('a',Decimal('20')),('b',Decimal('20')),
                 ('c',Decimal('-5')),('d',Decimal('-5'))]
        self.assertEqual(self.ids(sort_organizer_entries(items,'win_top')),
                         ['a','b','c','d'])
        self.assertEqual(self.ids(sort_organizer_entries(items,'loss_top')),
                         ['c','d','a','b'])

    def test_hides_zero_and_point_one_before_sorting(self):
        for mode in ('normal','win_top','loss_top'):
            self.assertNotIn('5',self.ids(sort_organizer_entries(self.entries,mode)))
            self.assertNotIn('6',self.ids(sort_organizer_entries(self.entries,mode)))

    def test_always_bottom_aligned_to_last_real_bp_row(self):
        organizer = PnlOrganizer.__new__(PnlOrganizer)
        organizer.source_rows = self.rows
        organizer.hidden = set()
        organizer.order = []
        organizer.cells = {}
        for mode in ('normal','win_top','loss_top'):
            organizer.sort_mode = mode
            organizer._recalculate()
            self.assertEqual(len(organizer.cells),len(self.entries))
            self.assertEqual(list(organizer.cells), ['3','4','5','6','7','8','9'])
            self.assertEqual(set(k for k,_ in organizer.cells.values()),set(self.ids(self.entries)))
            # The original B/P rows are never touched.
            self.assertEqual(self.rows[8]['profit'],'2')

    def test_202_delete_refresh_and_new_bp_rows_stay_bottom_aligned(self):
        org = PnlOrganizer.__new__(PnlOrganizer)
        org.source_rows = [{'id':str(i), 'count':i, 'profit':'40' if i % 2 else '-20'}
                           for i in range(1, 1501)]
        org.hidden, org.order, org.overrides = set(), [], {}
        org.round_modes = {1490: 'win_top'}
        org.sort_mode = 'normal'
        original = copy.deepcopy(org.source_rows)
        org._recalculate()
        for mode in ('normal', 'win_top', 'loss_top', 'normal'):
            org.sort_mode = mode
            org.hidden.update({'1498', '1499', '1500', '5'})
            org._recalculate()
            n = len(org.display_entries)
            self.assertEqual(list(org.cells), [str(i) for i in range(1501-n,1501)])
            self.assertEqual(list(org.cells.values()), org.display_entries)
            self.assertEqual(dict(org.display_entries), dict(ordered_organizer_entries(original, org.hidden)))
            self.assertEqual(org.source_rows, original)
        org.source_rows = original + [{'id':'1501', 'count':1501, 'profit':'0.1'}]
        org._recalculate()
        self.assertEqual(list(org.cells)[-1], '1501')
        org.hidden = {row['id'] for row in org.source_rows}
        org._recalculate()
        self.assertEqual(org.cells, {})

    def test_only_restart_adds_one_divider_per_boundary(self):
        organizer = PnlOrganizer.__new__(PnlOrganizer)
        organizer.hidden = set()
        organizer.order = []
        organizer.round_modes = {}
        organizer.sort_mode = 'normal'
        organizer.source_rows = [dict(row, count=i) for i, row in enumerate(self.rows, 1)]
        writes = []
        organizer._change = lambda *args: writes.append(dict(organizer.round_modes)) or True
        organizer.repaint_values = lambda: None

        organizer.set_sort('win_top')
        self.assertEqual(organizer.dividers, {})
        organizer.mark_round(0)
        organizer.mark_round(4)
        organizer.mark_round(4)
        organizer.set_sort('loss_top')
        self.assertEqual(writes, [{4: 'normal'}])
        self.assertEqual(organizer.dividers, {'4': (4, False)})

    def test_restart_line_sits_above_its_rounds_numbers(self):
        org = PnlOrganizer.__new__(PnlOrganizer)
        org.hidden, org.order = set(), []
        org.round_modes = {}
        org.sort_mode = 'normal'
        org.schedule_draw = org.repaint_values = lambda: None
        org._change = lambda *args: org._recalculate() or True
        profits = ['10', '-20', '0.1', '-0.1', '30', '-40', '0.1', '50', '-60', '0.1']
        rows = [dict(id=str(i), count=i, profit=p) for i, p in enumerate(profits, 1)]
        org.prepare(rows)
        org.mark_round(4)
        org.mark_round(7)
        # Numbers under each line are exactly that round's numbers.
        order = list(org.cells)
        for (count, above), first in ((mark, slot) for slot, mark in org.dividers.items()):
            self.assertTrue(above)
            under = [org.cells[slot][0] for slot in order[order.index(first):]]
            self.assertEqual(under[0], {4: '5', 7: '8'}[count])
        org.set_round_sort(4, 'win_top')
        first = next(slot for slot, mark in org.dividers.items() if mark[0] == 4)
        self.assertEqual(org.cells[first][1], 30)

    def test_global_history_and_independent_rounds(self):
        org = PnlOrganizer.__new__(PnlOrganizer)
        org.hidden, org.order = set(), []
        org.round_modes = {}
        org.sort_mode = 'normal'
        org.schedule_draw = org.repaint_values = lambda: None
        org._change = lambda *args: org._recalculate() or True
        rows = [dict(row, count=number) for row, number in zip(
            self.rows, (2498,2499,2500,2501,2502,2503,2504,2505,2506))]
        org.prepare(rows[3:], rows)
        org.mark_round(2500)
        org.set_round_sort(2500, 'win_top')
        self.assertEqual(list(org.cells)[:3], ['3','4','5'])
        self.assertEqual(self.ids(org.display_entries), ['1','2','3','9','7','4','8'])
        org.mark_round(2504)
        org.set_round_sort(2504, 'loss_top')
        self.assertEqual(self.ids(org.display_entries), ['1','2','3','7','4','8','9'])
        org.set_round_sort(2500, 'normal')
        self.assertEqual(list(org.cells)[:5], ['3','4','5','6','7'])
        org.set_sort('win_top')
        self.assertEqual(self.ids(org.display_entries), ['9','2','7','4','3','8','1'])
        org.set_sort('normal')
        self.assertEqual(list(org.cells), ['3','4','5','6','7','8','9'])
        self.assertEqual(set(org.round_modes), {2500,2504})

    def test_direct_sort_buttons_restore_bp_order_and_allow_drag(self):
        organizer = PnlOrganizer.__new__(PnlOrganizer)
        organizer.source_rows = self.rows
        organizer.hidden = set()
        organizer.order = []
        organizer.cells = {}
        organizer.sort_mode = 'normal'
        organizer._recalculate()
        organizer.repaint_values = lambda: None
        for mode, sign in (('loss_top', -1), ('win_top', 1)):
            organizer.set_sort(mode)
            self.assertEqual(organizer.sort_mode, mode)
            self.assertGreater(sign * organizer.display_entries[0][1], 0)
        organizer.set_sort('normal')
        self.assertEqual(list(organizer.cells), ['3','4','5','6','7','8','9'])
        organizer.set_sort('win_top')
        observed=[]
        organizer._change = lambda hidden,ids:observed.append(ids) or True
        ordered = moved_organizer_entries(organizer.display_entries,'9','4')
        self.assertTrue(organizer.move('9','4'))
        self.assertEqual(organizer.sort_mode,'normal')
        self.assertEqual(observed[0],self.ids(ordered))


if __name__ == '__main__':
    unittest.main()
