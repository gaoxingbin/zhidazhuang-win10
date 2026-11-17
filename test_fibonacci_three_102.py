"""102: visual-only 3-line Fibonacci mode, full ratio mathematics preserved."""
import unittest
import sys
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0, str(Path(__file__).resolve().parent / 'core'))
from fibonacci_extensions_98 import BASE_RATIOS, ratio_levels, nearest_three, nearest_two
from fibonacci_wave_92 import levels_for_wave
from auto_wave_fib_96 import nearby_levels
from stock_kline_ui import StockKLineWindow


class FibonacciThreeOnly102(unittest.TestCase):
    def test_three_neighbors_at_current_level(self):
        cases = {
            .236: (0.0, .236, .382),
            .382: (.236, .382, .5),
            .5: (.382, .5, .618),
            .618: (.5, .618, .786),
            .786: (.618, .786, .833),
            1.0: (.833, 1.0, 1.272),
        }
        for p, expected in cases.items():
            with self.subTest(p=p):
                self.assertEqual(nearest_three(p), expected)

    def test_between_and_beyond_extensions(self):
        self.assertEqual(nearest_three(.4), (.382, .5, .618))
        self.assertEqual(nearest_three(1.9), (1.833, 2.0, 2.236))
        self.assertEqual(nearest_three(2.0), (1.833, 2.0, 2.236))
        self.assertEqual(nearest_three(3.5), (3.382, 3.5, 3.618))
        self.assertEqual(len(nearest_three(12.0)), 3)

    def test_all_computation_preserved(self):
        self.assertEqual(BASE_RATIOS[:8], (0.0,.236,.382,.5,.618,.786,.833,1.0))
        points=[[5,100.0],[10,80.0],[15,88.0]]
        self.assertEqual(len(levels_for_wave(points,show_all=True)), len(BASE_RATIOS))
        self.assertEqual(tuple(r for r,_ in levels_for_wave(points)), (.5,.618))
        self.assertEqual(nearest_two(.5, forward_only=True), (.5,.618))

    def test_two_or_three_manual_visible_no_future_data(self):
        w=StockKLineWindow.__new__(StockKLineWindow)
        class Flag:
            def __init__(self,val):self.val=val
            def get(self):return self.val
        w.show_all_fib=Flag(True)
        w.model=SimpleNamespace(
            highs=[100,100,90,80,81,83,88,89,90,90],
            lows=[90,90,80,80,80,80,80,85,86,88])
        w.visible=lambda:(0,10)
        w.selected=6
        entry={"tool":"黄金分割","points":[[1,100.0],[3,80.0]]}
        values=w._fibonacci_values(entry)
        self.assertEqual(len(values),3)
        self.assertEqual(tuple(r for r,_ in values),(.382,.5,.618))
        w.show_all_fib.val=False
        self.assertEqual(len(w._fibonacci_values(entry)),2)
        w.show_all_fib.val=True
        w.model.highs.append(1000000)
        self.assertEqual(values,w._fibonacci_values(entry))  # invisible future hand ignored

    def test_three_manual_two_point_down_and_up(self):
        w=StockKLineWindow.__new__(StockKLineWindow)
        w.show_all_fib=SimpleNamespace(get=lambda:True)
        w.model=SimpleNamespace(highs=[100]*10,lows=[80]*10)
        w.visible=lambda:(0,10)
        w.selected=None
        d={"tool":"波段对比","points":[[1,100.],[3,80.],[6,87.64]]}
        u={"tool":"波段对比","points":[[1,80.],[3,100.],[6,92.36]]}
        self.assertEqual([r for r,_ in w._fibonacci_values(d)],[.236,.382,.5])
        self.assertEqual([r for r,_ in w._fibonacci_values(u)],[.236,.382,.5])

    def test_auto_wave_three_only(self):
        w=StockKLineWindow.__new__(StockKLineWindow)
        w.show_all_fib=SimpleNamespace(get=lambda:True)
        w.model=SimpleNamespace(closes=[90.0])
        seg=(SimpleNamespace(price=100.0),SimpleNamespace(price=80.0))
        value=w._auto_wave_levels(seg,1)
        self.assertEqual([r for r,_ in value],[.382,.5,.618])
        self.assertEqual([round(p,2) for _,p in value],[87.64,90.0,92.36])

if __name__=="__main__":
    unittest.main()
