"""241：平均负只算赌场真实输赢；下一注▸注码组合（平均负、平均码洞、手动/自动虚拟追加每口、增量资金）。"""
from pathlib import Path
import sys, tempfile, unittest, random
sys.path[:0] = [str(Path(__file__).resolve().parents[1]), str(Path(__file__).resolve().parents[1] / 'core')]
from decimal import Decimal as D, ROUND_HALF_UP
from types import SimpleNamespace as NS
from desktop_app import boot
from stake_combo_241 import load, save, values, total, rounded_ten, DEFAULT_CHECKS


class Var:
    def __init__(self, value=''): self.value = value
    def get(self): return self.value
    def set(self, value): self.value = str(value)


class StakeCombo241(unittest.TestCase):
    def test_defaults_auto_off_others_on(self):
        self.assertEqual(DEFAULT_CHECKS, {'real': True, 'code_hole': True, 'manual': True, 'auto': False, 'increment': True})

    def test_items_added_and_rounded_to_ten(self):
        current = {'average_exact': '100', 'manual_average': '20', 'auto_average': '5'}
        small = {'active': True, 'net': '-500', 'banker': 0, 'player': 10}   # 基础注码100：码洞 = -(1000−500) = -500 → 平均码洞 50
        items = values(current, small, '100', '30')
        self.assertEqual(items['code_hole'], D(50))
        checks = dict(DEFAULT_CHECKS)                       # 100 + 50 + 20 + 30（自动虚拟默认关）
        self.assertEqual(D(total(items, checks)), D(200))
        checks['auto'] = True
        self.assertEqual(D(total(items, checks)), D(205))
        self.assertEqual(rounded_ten(D('137')), D(140))
        self.assertEqual(rounded_ten(D('134.9')), D(130))
        self.assertEqual(total(items, {k: False for k in checks}), '—')

    def test_settings_saved_and_increment_cleared(self):
        with tempfile.TemporaryDirectory() as root:
            self.assertEqual(load(root)['increment'], '')
            save(root, {'checks': dict(DEFAULT_CHECKS, code_hole=False), 'increment': '40'})
            data = load(root)
            self.assertFalse(data['checks']['code_hole'])
            self.assertEqual(data['increment'], '40')
            save(root, {'checks': data['checks'], 'increment': ''})
            self.assertEqual(load(root)['increment'], '')
            with self.assertRaises(ValueError):
                save(root, {'checks': data['checks'], 'increment': '-5'})


class RealAverage241(unittest.TestCase):
    def test_average_is_real_loss_over_downwind(self):
        rng = random.Random(241)
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as root:
            c = boot(root)
            c.set_auto_virtual_enabled(True)                 # 自动追加也打开，确认平均负照样不含
            for i in range(1, 3001):
                c.record('B' if rng.random() < 0.47 else 'P', rng.choice(['10', '50', '100', '0.1']))
                if i % 500 == 0:
                    c.append_virtual(300)
                if i % 250 == 0:
                    cur = c.snapshot()['modification']['current']
                    dw, real = -int(cur['diff']), -D(cur['real_for_average'])
                    expected = (str(int((real / dw).quantize(D(1), rounding=ROUND_HALF_UP))) if dw > 0 and real > 0 else '—')
                    self.assertEqual(cur['average'], expected)
                    if dw > 0 and D(cur['manual_target']) > 0:
                        self.assertEqual(D(cur['manual_average']), D(cur['manual_target']) / dw)

    def test_screen_refresh_does_not_bring_back_virtual(self):
        """240 的毛病：画面刷新时 live() 用“虚拟追加－真实盈亏”覆盖平均负和下注基数。"""
        from modification_ui import ModificationUI
        ui = ModificationUI.__new__(ModificationUI)
        calls = []
        sides = {'current': {'average': Var(), 'interval': Var()}, 'history': {'average': Var(), 'interval': Var()}}
        app = NS(sides=sides, six_model_ui=NS(combo_changed=lambda: calls.append('combo'), set_weighted_average=lambda *a, **k: calls.append(('old', a))),
                 bet=Var('0'), preview_totals={}, preview_averages={}, history_totals={}, history_averages={})
        ui.app = app; ui.goal = Var('1000'); ui.dynamic = Var()
        cur = {'real': '-1000', 'real_for_average': '-1000', 'diff': -10, 'manual_target': '300', 'auto_target': '200', 'reached': [], 'b9': {}}
        ui.data = {'current': cur, 'history': dict(cur), 'settings': {'current.goal': '1000', 'history.goal': '1000'}}
        try:
            ui.live()
        except Exception:
            pass                                             # later preview widgets are not stubbed here
        self.assertEqual(sides['current']['average'].get(), '100')   # 真实输1000 ÷ 下风10口
        self.assertIn('combo', calls)
        self.assertFalse(any(isinstance(c, tuple) for c in calls))


class ComboLinkedIntoStake241(unittest.TestCase):
    def test_formal_buy_point_takes_combo_total(self):
        from entry_switches_134 import defaults as switches
        from entry_amounts_153 import defaults
        from six_model_ui_63 import SixModelUI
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
            state = dict(active=True, models=('二加一',), graph_models=(), stake='40', full_board_pattern='', count=1, stakes=('40', '80', '160'))
            current = {'average': '100', 'average_exact': '100', 'manual_average': '20', 'auto_average': '9'}
            ui.update(state, current)
            # 100 + 20 + 12 = 132（自动虚拟 9 默认关，平均码洞无小回合）→ 四舍五入到整十 130
            self.assertEqual(ui.app.bet.get(), '130')


if __name__ == '__main__':
    unittest.main()
