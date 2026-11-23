"""B139 absolute current/history curves, editable anchors and safe daily deltas."""
import json
import tempfile
import tkinter as tk
from tkinter import ttk
import unittest
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from capital_curve_corrections_139 import (
    CapitalCurveEdits, raw_segments, corrected_segments,
    combined_history, validate_amount, FILE_NAME,
)
from daily_capital_curves_119 import CurveRounds, DailyCapitalCurves


def row(day, balance):
    return {
        "closed_at": f"2026-11-{day:02d}T20:00:00-05:00",
        "balance": str(balance),
    }


class CapitalAmounts139Test(unittest.TestCase):
    def test_start_now_and_future_daily_change_without_double_counting(self):
        with tempfile.TemporaryDirectory() as d:
            rows = [row(1, 1000), row(2, 1100), row(3, 1050)]
            rounds = CurveRounds(d)
            raw = raw_segments(rows, rounds)
            self.assertEqual([b for _, b in raw[0]["points"]],
                             [Decimal("1000"), Decimal("1100"), Decimal("1050")])
            self.assertEqual(corrected_segments(raw, CapitalCurveEdits(d))[0]["current_balance"], 1050)
            start = raw[0]["key"]
            edit = CapitalCurveEdits(d)
            edit.save(start, start, "2000.25", "2050.25",
                      raw[0]["points"][-1][1], raw[0]["points"][-1][0])
            self.assertEqual([v for _, v in corrected_segments(raw, edit)[0]["points"]],
                             [Decimal("2000.25"), Decimal("2100.25"), Decimal("2050.25")])
            later = corrected_segments(raw_segments(rows + [row(4, 1200)], rounds),
                                       CapitalCurveEdits(d))[0]
            self.assertEqual([v for _, v in later["points"]],
                             [Decimal("2000.25"), Decimal("2100.25"),
                              Decimal("2050.25"), Decimal("2200.25")])
            self.assertEqual(len(CapitalCurveEdits(d).audit), 1)
            with self.assertRaises(ValueError):
                validate_amount("-0.01")
            with self.assertRaises(ValueError):
                validate_amount("NaN")

    def test_one_daily_close_has_two_visible_points_after_manual_correction(self):
        with tempfile.TemporaryDirectory() as d:
            rows = [row(1, 1000)]
            raw = raw_segments(rows, CurveRounds(d))
            edits = CapitalCurveEdits(d)
            edits.save(raw[0]["key"], raw[0]["key"], "1000", "950", 1000, row(1, 1000)["closed_at"])
            seg = corrected_segments(raw, CapitalCurveEdits(d))[0]
            self.assertEqual([v for _,v in seg["points"]], [1000, 950])
            more = corrected_segments(raw_segments(rows+[row(2,1100)],CurveRounds(d)),CapitalCurveEdits(d))[0]
            self.assertEqual([v for _,v in more["points"]], [1000,950,1050])

    def test_history_rounds_propagate_corrected_end_without_mutating_close_records(self):
        with tempfile.TemporaryDirectory() as d:
            rows = [row(1,1000), row(2,1100), row(3,1050)]
            rounds = CurveRounds(d)
            raw = raw_segments(rows, rounds)
            edits = CapitalCurveEdits(d)
            edits.save(raw[0]["key"],raw[0]["key"],"2000","2050",1050,row(3,1050)["closed_at"])
            rounds.finish(rows,1060,datetime.fromisoformat("2026-11-03T21:00:00-05:00"))
            segments = corrected_segments(raw_segments(rows+[row(4,1200)],CurveRounds(d)),
                                          CapitalCurveEdits(d))
            self.assertEqual(len(segments),2)
            self.assertTrue(segments[0]["archived"])
            self.assertEqual(segments[0]["current_balance"],2060)
            self.assertEqual(segments[1]["start_balance"],2060)
            self.assertEqual(segments[1]["current_balance"],2200)
            self.assertEqual(combined_history(segments)[-1][1],2200)
            self.assertEqual(rows[0]["balance"],"1000")
            self.assertEqual(rows[-1]["balance"],"1050")
            self.assertEqual(len(edits.audit),1)

    def test_independent_file_rejects_corruption_and_keeps_source_untouched(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/FILE_NAME
            path.write_text('{"schema":2,"rounds":{}}',encoding="utf-8")
            before=path.read_bytes()
            with self.assertRaises(ValueError):
                CapitalCurveEdits(d)
            self.assertEqual(path.read_bytes(),before)


class CapitalAmountsUI139Test(unittest.TestCase):
    def test_both_windows_show_editable_start_now_fields_and_save_without_real_account_write(self):
        with tempfile.TemporaryDirectory() as d:
            root = tk.Tk()
            root.geometry("1250x800")
            try:
                rows = [row(1,1000), row(2,1100)]
                daily=SimpleNamespace(rows=rows,load_error=None)
                app=SimpleNamespace(root=root,busy=False,view={"funds":1100})
                ui=DailyCapitalCurves(app,daily,d)
                ui.open(False)
                ui.open(True)
                root.update()
                def descendants(w):
                    children=w.winfo_children()
                    return children + [x for ch in children for x in descendants(ch)]
                now_window=ui.windows[False][0]
                hist_window=ui.windows[True][0]
                for w in (now_window,hist_window):
                    entries=[ch for ch in descendants(w) if isinstance(ch,ttk.Entry)]
                    # ttk.Combobox also subclasses Entry; actual amount boxes only.
                    entries=[ch for ch in entries if not isinstance(ch,ttk.Combobox)]
                    self.assertEqual(len(entries),2)
                    self.assertEqual(entries[0].get(),"1000")
                    self.assertEqual(entries[1].get(),"1100")
                    buttons=[ch for ch in descendants(w) if isinstance(ch,ttk.Button)]
                    self.assertIn("保存金额修正",[b.cget("text") for b in buttons])
                entries=[ch for ch in descendants(now_window)
                         if isinstance(ch,ttk.Entry) and not isinstance(ch,ttk.Combobox)]
                entries[0].delete(0,"end")
                entries[0].insert(0,"45000")
                entries[1].delete(0,"end")
                entries[1].insert(0,"44800")
                buttons=[ch for ch in descendants(now_window) if isinstance(ch,ttk.Button)]
                save=next(b for b in buttons if b.cget("text")=="保存金额修正")
                with patch("daily_capital_curves_119.messagebox.askyesno",return_value=True):
                    save.invoke()
                result=corrected_segments(raw_segments(rows,CurveRounds(d)),CapitalCurveEdits(d))[0]
                self.assertEqual(result["start_balance"],45000)
                self.assertEqual(result["current_balance"],44800)
                self.assertEqual(rows,[row(1,1000),row(2,1100)])
                self.assertEqual(app.view["funds"],1100)
                self.assertEqual(len(ui.windows),2)
                for wnd,_ in ui.windows.values():
                    wnd.destroy()
            finally:
                root.destroy()


if __name__ == "__main__":
    unittest.main()
