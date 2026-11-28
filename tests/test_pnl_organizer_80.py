"""81858-80 regression: original BP rows immutable; only organizer supports erase/drag."""
import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from pnl_organizer import ordered_organizer_entries, moved_organizer_entries


class PnlOrganizerPureTests(unittest.TestCase):
    def setUp(self):
        self.rows = [
            {'id':'1','profit':'-180','bet':'200','funds':'3000'},
            {'id':'2','profit':'300','bet':'300','funds':'3300'},
            {'id':'3','profit':'0','bet':'0','funds':'3300'},
            {'id':'4','profit':'-0.1','bet':'0.1','funds':'3299.9'},
            {'id':'5','profit':'0.1','bet':'0.1','funds':'3300'},
            {'id':'6','profit':'-250','bet':'250','funds':'3050'},
            {'id':'7','profit':'350','bet':'350','funds':'3400'},
        ]

    def test_natural_order_zero_and_tiny_payout_filtered(self):
        old=copy.deepcopy(self.rows)
        entries=ordered_organizer_entries(self.rows)
        self.assertEqual([key for key,_ in entries],['1','2','6','7'])
        self.assertEqual(self.rows,old)

    def test_one_item_drag_manual_order_and_deletion(self):
        before=copy.deepcopy(self.rows)
        entries=ordered_organizer_entries(self.rows)
        moved=moved_organizer_entries(entries,'1','7')
        self.assertEqual([key for key,_ in moved],['2','6','7','1'])
        deleted=ordered_organizer_entries(self.rows,hidden={'6'},manual_order=[key for key,_ in moved])
        self.assertEqual([key for key,_ in deleted],['2','7','1'])
        self.assertEqual(self.rows,before)

    def test_no_literal_cross_edit_of_origins(self):
        from inspect import getsource
        from pnl_organizer import PnlOrganizer
        code=getsource(PnlOrganizer)
        self.assertNotIn('self.app.delete_selected(',code)
        self.assertNotIn('self.app.edit_selected(',code)
        self.assertNotIn('self.app.controller.record(',code)
        self.assertNotIn('self.app.controller.ledger',code)


