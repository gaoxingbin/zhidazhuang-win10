import tkinter as tk
import unittest
from entry_strip_177 import EntryStrip, single_line


class EntryStripTests(unittest.TestCase):
    def test_single_line(self):
        self.assertEqual(single_line("庄\n闲\t二加一"), "庄 闲 二加一")

    def test_native_fixed_height_scroll_colors_clear(self):
        root = tk.Tk()
        try:
            root.geometry("340x240")
            bank, player = tk.StringVar(root), tk.StringVar(root)
            strip = EntryStrip(root, bank, player)
            strip.frame.pack(fill="x")
            root.update()
            height = strip.frame.winfo_height()
            self.assertEqual(strip.text.get("1.0", "end-1c"), "")
            bank.set("买庄 二加一 100｜" + " / ".join(["打不同"]*25))
            player.set("两庄打闲 买闲 80 / 突破打单跳 买闲 60")
            root.update()
            content = strip.text.get("1.0", "end-1c")
            self.assertIn("二加一", content)
            self.assertIn("突破打单跳", content)
            self.assertNotIn("\n", content)
            self.assertEqual(strip.frame.winfo_height(), height)
            self.assertEqual(strip.text.cget("state"), "disabled")
            self.assertEqual(strip.text.tag_cget("bank","foreground"), "#bd1935")
            self.assertEqual(strip.text.tag_cget("player","foreground"), "#1558bb")
            self.assertEqual(str(strip.right.cget("state")), "normal")
            strip.scroll(1)
            root.update()
            self.assertGreater(strip.text.xview()[0], 0)
            self.assertIsNone(root.grab_current())
            bank.set("")
            player.set("")
            root.update()
            self.assertEqual(strip.text.get("1.0", "end-1c"), "")
            self.assertEqual(strip.frame.winfo_height(), height)
        finally:
            root.destroy()
