"""Native Tk regression for a history table that stays open across new closures."""
import sys
import tempfile
import tkinter as tk
import unittest
from pathlib import Path
from tkinter import ttk
from types import SimpleNamespace

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'core')]
from app_controller import Controller
from feature_hubs_43 import FeatureHubs43

class HistoryRefreshTest(unittest.TestCase):
    def test_open_history_table_refreshes_without_reopening(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            c=Controller(folder)
            root=tk.Tk()
            root.withdraw()
            try:
                app=SimpleNamespace(root=root,tk=tk,view=c.snapshot(),summary_windows=[])
                hub=FeatureHubs43.__new__(FeatureHubs43)
                hub.app=app
                hub._money_table()
                win,refresh=app.summary_windows[0]
                def trees(widget):
                    return [w for child in widget.winfo_children() for w in ([child] if isinstance(child,ttk.Treeview) else trees(child))]
                tree,=trees(win)
                self.assertEqual(len(tree.get_children()),0)
                for i in range(1,3):
                    c.record('P','100')
                    app.view=c.finish_money_round()
                    root.after(0,refresh)
                    root.update()
                    self.assertTrue(win.winfo_exists())
                    self.assertEqual(len(tree.get_children()),i)
                    self.assertEqual(int(tree.item(str(i-1),'values')[3]),i)
                    self.assertEqual(int(tree.item(str(i-1),'values')[4]),-100)
                self.assertEqual(len(app.summary_windows),1)
                win.destroy()
            finally:
                root.destroy()
                c.close(False)
if __name__=='__main__':unittest.main()
