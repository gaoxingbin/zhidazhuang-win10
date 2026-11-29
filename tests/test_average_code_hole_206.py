import unittest
from code_hole_169 import average_present

class AverageCodeHoleTests(unittest.TestCase):
    def test_positive(self):
        self.assertEqual(average_present(dict(active=True,hands=4,banker=3,player=1,net='100'),'150'),('25','#bd1935'))
    def test_negative(self):
        self.assertEqual(average_present(dict(active=True,hands=4,banker=1,player=3,net='-200'),'150'),('-25','#1558bb'))
    def test_reset(self):
        self.assertEqual(average_present(dict(active=True,hands=0),'150'),('0','#222222'))
    def test_inactive(self):
        self.assertEqual(average_present(dict(active=False,hands=0),'150')[0],'—')
    def test_overflow(self):
        self.assertEqual(average_present(dict(active=True,hands=2,banker=1,player=1,net='-10'),'150')[0],'负溢出')
    def test_half_up(self):
        self.assertEqual(average_present(dict(active=True,hands=2,banker=2,player=0,net='5'),'150')[0],'3')
        self.assertEqual(average_present(dict(active=True,hands=4,banker=1,player=3,net='-290'),'150')[0],'-3')
