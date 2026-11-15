"""81858-79: manual drag display-only organizer is never an accounting calculation."""
import copy
import unittest
from pnl_organizer import ordered_organizer_entries, moved_organizer_entries

class Organizer79Tests(unittest.TestCase):
    def setUp(self):
        self.rows=[
            {'id':1,'profit':'-180','funds':'3000','bet':'200'},
            {'id':2,'profit':'300','funds':'3300','bet':'300'},
            {'id':3,'profit':'-250','funds':'3050','bet':'250'},
            {'id':4,'profit':'350','funds':'3400','bet':'350'},
            {'id':5,'profit':'0','funds':'3400','bet':'0'},
            {'id':6,'profit':'0.1','funds':'3400.1','bet':'0.1'},
            {'id':7,'profit':'-0.1','funds':'3400','bet':'0.1'},
        ]

    def test_default_is_chronological_no_automatic_win_loss_grouping(self):
        result=ordered_organizer_entries(self.rows)
        self.assertEqual([rid for rid,_ in result], ['1','2','3','4'])
        self.assertEqual([str(a) for _,a in result], ['-180','300','-250','350'])

    def test_ignores_zero_and_point_one_both_signs(self):
        self.assertEqual(len(ordered_organizer_entries(self.rows)),4)

    def test_manual_drag_reorders_one_without_grouping_others(self):
        original=ordered_organizer_entries(self.rows)
        result=moved_organizer_entries(original,'3','1')
        self.assertEqual([rid for rid,_ in result],['3','1','2','4'])
        self.assertEqual([rid for rid,_ in original],['1','2','3','4'])
        moved_to_end=moved_organizer_entries(original,'1','4')
        self.assertEqual([rid for rid,_ in moved_to_end],['2','3','4','1'])
        displayed=ordered_organizer_entries(self.rows, manual_order=[rid for rid,_ in result])
        self.assertEqual(displayed,result)

    def test_delete_and_reorder_never_mutates_actual_records(self):
        before=copy.deepcopy(self.rows)
        result=ordered_organizer_entries(self.rows,hidden={'2'},manual_order=['4','3','1','2'])
        self.assertEqual([rid for rid,_ in result],['4','3','1'])
        self.assertEqual(self.rows,before)

    def test_new_hands_append_after_manually_ordered_entries(self):
        result=ordered_organizer_entries(self.rows,manual_order=['4','1'])
        self.assertEqual([rid for rid,_ in result],['4','1','2','3'])

if __name__=='__main__':
    unittest.main()
