import unittest
from entry_details_174 import detail_rows, EntryDetails

class EntryDetailTests(unittest.TestCase):
    def test_unique_rows_and_both_directions(self):
        s={'count':4,'reverse_single_signal':True}
        selected={'name':'庄图形1','direction':'B'}
        self.assertEqual(detail_rows(s,selected,('庄图形1','布林线买点'),
                         (('闲图形1','80'),('闲闲庄闲','60'),('突破打单跳','40'))),
                         (('庄','庄图形1'),('庄','布林线买点'),('闲','闲图形1'),
                          ('闲','闲闲庄闲'),('闲','突破打单跳')))
        self.assertEqual(detail_rows({},selected,('庄图形1',),()),())
    def test_generic_casino_not_duplicate(self):
        self.assertEqual(detail_rows({'count':1},{'name':'赌场图形'},('庄图形1',),()),
                         (('庄','庄图形1'),))

class NativeEntryDetailsTests(unittest.TestCase):
    def test_auto_open_manual_toggle_update_and_clear(self):
        import tkinter as tk
        root=tk.Tk()
        try:
            root.geometry('480x500')
            anchor=tk.Frame(root,height=40)
            anchor.pack(fill='x')
            control=tk.Frame(anchor)
            control.pack()
            popup=EntryDetails(root,control,anchor)
            popup.button.pack()
            root.update()
            rows=(('庄','三珠路'),('闲','闲图形1'),('闲','闲闲庄闲'))
            popup.update(rows,1);root.update()
            self.assertTrue(popup.panel.winfo_ismapped())
            self.assertEqual(popup.listbox.size(),3)
            self.assertIn('3. 买闲',popup.listbox.get(2))
            self.assertIsNone(root.grab_current())
            popup.toggle();root.update()
            self.assertFalse(popup.panel.winfo_ismapped())
            popup.update(rows,1);root.update()
            self.assertFalse(popup.panel.winfo_ismapped())
            popup.update(rows,2);root.update()
            self.assertTrue(popup.panel.winfo_ismapped())
            popup.update(rows[:1],3);root.update()
            self.assertFalse(popup.panel.winfo_ismapped())
            popup.toggle();root.update()
            self.assertTrue(popup.panel.winfo_ismapped())
            popup.update((),4);root.update()
            self.assertFalse(popup.panel.winfo_ismapped())
            self.assertEqual(popup.listbox.size(),0)
        finally:
            root.destroy()
