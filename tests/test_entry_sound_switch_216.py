"""216: 买点提示音 switch — default off, remembered, buy-point chime only."""
import os, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))

try:
    import tkinter as tk
    _root = tk.Tk(); _root.withdraw()
except Exception:  # no display
    _root = None


@unittest.skipIf(_root is None, 'no display')
class EntrySoundSwitchTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()

    def make(self):
        from upgrade_ui_181 import Preferences
        from entry_sound_210 import attach_switch
        var = tk.BooleanVar(_root, value=True)   # strength-panel default
        frame = tk.Frame(_root)
        button = attach_switch(frame, var, Preferences(self.dir))
        return var, button

    def test_default_off_and_remembered(self):
        var, button = self.make()
        self.assertFalse(var.get())                # first start: silent
        self.assertEqual(button.cget('text'), '买点提示音')
        var.set(True)
        var2, _ = self.make()                      # restart
        self.assertTrue(var2.get())
        var2.set(False)
        var3, _ = self.make()
        self.assertFalse(var3.get())

    def test_indicator_alert_switches_untouched(self):
        import strength_panel
        src = Path(strength_panel.__file__).read_text(encoding='utf-8')
        self.assertIn('self.indicator_alerts_enabled = BooleanVar(self, value=True)', src)
        import entry_sound_210
        self.assertNotIn('indicator', Path(entry_sound_210.__file__).read_text(encoding='utf-8'))


if __name__ == '__main__':
    unittest.main()
