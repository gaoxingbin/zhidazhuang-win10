"""B140 exact amount labels, baseline and current terminal horizontal guide."""
import tempfile
import tkinter as tk
import unittest
from datetime import datetime
from decimal import Decimal
from types import SimpleNamespace

from daily_capital_curves_119 import (CurveRounds, DailyCapitalCurves,
                                      draw_curve)


def row(day, balance):
    return {"closed_at":f"2026-11-{day:02d}T20:00:00-05:00",
            "balance":str(balance)}


def get_text(canvas, tag):
    ids = canvas.find_withtag(tag)
    return [canvas.itemcget(i, "text") for i in ids]


class B140GraphTests(unittest.TestCase):
    def setUp(self):
        self.root = tk.Tk()
        self.root.geometry("1150x720")
        self.canvas = tk.Canvas(self.root, width=920, height=450, bg="white")
        self.canvas.pack()
        self.root.update()

    def tearDown(self):
        self.root.destroy()

    def test_large_decline_is_readable_with_exact_start_end_and_guide(self):
        points = [
            ("2026-11-18T20:00:00-05:00", Decimal("13000.00")),
            ("2026-11-19T20:00:00-05:00", Decimal("10900.00")),
            ("2026-11-20T20:00:00-05:00", Decimal("7200.00")),
            ("2026-11-21T20:00:00-05:00", Decimal("3200.25"))]
        draw_curve(self.canvas, points, absolute=True)
        self.assertEqual(get_text(self.canvas,"curve_start_amount"),
                         ["起点 $13,000.00"])
        self.assertEqual(get_text(self.canvas,"curve_end_amount"),
                         ["$3,200.25"])
        self.assertGreaterEqual(len(get_text(self.canvas,"curve_y_tick")),4)
        self.assertTrue(all(s.startswith("$") for s in get_text(self.canvas,"curve_y_tick")))
        self.assertEqual(len(self.canvas.find_withtag("curve_terminal_guide")),1)
        self.assertEqual(len(self.canvas.find_withtag("curve_terminal_dot")),1)
        self.assertEqual(len(self.canvas.find_withtag("curve_end_label_box")),1)
        guide = self.canvas.coords(self.canvas.find_withtag("curve_terminal_guide")[0])
        dot = self.canvas.coords(self.canvas.find_withtag("curve_terminal_dot")[0])
        terminal_center = (dot[1] + dot[3]) / 2
        self.assertAlmostEqual(guide[1], terminal_center)
        self.assertAlmostEqual(guide[3], terminal_center)
        self.assertEqual(len(self.canvas.find_withtag("curve_series")),1)

    def test_single_point_flat_and_no_data_states(self):
        p=[("2026-11-21T20:00:00-05:00",Decimal("45000.01"))]
        draw_curve(self.canvas,p,absolute=True)
        self.assertEqual(get_text(self.canvas,"curve_start_amount"),["起点 $45,000.01"])
        self.assertEqual(get_text(self.canvas,"curve_end_amount"),["$45,000.01"])
        self.assertEqual(len(self.canvas.find_withtag("curve_series")),0)
        draw_curve(self.canvas,[],absolute=True)
        self.assertEqual(get_text(self.canvas,"curve_empty"),["暂无有效收盘记录"])
        self.assertEqual(get_text(self.canvas,"curve_end_amount"),[])

    def test_zero_balance_and_percent_fractional_amount(self):
        p=[("2026-11-18",Decimal("100.125")),
           ("2026-11-19",Decimal("0"))]
        draw_curve(self.canvas,p,absolute=True)
        self.assertEqual(get_text(self.canvas,"curve_start_amount"),["起点 $100.12"])
        self.assertEqual(get_text(self.canvas,"curve_end_amount"),["$0.00"])


class B140WindowsTests(unittest.TestCase):
    def test_current_and_historical_window_follow_daily_edits(self):
        from capital_curve_corrections_139 import CapitalCurveEdits
        with tempfile.TemporaryDirectory() as folder:
            root=tk.Tk()
            root.geometry("1200x750")
            try:
                rows=[row(18,13000),row(19,7000),row(20,3200)]
                app=SimpleNamespace(root=root,busy=False,view={"funds":3200,"virtual":{"initial":15000}})
                daily=SimpleNamespace(rows=rows,load_error=None)
                display=DailyCapitalCurves(app,daily,folder)
                display.open(False)
                display.open(True)
                root.update()
                for historical in (False,True):
                    w,_=display.windows[historical]
                    canvases=[x for x in w.winfo_children() if isinstance(x,tk.Canvas)]
                    # Canvas is nested inside a ttk.Frame.
                    def walk(w):
                        result=[]
                        for child in w.winfo_children():
                            result.append(child)
                            result.extend(walk(child))
                        return result
                    c=next(x for x in walk(w) if isinstance(x,tk.Canvas))
                    self.assertEqual(get_text(c,"curve_end_amount"),["$3,200.00"])
                    self.assertEqual(get_text(c,"curve_start_amount"),["起点 $15,000.00"])
                edits=CapitalCurveEdits(folder)
                start=rows[0]["closed_at"]
                edits.save(start,start,14000,4000,3200,rows[-1]["closed_at"])
                for w,refresh in display.windows.values():
                    refresh()
                root.update()
                for w,_ in display.windows.values():
                    def walk(w):
                        result=[]
                        for child in w.winfo_children():
                            result.append(child)
                            result.extend(walk(child))
                        return result
                    c=next(x for x in walk(w) if isinstance(x,tk.Canvas))
                    self.assertEqual(get_text(c,"curve_end_amount"),["$3,200.00"])
                    self.assertEqual(get_text(c,"curve_start_amount"),["起点 $15,000.00"])
                app.view["funds"] = "3711.50"
                app.view["virtual"]["initial"] = 15511.50
                display.refresh_open_windows()
                root.update()
                for w,_ in display.windows.values():
                    def walk(w):
                        result=[]
                        for child in w.winfo_children():
                            result.append(child)
                            result.extend(walk(child))
                        return result
                    c=next(x for x in walk(w) if isinstance(x,tk.Canvas))
                    self.assertEqual(get_text(c,"curve_end_amount"),["$3,711.50"])
                    self.assertEqual(get_text(c,"curve_start_amount"),["起点 $15,511.50"])
                self.assertEqual(app.view["funds"],"3711.50")
                self.assertEqual(len(rows),3)
                self.assertEqual(rows[0]["balance"],"13000")
                for w,_ in display.windows.values():
                    w.destroy()
            finally:
                root.destroy()


if __name__=="__main__":
    unittest.main()
