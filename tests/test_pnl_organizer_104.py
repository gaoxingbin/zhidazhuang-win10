"""104: independently saved per-hand edits and selected-range olive sort."""
import copy
import json
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace

from pnl_organizer import (
    PnlOrganizer, ordered_organizer_entries, sort_selected_organizer_entries,
    sort_organizer_entries, parse_organizer_amount,
)


class Organizer104Tests(unittest.TestCase):
    def setUp(self):
        self.rows = [
            {'id':'1','profit':'-10','bet':'10','funds':'900'},
            {'id':'2','profit':'20','bet':'20','funds':'920'},
            {'id':'3','profit':'-40','bet':'40','funds':'880'},
            {'id':'4','profit':'50','bet':'50','funds':'930'},
            {'id':'5','profit':'-5','bet':'5','funds':'925'},
            {'id':'6','profit':'80','bet':'80','funds':'1005'},
            {'id':'7','profit':'-1','bet':'1','funds':'1004'},
            {'id':'8','profit':'11','bet':'11','funds':'1015'},
        ]
        self.original = copy.deepcopy(self.rows)

    def ids(self, entries):
        return [rid for rid, _ in entries]

    def create_organizer(self, path):
        org = PnlOrganizer.__new__(PnlOrganizer)
        org.path = Path(path)/'pnl_organizer_state79.json'
        org.hidden, org.order, org.overrides = org._load()
        org.source_rows = self.rows
        org.sort_mode = 'normal'
        org.tree = SimpleNamespace(winfo_exists=lambda:False, heading=lambda *a, **kw:None)
        org.app = SimpleNamespace(root=None, messagebox=SimpleNamespace(showerror=lambda *a, **kw:None))
        org.schedule_draw = lambda:None
        org._recalculate()
        return org

    def test_selected_olive_sort_changes_only_selected_slots(self):
        items = ordered_organizer_entries(self.rows)
        result = sort_selected_organizer_entries(items, ['2','3','4','5','6'], 'win_top')
        self.assertEqual(self.ids(result), ['1','2','4','6','3','5','7','8'])
        self.assertEqual(result[3][1], Decimal('80'))
        self.assertEqual(result[4][1], Decimal('-40'))
        self.assertEqual([result[i] for i in (0,6,7)],
                         [items[i] for i in (0,6,7)])
        reverse = sort_selected_organizer_entries(items, ['2','3','4','5','6'], 'loss_top')
        self.assertEqual(self.ids(reverse), ['1','5','3','6','4','2','7','8'])
        self.assertEqual(reverse[2][1], Decimal('-40'))
        self.assertEqual(reverse[3][1], Decimal('80'))
        self.assertEqual(self.rows, self.original)

    def test_selected_subset_nonadjacent_other_slots_untouched(self):
        items = ordered_organizer_entries(self.rows)
        changed = sort_selected_organizer_entries(items,['1','3','6','8'])
        self.assertEqual([changed[i] for i in (1,3,4,6)],
                         [items[i] for i in (1,3,4,6)])
        self.assertEqual(set(self.ids(changed)),set(self.ids(items)))

    def test_amount_parser_accepts_signed_decimals_but_not_nonfinite(self):
        self.assertEqual(parse_organizer_amount('+90.25'), Decimal('90.25'))
        self.assertEqual(parse_organizer_amount('-1,200'), Decimal('-1200'))
        self.assertEqual(parse_organizer_amount('0'), Decimal('0'))
        for value in ('abc','', 'NaN','Infinity','-Infinity'):
            with self.assertRaises(ValueError):
                parse_organizer_amount(value)

    def test_edit_saved_and_restored_without_touching_bp_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            org=self.create_organizer(tmp)
            self.assertTrue(org.edit_amount('2', '500'))
            self.assertTrue(org.edit_amount('3', '-90'))
            self.assertTrue(org.edit_amount('4', '0'))
            self.assertEqual(dict(org.entries)['2'],Decimal('500'))
            self.assertEqual(dict(org.entries)['3'],Decimal('-90'))
            self.assertEqual(dict(org.entries)['4'],Decimal('0'))
            saved=json.loads((Path(tmp)/'pnl_organizer_state79.json').read_text(encoding='utf-8'))
            self.assertEqual(saved['overrides'],{'2':'500','3':'-90','4':'0'})
            reopened=self.create_organizer(tmp)
            self.assertEqual(dict(reopened.entries)['2'], Decimal('20'))
            self.assertEqual(dict(reopened.entries)['3'], Decimal(self.rows[2]['profit']))
            self.assertEqual(dict(reopened.entries)['4'], Decimal('50'))
            self.assertEqual(self.rows, self.original)
            self.assertEqual(self.rows[1]['profit'], '20')
            self.assertEqual(self.rows[2]['funds'], '880')

    def test_revert_override_to_original_and_legacy_saved_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'pnl_organizer_state79.json'
            path.write_text('{"hidden":["8"],"order":["4","1"]}',encoding='utf-8')
            org=self.create_organizer(tmp)
            self.assertEqual(org.order,['4','1'])
            self.assertEqual(org.hidden,{'8'})
            self.assertTrue(org.edit_amount('4', '70'))
            self.assertEqual(org.overrides,{'4':'70'})
            self.assertTrue(org.edit_amount('4', '50'))
            self.assertEqual(org.overrides,{})
            self.assertEqual(org.hidden,{'8'})
            self.assertEqual(self.rows,self.original)

    def test_sort_persists_order_with_existing_overrides(self):
        with tempfile.TemporaryDirectory() as tmp:
            org=self.create_organizer(tmp)
            org.edit_amount('2','200')
            before=self.ids(org.display_entries)
            self.assertTrue(org.sort_selected(['2','3','4','5','6'],'win_top'))
            self.assertEqual(self.ids(org.display_entries),
                             ['1','4','6','2','3','5','7','8'])
            self.assertEqual(self.ids(org.display_entries)[:1],before[:1])
            self.assertEqual(self.ids(org.display_entries)[-2:],before[-2:])
            reread=self.create_organizer(tmp)
            self.assertEqual(self.ids(reread.entries),self.ids(org.entries))
            self.assertEqual(dict(reread.entries)['2'],Decimal('20'))
            self.assertEqual(self.rows,self.original)

    def test_inline_edit_changes_magnitude_without_changing_other_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            org = self.create_organizer(tmp)
            for rid, raw, expected in [('3','30','-30'),('2','100','100'),
                                        ('3','0','-0'),('3','20','-20')]:
                before = dict(org.entries)
                org.editor = SimpleNamespace(get=lambda:raw, destroy=lambda:None)
                org.editor_rid = rid
                self.assertEqual(org._commit_inline_editor(), 'break')
                self.assertIsNone(org.editor)
                after = dict(org.entries)
                self.assertEqual(after[rid], Decimal(expected))
                self.assertEqual({k:v for k,v in after.items() if k != rid},
                                 {k:v for k,v in before.items() if k != rid})
                self.assertEqual(self.rows, self.original)

    def test_manual_zero_is_visible_in_global_sort(self):
        entries=ordered_organizer_entries(self.rows,overrides={'4':'0'})
        self.assertIn('4',self.ids(sort_organizer_entries(entries,'win_top')))
        self.assertIn('4',self.ids(sort_organizer_entries(entries,'loss_top')))
        self.assertEqual(self.rows,self.original)


if __name__=='__main__':
    unittest.main()
