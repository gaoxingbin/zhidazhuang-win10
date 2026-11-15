"""81858-79 visual-only manual organizer; never mutates actual BP/accounting records."""
import json
import os
from decimal import Decimal, InvalidOperation
from pathlib import Path

MIN_IGNORED = Decimal('0.1')
RED_WIN = '#c92336'
BLUE_LOSS = '#1558bb'

def ordered_organizer_entries(rows, hidden=(), manual_order=()):
    """Chronological source order by default; optional independent hand-picked order.

    Returns (row-id, signed profit Decimal) tuples. Ignore 0 and all ±0.1
    amounts without changing the source records or any account engine.
    """
    hidden = set(map(str, hidden))
    seen, eligible = set(), []
    for row in rows:
        try:
            amount = Decimal(str(row['profit']))
            rid = str(row['id'])
        except (ValueError, TypeError, KeyError, InvalidOperation):
            continue
        if not amount.is_finite() or abs(amount) <= MIN_IGNORED or rid in hidden or rid in seen:
            continue
        seen.add(rid)
        eligible.append((rid, amount))
    by_id = dict(eligible)
    saved = [str(rid) for rid in manual_order]
    kept, used = [], set()
    for rid in saved:
        if rid in by_id and rid not in used:
            kept.append((rid, by_id[rid]))
            used.add(rid)
    return kept + [(rid, amount) for rid, amount in eligible if rid not in used]


def moved_organizer_entries(entries, dragged_id, target_id):
    """Drag one entry independently; never group by gain/loss or mutate inputs."""
    entries = list(entries)
    ids = [row_id for row_id, _ in entries]
    if dragged_id not in ids or target_id not in ids or dragged_id == target_id:
        return entries
    original_from = ids.index(dragged_id)
    original_target = ids.index(target_id)
    item = entries.pop(original_from)
    ids.remove(dragged_id)
    destination = ids.index(target_id) + (1 if original_from < original_target else 0)
    entries.insert(destination, item)
    return entries


