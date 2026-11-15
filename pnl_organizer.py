"""Display-only profit/loss organizer. Never imports or modifies account engines."""
import json
import os
from decimal import Decimal
from pathlib import Path
from tkinter import ttk
from display_rounding import ledger_amount

def ordered_organizer_entries(rows, hidden):
    """Return wins followed by losses without mutating original ledger rows."""
    wins, losses = [], []
    for row in rows:
        try: amount = Decimal(str(row['profit']))
        except (ValueError, TypeError, KeyError): continue
        rid = str(row['id'])
        if not amount.is_finite() or amount == 0 or rid in hidden: continue
        (wins if amount > 0 else losses).append((rid, amount))
    return wins + losses

class PnlOrganizer:
    """Independent view: winning records above losing records, bottom-aligned."""
    def __init__(self, app, parent, profile, style):
        self.app = app
        self.path = Path(profile) / 'pnl_organizer_hidden.json'
        self.hidden = self._load_hidden()
        self.source_rows = []
        self.padding = 0
        self.ids = {}
        style.configure('Organizer.Treeview', font=app.ui_fonts['rows'], rowheight=23)
        self.tree = ttk.Treeview(parent, columns=('organizer',), show='headings',
                                 height=26, style='Organizer.Treeview', selectmode='none')
        self.tree.heading('organizer', text='盈亏整理')
        self.tree.column('organizer', width=99, minwidth=88, stretch=False, anchor='e')
        self.tree.tag_configure('win', foreground='#c92336')
        self.tree.tag_configure('loss', foreground='#1558bb')
        self.tree.grid(row=0, column=2, sticky='ns')
        self.tree.bind('<ButtonRelease-1>', self._erase)
        self.tree.bind('<MouseWheel>', self._wheel)
        self.tree.bind('<Button-4>', lambda event:self._linux_wheel(-1))
        self.tree.bind('<Button-5>', lambda event:self._linux_wheel(1))

    def _load_hidden(self):
        try:
            data = json.loads(self.path.read_text(encoding='utf-8'))
            if isinstance(data, list):
                return set(str(item) for item in data)
        except (OSError, ValueError, TypeError):
            pass
        return set()

    def _save_hidden(self, ids):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix('.tmp')
        try:
            tmp.write_text(json.dumps(sorted(ids), ensure_ascii=False), encoding='utf-8')
            os.replace(tmp, self.path)
        finally:
            try:
                if tmp.exists(): tmp.unlink()
            except OSError:
                pass

    def _erase(self, event):
        if self.tree.identify_region(event.x, event.y) != 'cell':
            return 'break'
        key = self.tree.identify_row(event.y)
        original = self.ids.get(str(key))
        if original is None:
            return 'break'
        proposed = set(self.hidden)
        proposed.add(original)
        try:
            self._save_hidden(proposed)
        except OSError as error:
            self.app.messagebox.showerror('盈亏整理未删除',
                '独立显示记录保存失败，原账本不受影响：' + str(error), parent=self.app.root)
            return 'break'
        self.hidden = proposed
        previous = self.app.tree.yview()[0]
        self.render(self.source_rows, self.padding)
        self.tree.yview_moveto(previous)
        return 'break'

    def _wheel(self, event):
        self.app.tree.yview_scroll(-1 if event.delta>0 else 1, 'units')
        return 'break'

    def _linux_wheel(self, step):
        self.app.tree.yview_scroll(step, 'units')
        return 'break'

    def sync_scroll(self, fraction):
        try: self.tree.yview_moveto(float(fraction))
        except Exception: pass

    def sync_padding(self, number):
        number = max(0, int(number))
        if number != self.padding:
            self.render(self.source_rows, number)
            self.sync_scroll(self.app.tree.yview()[0])

    def render(self, rows, padding=0):
        self.source_rows = list(rows)
        self.padding = max(0, int(padding))
        self.ids.clear()
        old = self.tree.get_children()
        if old: self.tree.delete(*old)
        entries = ordered_organizer_entries(self.source_rows, self.hidden)
        # Blank rows ABOVE keep the last retained item level with the
        # bottommost genuine B/P hand; blank rows AFTER mirror scroll padding.
        for index in range(max(0, len(self.source_rows)-len(entries))):
            self.tree.insert('', 'end', iid='organizer_before_'+str(index), values=('',))
        for index, (rid, value) in enumerate(entries):
            key = 'organizer_entry_'+str(index)
            self.ids[key] = rid
            prefix = '+' if value > 0 else ''
            label = '×  ' + prefix + ledger_amount(value)
            self.tree.insert('', 'end', iid=key, values=(label,),
                             tags=('win' if value>0 else 'loss',))
        for index in range(self.padding):
            self.tree.insert('', 'end', iid='organizer_after_'+str(index), values=('',))
