"""B99: past-only bidirectional wave explanations and user toggles."""
import sys
import tempfile
import tkinter as tk
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))

from stock_kline_engine import StockKLine
from stock_kline_ui import StockKLineWindow
from wave_explanations_99 import wave_detail, level_side


class WaveDescription99(unittest.TestCase):
    def test_rise_then_fall_has_support_below(self):
        model = StockKLine()
        model.extend("B"*10 + "P"*6)
        data3 = wave_detail(model, 3, 15)
        data5 = wave_detail(model, 5, 15)
        for info in (data3, data5):
            self.assertIn("上涨10格", info)
            self.assertIn("上升后的下调", info)
            self.assertIn("下方支撑参考", info)
            self.assertIn("高点 +10格", info)
            self.assertIn("低点 +0格", info)
            self.assertIn("第10口", info)
            self.assertIn("经历10口", info)
        self.assertIn("第13口才确认", data3)
        self.assertIn("第15口才确认", data5)
        self.assertEqual(level_side(4,3.82), "支撑参考")
        self.assertEqual(level_side(4,5), "阻力参考")

    def test_fall_then_rise_has_resistance_above(self):
        model = StockKLine()
        model.extend("P"*10 + "B"*6)
        for threshold in (3,5):
            info = wave_detail(model, threshold, 15)
            self.assertIn("下跌10格", info)
            self.assertIn("下降后的反弹", info)
            self.assertIn("上方阻力参考", info)
            self.assertIn("低点 -10格", info)

    def test_small_wave_can_confirm_before_big(self):
        model = StockKLine()
        model.extend("B"*10 + "P"*3)
        self.assertIn("上升后的下调", wave_detail(model,3,12))
        self.assertIn("还没有两处已确认",wave_detail(model,5,12))

    def test_confirmed_only_at_actual_confirmation_hand(self):
        model = StockKLine()
        model.extend("B"*10+"P"*5)
        self.assertIn("还没有两处已确认",wave_detail(model,5,13))
        self.assertIn("第15口才确认",wave_detail(model,5,14))

    def test_past_history_is_not_rewritten_by_later_pivots(self):
        model = StockKLine()
        model.extend("B"*10+"P"*6)
        original = wave_detail(model,5,15)
        model.extend("B"*15+"P"*8)
        self.assertEqual(wave_detail(model,5,15),original)


class WaveToggles99(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="wave99-")
        self.root=tk.Tk()
        self.root.geometry("1200x750")
        app=SimpleNamespace(root=self.root,busy=False,
            controller=SimpleNamespace(workspace=SimpleNamespace(root=self.tmp.name)),
            submit=lambda *a,**k:False)
        self.chart=StockKLineWindow(app)
        self.chart.show_auto_wave.set(True)  # Test optional major wave explicitly.
        self.chart.canvas.configure(width=950,height=620)
        self.chart.model.extend("B"*10+"P"*6)
        self.root.update()
        self.chart.window.update()
        self.chart.bars=100
        self.chart.start=0
        self.chart.draw()

    def tearDown(self):
        try:
            self.chart._stop_edge_timer()
            self.chart.window.destroy()
            self.root.destroy()
        finally:
            self.tmp.cleanup()

    def test_wave_toggles_visible_in_expanded_tools_with_indicator_menu_collapsed(self):
        self.assertFalse(self.chart.tools_panel.winfo_ismapped())
        self.assertFalse(self.chart.minor_wave_button.winfo_ismapped())
        self.chart.tools_toggle.invoke()
        self.root.update_idletasks()
        self.assertFalse(self.chart.indicator_controls.winfo_manager())
        self.assertTrue(self.chart.minor_wave_button.winfo_ismapped())
        self.assertTrue(self.chart.major_wave_button.winfo_ismapped())
        self.assertTrue(self.chart.canvas.find_withtag("minor_wave_97"))
        self.assertTrue(self.chart.canvas.find_withtag("auto_wave_96"))
        self.chart.toggle_wave_line("minor")
        self.assertFalse(self.chart.canvas.find_withtag("minor_wave_97"))
        self.assertFalse(self.chart.canvas.find_withtag("minor_fib_label_97"))
        self.assertTrue(self.chart.canvas.find_withtag("auto_wave_96"))
        self.assertIn("显示",self.chart.minor_wave_button.cget("text"))
        self.chart.toggle_wave_line("minor")
        self.assertTrue(self.chart.canvas.find_withtag("minor_wave_97"))

    def test_yellow_line_only_hides_yellow(self):
        self.chart.toggle_wave_line("major")
        self.assertFalse(self.chart.canvas.find_withtag("auto_wave_96"))
        self.assertFalse(self.chart.canvas.find_withtag("auto_fib_label_96"))
        self.assertTrue(self.chart.canvas.find_withtag("minor_wave_97"))

    def test_explanation_defaults_hidden_and_toggles(self):
        self.assertFalse(self.chart.wave_explanation_frame.winfo_manager())
        self.chart.toggle_wave_explanation()
        self.assertTrue(self.chart.wave_explanation_frame.winfo_manager())
        self.assertIn("起点",self.chart.wave_explanation_text.get())
        self.assertIn("终点",self.chart.wave_explanation_text.get())
        self.assertIn("下方支撑",self.chart.wave_explanation_text.get())
        self.chart.toggle_wave_explanation()
        self.assertFalse(self.chart.wave_explanation_frame.winfo_manager())

    def test_reversed_direction_shows_support_and_resistance_in_labels(self):
        label_items = self.chart.canvas.find_withtag("auto_fib_label_96")
        strings = [self.chart.canvas.itemcget(item,"text") for item in label_items]
        self.assertTrue(any("支撑参考" in s for s in strings),strings)
        self.assertTrue(any("阻力参考" in s for s in strings),strings)

    def test_hide_all_keeps_control_captions_consistent(self):
        self.chart.hide_indicators()
        self.assertIn("显示",self.chart.minor_wave_button.cget("text"))
        self.assertIn("显示",self.chart.major_wave_button.cget("text"))
        self.chart.toggle_wave_line("major")
        self.assertTrue(self.chart.canvas.find_withtag("auto_wave_96"))


if __name__=="__main__":
    unittest.main()