class PnlOrganizer:
    """Overlay colored text INSIDE the native Treeview organizer column."""
    def __init__(self, app, profile):
        self.app = app
        self.tree = app.tree
        self.path = Path(profile) / 'pnl_organizer_state79.json'
        self.hidden, self.order = self._load()
        self.source_rows = []
        self.entries = []
        self.cells = {}
        self.dragged = None
        self.hover = None
        self.heading_height = 25
        self.canvas = app.tk.Canvas(self.tree, bg='#ffffff', highlightthickness=0, bd=0)
        self.canvas.bind('<ButtonPress-1>', self._press)
        self.canvas.bind('<B1-Motion>', self._motion)
        self.canvas.bind('<ButtonRelease-1>', self._release)
        self.canvas.bind('<MouseWheel>', self._wheel)
        self.canvas.bind('<Button-4>', lambda event:self._linux_wheel(-1))
        self.canvas.bind('<Button-5>', lambda event:self._linux_wheel(1))
        self.tree.bind('<Configure>', lambda event:self.schedule_draw(), add='+')

    def _load(self):
        try:
            saved = json.loads(self.path.read_text(encoding='utf-8'))
            if isinstance(saved, dict):
                return set(map(str, saved.get('hidden', []))), list(map(str, saved.get('order', [])))
        except (OSError, ValueError, TypeError):
            pass
        # Read 78's erased marks without changing that older release's file.
        try:
            old = json.loads((self.path.parent/'pnl_organizer_hidden.json').read_text(encoding='utf-8'))
            if isinstance(old, list):
                return set(map(str, old)), []
        except (OSError, ValueError, TypeError):
            pass
        return set(), []

    def _save(self, hidden, order):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temp = self.path.with_suffix('.tmp')
        try:
            temp.write_text(json.dumps({'hidden':sorted(hidden), 'order':list(order)},
                                        ensure_ascii=False), encoding='utf-8')
            os.replace(temp, self.path)
        finally:
            if temp.exists():
                try:temp.unlink()
                except OSError:pass

    def prepare(self, rows):
        self.source_rows = list(rows)
        self._recalculate()

    def _recalculate(self):
        self.entries = ordered_organizer_entries(self.source_rows, self.hidden, self.order)
        blank = max(0, len(self.source_rows)-len(self.entries))
        self.cells = {}
        for index, (rid, amount) in enumerate(self.entries):
            if index + blank < len(self.source_rows):
                self.cells[str(self.source_rows[index+blank]['id'])] = (rid, amount)

    def formatted_for(self, row_id):
        entry = self.cells.get(str(row_id))
        if not entry:
            return ''
        _rid, value = entry
        from display_rounding import ledger_amount
        return '×  ' + ('+' if value > 0 else '') + ledger_amount(value)

    def repaint_values(self):
        # ONLY modify the non-accounting UI column. B/P original values unchanged.
        if not self.tree.winfo_exists(): return
        for row in self.source_rows:
            iid = str(row['id'])
            if self.tree.exists(iid):
                self.tree.set(iid, 'organizer', self.formatted_for(iid))
        self.schedule_draw()

    def _change(self, hidden, order):
        try:
            self._save(hidden, order)
        except OSError as error:
            self.app.messagebox.showerror('盈亏整理未保存',
                '独立整理数据写入失败，原始B/P账本未修改：' + str(error), parent=self.app.root)
            return
        self.hidden, self.order = set(hidden), list(order)
        self._recalculate()
        self.repaint_values()

    def dismiss(self, rid):
        self._change(set(self.hidden)|{str(rid)}, self.order)

    def move(self, dragged, target):
        entries = moved_organizer_entries(self.entries, str(dragged), str(target))
        self._change(self.hidden, [rid for rid, amount in entries])

    def _entry_at(self, event):
        row = self.tree.identify_row(int(event.y)+self.heading_height)
        return self.cells.get(str(row))

    def _press(self, event):
        pair = self._entry_at(event)
        if not pair: return 'break'
        rid, _amount = pair
        # The tiny × area erases this visual marker only.
        if event.x <= 24:
            self.dismiss(rid)
        else:
            self.dragged = rid
            self.hover = rid
        return 'break'

    def _motion(self, event):
        if self.dragged is not None:
            item = self._entry_at(event)
            self.hover = item[0] if item else None
            self.schedule_draw()
        return 'break'

    def _release(self, event):
        item = self._entry_at(event)
        target = item[0] if item else None
        dragged = self.dragged
        self.dragged = None
        self.hover = None
        if dragged and target and dragged != target:
            self.move(dragged, target)
        else:
            self.schedule_draw()
        return 'break'

    def _wheel(self, event):
        self.tree.yview_scroll(-1 if event.delta>0 else 1, 'units')
        self.schedule_draw()
        return 'break'

    def _linux_wheel(self, step):
        self.tree.yview_scroll(step, 'units')
        self.schedule_draw()
        return 'break'

    def schedule_draw(self):
        try:
            if self.tree.winfo_exists():
                self.tree.after_idle(self.draw)
        except (RuntimeError, AttributeError):
            pass

    def draw(self):
        if not self.tree.winfo_exists() or not self.source_rows:
            self.canvas.place_forget()
            return
        visible = self.tree.identify_row(self.heading_height+4)
        if not visible:
            self.canvas.place_forget()
            return
        bbox = self.tree.bbox(visible, 'organizer')
        if not bbox:
            self.canvas.place_forget()
            return
        left, _y, width, _height = bbox
        available = self.tree.winfo_width()
        if left >= available or left+width <= 0:
            self.canvas.place_forget()
            return
        x = max(0, left)
        drawn_width = max(1, min(left+width, available)-x)
        h = max(1, self.tree.winfo_height()-self.heading_height)
        self.canvas.place(x=x,y=self.heading_height,width=drawn_width,height=h)
        self.canvas.delete('all')
        self.canvas.configure(bg='#ffffff')
        font = ('Microsoft YaHei', 10, 'bold')
        for row_id, (rid, amount) in self.cells.items():
            if not self.tree.exists(row_id):continue
            b = self.tree.bbox(row_id, 'organizer')
            if not b:continue
            y = b[1]-self.heading_height+b[3]/2
            if y < -15 or y > h+15:continue
            if rid == self.hover and self.dragged:
                self.canvas.create_rectangle(0,y-b[3]/2,drawn_width,y+b[3]/2,
                                              fill='#e6efff',outline='')
            from display_rounding import ledger_amount
            txt = ('+' if amount > 0 else '') + ledger_amount(amount)
            self.canvas.create_text(7,y,anchor='w',text='×',fill=RED_WIN if amount>0 else BLUE_LOSS,font=font)
            self.canvas.create_text(drawn_width-5,y,anchor='e',text=txt,
                                    fill=RED_WIN if amount>0 else BLUE_LOSS,font=font)
