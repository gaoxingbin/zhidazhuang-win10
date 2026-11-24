"""Verify the B146 reminder is editable and isolated from application actions."""
import tkinter as tk
from tkinter import ttk
from types import SimpleNamespace
from unittest.mock import Mock
import unittest
from small_round_ui_144 import SmallRoundUI


class SmallRoundGoal146Test(unittest.TestCase):
    def test_numeric_input(self):
        for value in ('', '0', '0.1', '500', '500.25', '.5', '500.'):
            self.assertTrue(SmallRoundUI.valid_profit_target(value), value)
        for value in ('abc', '-5', '1.2.3', '500x'):
            self.assertFalse(SmallRoundUI.valid_profit_target(value), value)

    def test_reminder_is_white_editable_and_calls_no_account_actions(self):
        try:
            root = tk.Tk()
        except tk.TclError as error:
            self.skipTest(str(error))
        try:
            parent = ttk.Frame(root)
            parent.pack()
            controller = Mock()
            app = SimpleNamespace(
                tk=tk, ttk=ttk, root=root, action_widgets=[],
                ui_fonts={'core_value': ('Arial', 10, 'bold')},
                controller=controller, busy=False, submit=Mock(),
                bet=tk.StringVar(root, value='15'))
            ui = SmallRoundUI(app, parent)
            self.assertEqual(ui.button.cget('style'), 'SmallRound.TButton')
            self.assertEqual(ui.restart_button.cget('style'), 'SmallRound.TButton')
            self.assertEqual(ui.control_font.cget('size'), 12)
            self.assertEqual(ui.control_font.cget('weight'), 'bold')
            ui.fit_controls(400)
            self.assertEqual(ui.control_font.cget('size'), 10)
            self.assertEqual(int(ui.profit_target_entry.cget('width')), 4)
            ui.fit_controls(700)
            self.assertEqual(ui.control_font.cget('size'), 12)
            ui.profit_target_entry.insert(0, '500')
            root.update_idletasks()
            self.assertEqual(ui.profit_target.get(), '500')
            self.assertEqual(ui.profit_target_entry.cget('background'), '#ffffff')
            self.assertEqual(ui.profit_target_entry.cget('state'), 'normal')
            self.assertEqual(ui.profit_target_entry.winfo_manager(), 'pack')
            ui.render(dict(status='测试', hands=0, zero=0, banker=0, player=0,
                           wins=0, losses=0))
            self.assertEqual(ui.profit_target.get(), '500')
            self.assertEqual(app.bet.get(), '15')
            self.assertEqual(controller.mock_calls, [])
            app.submit.assert_not_called()
            self.assertNotIn(ui.profit_target_entry, app.action_widgets)
        finally:
            root.destroy()
