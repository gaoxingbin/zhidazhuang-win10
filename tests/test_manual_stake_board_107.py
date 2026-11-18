"""107: manual note board has no connection to betting or account calculations."""
import tempfile
import unittest
import sys
from pathlib import Path
import tkinter as tk

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))

from manual_stake_board import FILENAME, FIELDS, ManualStakeBoard, load_notes, save_notes


class ManualStakeBoard107(unittest.TestCase):
    def test_notes_are_independent_and_survive_reopen(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / FILENAME
            self.assertEqual(load_notes(path), {key: "" for key in FIELDS})
            save_notes(path, {"banker_plan": "20/40/80",
                              "banker_current": "40",
                              "player_plan": "10/20/30",
                              "player_current": "20"})
            self.assertEqual(load_notes(path)["banker_plan"], "20/40/80")
            self.assertEqual(load_notes(path)["player_current"], "20")
            path.write_text("{invalid json", encoding="utf-8")
            self.assertEqual(load_notes(path), {key: "" for key in FIELDS})

    def test_clear_current_keeps_plan_and_other_side(self):
        with tempfile.TemporaryDirectory() as temp:
            root = tk.Tk()
            try:
                root.geometry("1120x400")
                board = ManualStakeBoard(root, temp)
                board.pack(fill="x")
                root.update()
                self.assertFalse(board._stacked)
                board.values["banker_plan"].set("20/40/80")
                board.values["banker_current"].set("40")
                board.values["player_plan"].set("10/20/30")
                board.values["player_current"].set("20")
                board.clear_current("banker")
                self.assertEqual(board.values["banker_current"].get(), "")
                self.assertEqual(board.values["banker_plan"].get(), "20/40/80")
                self.assertEqual(board.values["player_current"].get(), "20")
                self.assertEqual(load_notes(board.notes_path)["banker_plan"], "20/40/80")
                board.values["banker_current"].set("80")
                board.clear_current("player")
                self.assertEqual(board.values["player_current"].get(), "")
                self.assertEqual(board.values["banker_current"].get(), "80")
                board.save_now()
                second = ManualStakeBoard(root, temp)
                self.assertEqual(second.values["banker_plan"].get(), "20/40/80")
                self.assertEqual(second.values["banker_current"].get(), "80")
                second.destroy()
                board.destroy()
            finally:
                root.destroy()

    def test_text_caret_keys_do_not_navigate_chart(self):
        # Chart window key bindings must not steal Left/Right/Home/End
        # while the user edits the manual plan or current-bet fields.
        from types import SimpleNamespace
        from stock_kline_ui import StockKLineWindow
        root = tk.Tk()
        try:
            entry = tk.Entry(root)
            chart = StockKLineWindow.__new__(StockKLineWindow)
            for key in ("key_left", "key_right", "key_home", "key_end"):
                self.assertIsNone(getattr(chart, key)(SimpleNamespace(widget=entry)))
        finally:
            root.destroy()

    def test_centered_in_both_responsive_layouts(self):
        with tempfile.TemporaryDirectory() as temp:
            root = tk.Tk()
            try:
                root.geometry("1130x350")
                board = ManualStakeBoard(root, temp)
                board.pack(fill="x")
                root.update()
                self.assertFalse(board._stacked)
                for width in (1130, 670, 1130):
                    root.geometry(f"{width}x350")
                    root.update()
                    self.assertEqual(board._stacked, width < 870)
                    content_mid = board.content.winfo_rootx() + board.content.winfo_width() / 2
                    pane_mid = board.winfo_rootx() + board.winfo_width() / 2
                    self.assertLessEqual(abs(content_mid - pane_mid), 16)
                board.destroy()
            finally:
                root.destroy()


if __name__ == "__main__":
    unittest.main()
