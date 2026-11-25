import tempfile
import unittest
from boll_entry_161 import BollEntry
from test_entry_source_155 import presenter, state, Var
from entry_switches_134 import defaults

class CaptionTests(unittest.TestCase):
    def test_existing_upper_touch_then_player_direction(self):
        t=BollEntry()
        for s in 'BP'*12+'BBBBBB':
            q=t.consume(s)
        self.assertEqual(q[0],'B')
        q=t.consume('P')
        self.assertEqual(q[0],'P')
        self.assertIn('上轨',q[1])
        self.assertEqual(t.consume('T'),q)

    def test_separate_text_keeps_bank_and_manual_amount(self):
        with tempfile.TemporaryDirectory() as d:
            ui=presenter(d)
            ui.compact_bank_caption=Var()
            ui.compact_player_caption=Var()
            ui.enabled=defaults()
            ui.enabled['布林线买点']=True
            s=state(boll_entry_161=('P',('上轨',)))
            ui.update(s)
            self.assertEqual(ui.app.bet.get(),'60')
            self.assertEqual(ui.app.direction.get(),'庄')
            self.assertIn('买庄 二加一 60',ui.compact_bank_caption.get())  # B173: simultaneous captions
            self.assertNotIn('买闲',ui.compact_bank_caption.get())
            self.assertEqual(ui.compact_player_caption.get(),'布林线 买闲 40')
            ui.app.bet.set('33')
            ui.update(s)
            self.assertEqual(ui.app.bet.get(),'33')
            ui.update(state())
            self.assertEqual(ui.compact_player_caption.get(),'')
