from pathlib import Path
import sys, tempfile, unittest, random
sys.path[:0] = [str(Path(__file__).resolve().parents[1]), str(Path(__file__).resolve().parents[1] / 'core')]
from decimal import Decimal as D, ROUND_HALF_UP
from desktop_app import boot
from stake_combo_240 import load, save, values, total, DEFAULT_CHECKS


class StakeCombo240(unittest.TestCase):
    def test_ticked_items_are_added(self):
        current = {'average_exact': '100', 'manual_average': '20', 'auto_average': '5'}
        items = values(current, None, '', '30')
        self.assertEqual(items['code_hole'], None)
        checks = dict(DEFAULT_CHECKS)                      # real, manual, auto, increment
        self.assertEqual(D(total(items, checks)), D(155))
        checks['manual'] = False
        self.assertEqual(D(total(items, checks)), D(135))
        self.assertEqual(total(items, {k: False for k in checks}), '—')

    def test_settings_saved_and_increment_cleared(self):
        with tempfile.TemporaryDirectory() as root:
            self.assertEqual(load(root)['increment'], '')
            save(root, {'checks': dict(DEFAULT_CHECKS, code_hole=True), 'increment': '40'})
            data = load(root)
            self.assertTrue(data['checks']['code_hole'])
            self.assertEqual(data['increment'], '40')
            save(root, {'checks': data['checks'], 'increment': ''})
            self.assertEqual(load(root)['increment'], '')
            with self.assertRaises(ValueError):
                save(root, {'checks': data['checks'], 'increment': '-5'})


class RealAverage240(unittest.TestCase):
    def test_average_is_real_loss_over_downwind_and_virtual_is_separate(self):
        rng = random.Random(240)
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as root:
            c = boot(root)
            for i in range(1, 3001):
                c.record('B' if rng.random() < 0.49 else 'P', rng.choice(['10', '50', '100', '0.1']))
                if i % 500 == 0:
                    c.append_virtual(50)
                if i % 250 == 0:
                    cur = c.snapshot()['modification']['current']
                    dw, real = -int(cur['diff']), -D(cur['real_for_average'])
                    expected = (str(int((real / dw).quantize(D(1), rounding=ROUND_HALF_UP)))
                                if dw > 0 and real > 0 else '—')
                    self.assertEqual(cur['average'], expected)
                    if dw > 0 and D(cur['manual_target']) > 0:
                        self.assertEqual(D(cur['manual_average']), D(cur['manual_target']) / dw)


if __name__ == '__main__':
    unittest.main()


class ComboLinkedIntoStake240(unittest.TestCase):
    def test_formal_buy_point_takes_combo_total_one_to_one(self):
        from types import SimpleNamespace as NS
        from entry_switches_134 import defaults as switches
        from entry_amounts_153 import defaults
        from six_model_ui_63 import SixModelUI

        class Var:
            def __init__(self, value=''): self.value = value
            def get(self): return self.value
            def set(self, value): self.value = str(value)

        with tempfile.TemporaryDirectory() as folder:
            save(folder, {'checks': dict(DEFAULT_CHECKS), 'increment': '12'})
            ui = SixModelUI.__new__(SixModelUI)
            app = NS(bet=Var('40'), direction=Var('庄'), view={})
            ui.app = app; app.six_model_ui = ui
            ui.switch_directory = folder; ui.enabled = switches(); ui.entry_amounts = defaults()
            ui.ratio_percent = 60; ui.ratio_average = '—'; ui.ratio_source = 'amount'
            ui.ratio_sources = {'count': '200', 'amount': '300'}
            ui.ratio_panel = None; ui._ratio_refreshing = False; ui._ratio_inputs = None
            ui._last_signal_signature = None; ui.road = None; ui.signal_label = None
            ui.inline = NS(configure=lambda **kw: None)
            for name in ('pat_count_label', 'text', 'compact_amount', 'compact_source'): setattr(ui, name, Var())
            state = dict(active=True, models=('二加一',), graph_models=(), stake='40',
                         full_board_pattern='', count=1, stakes=('40', '80', '160'))
            current = {'average': '100', 'average_exact': '100', 'manual_average': '20', 'auto_average': None}
            ui.update(state, current)
            # 100 + 20 + 12 = 132 -> linked 1:1, rounded to ten; no 60% and no 资金动态 300
            self.assertEqual(ui.app.bet.get(), '130')
            self.assertEqual(ui.ratio_percent, 100)
            self.assertEqual(ui.ratio_source, 'average')
