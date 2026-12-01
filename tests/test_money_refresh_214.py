"""214: a 0.2 entry keeps every chart and panel still (original design)."""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'core')]

import desktop_app  # noqa: E402
from app_controller import Controller  # noqa: E402


def fake_app():
    app = MagicMock()
    app.suppress_live = False
    app.summary_windows = [(MagicMock(**{'winfo_exists.return_value': True}), MagicMock())]
    app.chart_windows = [(MagicMock(**{'winfo_exists.return_value': True}), MagicMock())]
    app.stock_kline_window.alive.return_value = True
    return app


class MoneyRefresh213Test(unittest.TestCase):
    def test_finance_only_entry_leaves_every_panel_still(self):
        """0.2 is designed to stay still: no K-line, no account panel moves."""
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            controller = Controller(folder)
            try:
                controller.record('B', '40')
                view = controller.record('P', '0.2')
                self.assertTrue(view['finance_only_record'])
                app = fake_app()
                desktop_app.Desktop.render(app, view)
                app.small_round_ui.render.assert_not_called()
                app.daily_capital_curves.refresh_open_windows.assert_not_called()
                app.current_code_hole.render.assert_not_called()
                app.feature_hubs.refresh.assert_not_called()
                scheduled = [call.args[1] for call in app.root.after.call_args_list]
                self.assertNotIn(app.summary_windows[0][1], scheduled)
                self.assertNotIn(app.chart_windows[0][1], scheduled)
                app.six_model_ui.update.assert_not_called()
                app.pattern_entry_ui.update.assert_not_called()
                app.strength_panel.render.assert_not_called()
                self.assertEqual(controller.kline_read()['symbols'], 'B')
            finally:
                controller.close(False)

    def test_funds_chart_ends_at_live_balance_after_every_kind_of_change(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            controller = Controller(folder)
            try:
                steps = [('B', '40'), ('P', '80'), ('B', '0.2'), (None, 500),
                         ('P', '160'), ('P', '0'), (None, -200), ('B', '40')]
                for result, value in steps:
                    if result is None:
                        view = controller.record(None, cash=value)
                    else:
                        view = controller.record(result, value)
                    points = controller.chart('funds')
                    self.assertEqual(float(points[-1][1]), float(view['funds']))
                    history = controller.chart('history_profit')
                    self.assertEqual(float(history[-1][1]), float(view['state']['L']))
                    self.assertEqual(controller.kline_read()['total'], view['state']['S'])
            finally:
                controller.close(False)


if __name__ == '__main__':
    unittest.main()
