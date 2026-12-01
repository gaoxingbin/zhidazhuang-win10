"""Regression tests for the two display-only 113 interface changes."""
import json
import tempfile
import unittest
from pathlib import Path

from grey_manual_notes_112 import NOTE_FILENAME, load_notes, save_notes


class TestStakeMemo113(unittest.TestCase):
    def test_empty_and_text_roundtrip(self):
        with tempfile.TemporaryDirectory() as temp:
            self.assertEqual(load_notes(temp), "")
            save_notes(temp, "20/60/80")
            self.assertEqual(load_notes(temp), "20/60/80")
            save_notes(temp, "100/100/100")
            self.assertEqual(load_notes(temp), "100/100/100")
            self.assertEqual(
                json.loads((Path(temp) / NOTE_FILENAME).read_text(encoding="utf-8")),
                {"stake_note": "100/100/100"},
            )

    def test_legacy_two_field_note_does_not_become_a_bet(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / NOTE_FILENAME
            path.write_text(
                json.dumps({"win_press": "60/120", "loss_recovery": "60/120"}),
                encoding="utf-8")
            self.assertEqual(load_notes(temp), "")

    def test_notes_do_not_touch_the_account(self):
        with tempfile.TemporaryDirectory() as temp:
            ledger = Path(temp) / "active.sqlite"
            ledger.write_bytes(b"LEAVE ACCOUNT ALONE")
            save_notes(temp, "60/120/180")
            self.assertEqual(ledger.read_bytes(), b"LEAVE ACCOUNT ALONE")

    def test_clear_button_and_large_scrollable_hubs(self):
        try:
            import tkinter as tk
            from tkinter import ttk
            root = tk.Tk()
        except Exception as error:
            self.skipTest("native Tk display unavailable: " + str(error))
        try:
            root.withdraw()
            from grey_manual_notes_112 import GreyManualNotes
            from feature_hubs_43 import FeatureHubs43
            from types import SimpleNamespace
            with tempfile.TemporaryDirectory() as temp:
                note = GreyManualNotes(root, temp)
                note.pack()
                note.value.set("100/100/100")
                note.save_now()
                self.assertEqual(load_notes(temp), "100/100/100")
                note.clear_button.invoke()
                self.assertEqual(load_notes(temp), "")
                self.assertEqual(note.value.get(), "")
                note.destroy()

                left=ttk.Frame(root)
                right=ttk.Frame(root)
                left.pack()
                right.pack()
                app=SimpleNamespace(root=root,tk=tk,action_widgets=[])
                hubs=FeatureHubs43(app,left,right)
                for side in ("current","history"):
                    hubs._build(side)
                    self.assertEqual(len(hubs.groups[side]),7 if side=="current" else 5)
                    group,button,name = hubs.groups[side][0]
                    self.assertIn("14",str(button.cget("font")))
                    self.assertEqual(group.winfo_manager(),"")
                    # Expand and collapse must still work, with no app logic called.
                    button.invoke()
                    self.assertEqual(group.winfo_manager(),"pack")
                    button.invoke()
                    self.assertEqual(group.winfo_manager(),"")
                    win=hubs.windows[side]
                    root.update_idletasks()
                    self.assertTrue(any(isinstance(w,ttk.Scrollbar)
                        for frame in win.winfo_children()
                        for w in frame.winfo_children()
                        for sub in w.winfo_children()
                        for w in (sub,*sub.winfo_children())))
                    win.destroy()
        finally:
            root.destroy()


if __name__ == "__main__":
    unittest.main()
