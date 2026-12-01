import tempfile
import unittest
from entry_amounts_153 import KEYS, defaults, load, save, apply_amount, display
from entry_catalog_ui_153 import catalogue, build_catalogue, buy_side
from eight_entry_133 import EIGHT_NAMES
from rolling_entry_143 import proposal
from casino_road_141 import PATTERNS
from single_player_entry_193 import NAME as SINGLE_PLAYER


class EntryAmountsTests(unittest.TestCase):
    def test_nineteen_existing_models_without_recognizer_changes(self):
        self.assertEqual(len(catalogue()), 22)
        self.assertEqual(len(set(KEYS)), 22)
        self.assertEqual(tuple(row[2] for row in catalogue()), KEYS)
        self.assertEqual(KEYS[:8], EIGHT_NAMES)

    def test_save_reload_zero_decimal_and_failed_save_preserves_settings(self):
        with tempfile.TemporaryDirectory() as directory:
            amounts = defaults()
            amounts.update({'二加一': '100', 'B:PBP': '0.1', '单跳': '0'})
            saved = save(directory, amounts)
            self.assertEqual(load(directory), saved)
            with self.assertRaises(ValueError):
                save(directory, dict(saved, **{'二加一': 'wrong'}))
            self.assertEqual(load(directory), saved)

    def test_selected_name_and_own_amount_appear_together_without_mutation(self):
        chosen = dict(name='二加一', amount='40', direction='B', count=1)
        result = apply_amount(chosen, {}, {'二加一':'100'})
        self.assertEqual(result['amount'], '100')
        self.assertIn('二加一', display(result))
        self.assertIn('100', display(result))
        self.assertEqual(chosen['amount'], '40')
        self.assertIs(apply_amount(chosen, {}, defaults()), chosen)
        self.assertEqual(apply_amount(chosen, {}, {'二加一':'0.1'})['amount'], '0.1')
        self.assertEqual(apply_amount(chosen, {}, {'二加一':'0'})['amount'], '0')
        self.assertIsNone(apply_amount(None, {}, {'二加一':'100'}))

    def test_each_casino_pattern_uses_own_amount_after_existing_arbitration(self):
        for side, patterns in PATTERNS.items():
            for i, pattern in enumerate(patterns, 1):
                state = {'casino_rolling_matches': ((side, pattern),)}
                chosen = dict(name='赌场图形', amount='50', direction=side, count=1)
                result = apply_amount(chosen, state, {'{}:{}'.format(side,pattern):'123.45'})
                self.assertEqual(result['amount'], '123.45')
                self.assertIn(str(i), result['name'])
                self.assertIn('123.45', display(result))

    def test_fresh_independent_settings_work_without_legacy_amounts(self):
        from entry_amounts_153 import configured_proposal
        state = dict(models=(), graph_models=('单拍连',), active=True,
                     stake='', full_board_pattern='')
        chosen = configured_proposal(state, {}, '', {}, {}, '', False, {'单拍连':'100'})
        self.assertEqual((chosen['name'], chosen['amount']), ('单拍连', '100'))
        state.update(models=('三珠路','二加一'), graph_models=(), stake='40')
        chosen = configured_proposal(state, {}, '', {}, {}, '', False, {'二加一':'100'})
        self.assertEqual((chosen['name'], chosen['amount']), ('二加一','100'))
        self.assertIn('100', display(chosen))


class NativeCatalogueTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import tkinter as tk
        from tkinter import ttk
        from types import SimpleNamespace
        try:
            cls.root = tk.Tk()
        except tk.TclError as exc:
            import sys
            if sys.platform == 'win32':
                raise
            raise unittest.SkipTest('Native display unavailable: '+str(exc))
        cls.app = SimpleNamespace(tk=tk, ttk=ttk)

    @classmethod
    def tearDownClass(cls):
        cls.root.destroy()

    def test_nineteen_visible_cells_alignment_white_inputs_and_original_callbacks(self):
        from entry_switches_134 import defaults as switches
        tk, ttk = self.app.tk, self.app.ttk
        frame = ttk.Frame(self.root)
        frame.pack(fill='both', expand=True)
        calls = []
        box, variables, cells, amounts = build_catalogue(
            self.app, frame, switches(), lambda n,v:calls.append((n,v.get())),
            tk.StringVar(self.root, value='05. 拍拍连'), defaults())
        for width in (900, 1120):
            self.root.geometry('{}x820'.format(width))
            self.root.update()
            self.assertEqual(len(cells), 22)
            self.assertEqual(len(amounts), 22)
            self.assertEqual(len(variables), 12)
            self.assertEqual(len([w for w in box.winfo_children() if isinstance(w, ttk.Separator)]), 1)
            rows = {'B': [], 'P': []}
            for (_, _, key), cell in zip(catalogue(), cells):
                side = buy_side(key)
                grid = cell.grid_info()
                if side is None:
                    self.assertEqual(int(grid['columnspan']), 3)
                    continue
                self.assertEqual(int(grid['column']), 0 if side == 'B' else 2)
                rows[side].append(int(grid['row']))
                heading = cell.grid_slaves(row=0)[0]
                self.assertEqual(str(heading.cget('foreground')), '#bd1935' if side == 'B' else '#1558bb')
            for column_rows in rows.values():
                self.assertEqual(column_rows, list(range(1, len(column_rows) + 1)))
        checkbox = next(w for w in cells[0].winfo_children() if isinstance(w,ttk.Checkbutton))
        checkbox.invoke()
        self.assertEqual(calls, [('三珠路',False)])
        amounts['二加一'].set('100')
        self.assertEqual(amounts['二加一'].get(),'100')
        frame.destroy()

    def test_full_popup_saves_then_updates_grey_name_and_amount(self):
        from types import SimpleNamespace
        from six_model_ui_63 import SixModelUI
        tk, ttk = self.app.tk, self.app.ttk
        with tempfile.TemporaryDirectory() as directory:
            app = SimpleNamespace(tk=tk, ttk=ttk, root=self.root,
                                  entry_switch_directory=directory, controller=None,
                                  pattern_entry_ui=SimpleNamespace(values={},directory=directory),
                                  bet=tk.StringVar(self.root), direction=tk.StringVar(self.root))
            core = ttk.Frame(self.root)
            ui = SixModelUI(app, core)
            ui.settings()
            self.root.update()
            expected_keys = {key for _, _, key in catalogue()
                             if buy_side(key) != 'P' or key in ('突破打单跳', 'P:PPBB')}
            from entry_rules_206 import REMOVED
            self.assertEqual(set(ui.entry_amount_vars), expected_keys - REMOVED)
            self.assertFalse(ui.player_enabled)
            self.assertTrue(all(not widget.winfo_ismapped() for widget in ui.player_setting_widgets))
            ui.player_enabled = True
            ui.show_player_settings()
            self.root.update()
            self.assertTrue(all(widget.winfo_ismapped() for widget in ui.player_setting_widgets))
            self.assertIn(SINGLE_PLAYER, ui.entry_amount_vars)
            self.assertEqual({key for key in ui.entry_amount_vars if key.startswith('P:')}, {'P:PPBB'})
            ui.entry_amount_vars['二加一'].set('100')
            save_button = next(w for w in ui.entry_catalogue.winfo_children()
                               if isinstance(w,ttk.Button))
            save_button.invoke()
            self.assertEqual(load(directory)['二加一'],'100')
            state = dict(active=True, models=('二加一',), graph_models=(), stake='40',
                         full_board_pattern='', count=1, stakes=('40','80','160'))
            ui.update(state)
            self.assertEqual(app.bet.get(),'100')
            self.assertIn('二加一',ui.compact_source.get())
            self.assertIn('100',ui.compact_source.get())
            ui.settings_window.destroy()
            core.destroy()
