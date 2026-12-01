import unittest
from code_hole_169 import average_present, value

class AverageCodeHoleTests(unittest.TestCase):
    """Average code-hole = small-round code-hole / downwind count."""
    def test_ten_downwind_three_hundred(self):
        # 10 downwind hands, theory 10x150=1500, actual loss 1200: code-hole -300, average -30.
        view=dict(active=True,hands=10,banker=0,player=10,net='-1200')
        self.assertEqual(value(view,'150'),-300)
        self.assertEqual(average_present(view,'150'),('-30','#1558bb'))
    def test_divides_by_downwind_not_total_hands(self):
        # 14 hands, 2 won 12 lost: downwind 10, not 14.
        view=dict(active=True,hands=14,banker=2,player=12,net='-1200')
        self.assertEqual(average_present(view,'150')[0],'-30')
    def test_half_up(self):
        view=dict(active=True,hands=4,banker=0,player=4,net='-590')
        self.assertEqual(average_present(view,'150')[0],'-3')
    def test_no_downwind_shows_dash(self):
        self.assertEqual(average_present(dict(active=True,hands=0,banker=0,player=0,net='0'),'150')[0],'—')
        self.assertEqual(average_present(dict(active=True,hands=4,banker=3,player=1,net='100'),'150')[0],'—')
    def test_inactive(self):
        self.assertEqual(average_present(dict(active=False,hands=0),'150')[0],'—')
    def test_overflow(self):
        self.assertEqual(average_present(dict(active=True,hands=2,banker=1,player=1,net='-10'),'150')[0],'负溢出')
        self.assertEqual(average_present(dict(active=True,hands=3,banker=0,player=3,net='-500'),'150')[0],'负溢出')