@unittest.skipUnless(sys.platform=='win32', 'Tk Windows GUI interaction test')
class PnlOrganizerNativeWindowsTests(unittest.TestCase):
    def setUp(self):
        import tkinter as tk
        from tkinter import ttk, messagebox
        from pnl_organizer import PnlOrganizer
        self.tmp = tempfile.TemporaryDirectory()
        self.root=tk.Tk()
        self.root.geometry('900x560+10+10')
        self.tree=ttk.Treeview(self.root,columns=('count','result','bet','profit','organizer','round','end'),show='headings',height=15)
        for col in self.tree['columns']:
            self.tree.heading(col,text=col)
            self.tree.column(col,width=110,stretch=False)
        self.tree.pack(fill='both',expand=True)
        self.app=SimpleNamespace(root=self.root,tree=self.tree,tk=tk,messagebox=messagebox)
        self.organizer=PnlOrganizer(self.app,self.tmp.name)
        self.rows=[{'id':str(i),'profit':str(v),'bet':'90','funds':'1000'} for i,v in enumerate([-180,300,-250,350,0,-.1],1)]
        self.organizer.prepare(self.rows)
        for row in self.rows:
            self.tree.insert('', 'end',iid=row['id'],values=('135'+row['id'],'B','90',row['profit'],
                 self.organizer.formatted_for(row['id']),'1',''))
        self.root.update()
        self.organizer.draw()
        self.root.update()

    def tearDown(self):
        self.root.destroy()
        self.tmp.cleanup()

    def point(self,rid):
        for top,bottom,key in self.organizer.hitboxes:
            if key==rid:
                return SimpleNamespace(x=70,y=int((top+bottom)/2),x_root=450,y_root=150,state=0x0004)
        raise AssertionError('missing clickable organizer value: '+rid)

    def test_column_drag_and_only_organizer_data_changes(self):
        self.assertTrue(self.organizer.canvas.winfo_ismapped())
        self.assertGreater(len(self.organizer.hitboxes),0)
        self.assertTrue(self.organizer.canvas.bind('<Button-3>'))
        original={rid:tuple(self.tree.item(rid,'values')) for rid in self.tree.get_children()}
        # First item drag downward onto last item. Simulate native mouse handlers.
        self.organizer._press(self.point('1'))
        self.organizer._motion(self.point('7') if False else self.point('4'))
        self.organizer._release(self.point('4'))
        self.assertEqual([rid for rid,_ in self.organizer.entries],['2','3','4','1'])
        for rid, old in original.items():
            self.assertEqual(tuple(self.tree.item(rid,'values'))[:4],old[:4])
            self.assertEqual(tuple(self.tree.item(rid,'values'))[5:],old[5:])
        self.assertNotIn('×', ' '.join(str(self.tree.item(rid,'values')) for rid in self.tree.get_children()))

    def test_right_click_menu_deletes_only_visual_number(self):
        original={rid:tuple(self.tree.item(rid,'values')) for rid in self.tree.get_children()}
        calls=[]
        class DummyMenu:
            def __init__(self,*args,**kw):self.action=None
            def add_command(self,**kwargs):calls.append(kwargs);self.action=kwargs['command']
            def tk_popup(self,*args):self.action()
            def grab_release(self):pass
        with patch('tkinter.Menu',DummyMenu):
            self.organizer._right_click(self.point('2'))
        self.assertEqual(len(calls),2)
        self.assertEqual(calls[0]['label'], '修改')
        self.assertIn('仅从盈亏整理删除',calls[1]['label'])
        self.assertNotIn('2',[rid for rid,_ in self.organizer.entries])
        for rid, old in original.items():
            new=tuple(self.tree.item(rid,'values'))
            self.assertEqual(new[:4],old[:4])
            self.assertEqual(new[5:],old[5:])
        self.assertTrue(Path(self.tmp.name,'pnl_organizer_state79.json').is_file())

    def test_right_click_edits_only_clicked_amount_and_keeps_color(self):
        original = {rid: tuple(self.tree.item(rid, 'values'))
                    for rid in self.tree.get_children()}
        original_rows = copy.deepcopy(self.rows)
        for rid, text, expected in [('1','40','-40'), ('2','100','100')]:
            actions = {}
            class DummyMenu:
                def __init__(self,*args,**kw): pass
                def add_command(self,**kw): actions[kw['label']] = kw['command']
                def tk_popup(self,*args): actions['修改']()
                def grab_release(self): pass
            with patch('tkinter.Menu', DummyMenu):
                self.organizer._right_click(self.point(rid))
            editor = self.organizer.editor
            self.assertIsNotNone(editor)
            editor.delete(0,'end')
            editor.insert(0,text)
            self.organizer._commit_inline_editor()
            self.assertIsNone(self.organizer.editor)
            self.assertEqual(str(dict(self.organizer.entries)[rid]), expected)
            self.root.update()
            self.organizer.draw()
            slot = next(slot for slot, pair in self.organizer.cells.items() if pair[0] == rid)
            self.assertEqual(self.organizer.formatted_for(slot), text)
        self.assertEqual(self.rows, original_rows)
        self.assertEqual(str(dict(self.organizer.entries)['3']), '-250')
        self.assertEqual(str(dict(self.organizer.entries)['4']), '350')
        for rid, old in original.items():
            new = tuple(self.tree.item(rid,'values'))
            self.assertEqual(new[:4] + new[5:], old[:4] + old[5:])

    def test_cross_hides_only_the_displayed_number(self):
        original = {rid: tuple(self.tree.item(rid, 'values'))
                    for rid in self.tree.get_children()}
        point = self.point('2')
        point.x = self.organizer.canvas.winfo_width() - 10
        self.organizer._press(point)
        self.organizer._release(point)
        self.assertIn('2', self.organizer.hidden)
        self.assertNotIn('2', dict(self.organizer.display_entries))
        for rid, old in original.items():
            current = tuple(self.tree.item(rid, 'values'))
            self.assertEqual(current[:4] + current[5:], old[:4] + old[5:])

    def test_grey_full_height_panel(self):
        items=self.organizer.canvas.find_all()
        self.assertTrue(items)
        lines=[i for i in items if self.organizer.canvas.type(i)=='line']
        self.assertGreaterEqual(len(lines),2)
        self.assertEqual(self.organizer.canvas.cget('bg'),'#f4f4f4')


if __name__ == '__main__':
    unittest.main()
