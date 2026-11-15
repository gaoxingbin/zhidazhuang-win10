"""81858-78: independent organizer display never mutates source accounting rows."""
import copy
import unittest
from pnl_organizer import ordered_organizer_entries

class Organizer78Tests(unittest.TestCase):
    def setUp(self):
        self.rows = [
            {'id':1, 'profit':'-180', 'funds':'999', 'bet':'100'},
            {'id':2, 'profit':'300', 'funds':'1299', 'bet':'100'},
            {'id':3, 'profit':'-250', 'funds':'1049', 'bet':'100'},
            {'id':4, 'profit':'350', 'funds':'1399', 'bet':'100'},
            {'id':5, 'profit':'0', 'funds':'1399', 'bet':'100'},
        ]

    def test_wins_red_section_above_losses_blue_section(self):
        result = ordered_organizer_entries(self.rows, set())
        self.assertEqual([id for id, amount in result], ['2', '4', '1', '3'])
        self.assertEqual([str(amount) for id, amount in result], ['300','350','-180','-250'])

    def test_erase_only_filters_organizer(self):
        before = copy.deepcopy(self.rows)
        result = ordered_organizer_entries(self.rows, {'2','3'})
        self.assertEqual([id for id, amount in result], ['4','1'])
        self.assertEqual(before, self.rows)
        self.assertEqual(self.rows[-1]['funds'],'1399')

    def test_hidden_id_and_zero_are_skipped(self):
        self.assertEqual(ordered_organizer_entries(self.rows, {'1','2','3','4'}), [])

if __name__=='__main__':
    unittest.main()
