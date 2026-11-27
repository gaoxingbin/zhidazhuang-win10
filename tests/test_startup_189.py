import tkinter as tk
from tkinter import ttk
from types import SimpleNamespace
import unittest

from desktop_app import Desktop


class StartupLedgerTests(unittest.TestCase):
    def test_reopens_with_latest_hand_visible_and_refresh_preserves_scroll(self):
        root = tk.Tk()
        try:
            tree = ttk.Treeview(root, columns=tuple(range(11)), show='headings', height=10)
            tree.pack()
            root.update()
            desktop = SimpleNamespace(tree=tree, batch=tk.StringVar(root))
            rows = [dict(id=i, count=i, result='P', bet=0, profit=0, round=1,
                         round_diff=0, round_profit=0, history_profit=0, funds=0, end='')
                    for i in range(1, 1761)]
            data = dict(batch=1, rows=rows)
            Desktop.render_rows(desktop, data, startup=True)
            root.update()
            self.assertTrue(tree.bbox('1760'))
            self.assertFalse(tree.bbox('1'))
            tree.yview_moveto(0)
            Desktop.render_rows(desktop, data)
            root.update()
            self.assertTrue(tree.bbox('1'))
            self.assertFalse(tree.bbox('1760'))
        finally:
            root.destroy()
