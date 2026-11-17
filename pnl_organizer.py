"""Display-only 盈亏整理 (80): native column, reliable drag/right-click events.

Only the independent organizer JSON is written. The original B/P ledger,
bets, profits, funds and account engine are never modified by these methods.
"""
import json
import os
from decimal import Decimal, InvalidOperation
from pathlib import Path

MIN_IGNORED = Decimal('0.1')
RED_WIN = '#c92336'
BLUE_LOSS = '#1558bb'
FRAME_GREY = '#858585'
PANEL_BG = '#f4f4f4'


def ordered_organizer_entries(rows, hidden=(), manual_order=()):
    """Default natural hand order; optional user order. Exclude zero and ±0.1."""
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
    kept, used = [], set()
    for raw_id in manual_order:
        rid = str(raw_id)
        if rid in by_id and rid not in used:
            kept.append((rid, by_id[rid]))
            used.add(rid)
    return kept + [(rid, amount) for rid, amount in eligible if rid not in used]


SORT_MODES = ('normal', 'win_top', 'loss_top')


def sort_organizer_entries(entries, mode='normal'):
    """Reorder only the display: the biggest red and blue values meet."""
    current = list(entries)
    if mode not in SORT_MODES:
        raise ValueError('unknown organizer display mode: ' + str(mode))
    if mode == 'normal':
        return current
    wins = [item for item in current if item[1] > 0]
    losses = [item for item in current if item[1] < 0]
    if mode == 'win_top':
        # Top -> middle: small wins to big wins.
        # Middle -> bottom: big losses to small losses.
        return (sorted(wins, key=lambda item: item[1]) +
                sorted(losses, key=lambda item: abs(item[1]), reverse=True))
    # Blue on top, red on bottom; their largest values still face.
    return (sorted(losses, key=lambda item: abs(item[1])) +
            sorted(wins, key=lambda item: item[1], reverse=True))


def moved_organizer_entries(entries, dragged_id, target_id):
    """Move just one organizer item; all other order and ledger rows stay unchanged."""
    entries = list(entries)
    ids = [rid for rid, _ in entries]
    dragged_id, target_id = str(dragged_id), str(target_id)
    if dragged_id not in ids or target_id not in ids or dragged_id == target_id:
        return entries
    start, end = ids.index(dragged_id), ids.index(target_id)
    item = entries.pop(start)
    ids.remove(dragged_id)
    entries.insert(ids.index(target_id) + (1 if start < end else 0), item)
    return entries


class PnlOrganizer:
    """One overlay within the Treeview 'organizer' column; interaction ONLY here."""
    def __init__(self, app, profile):
        self.app = app
        self.tree = app.tree
        # Retain 79 standalone marks/order: upgrading will not silently restore erased items.
        self.path = Path(profile) / 'pnl_organizer_state79.json'
        self.hidden, self.order = self._load()
        self.source_rows = []
        self.entries = []
        self.display_entries = []
        self.sort_mode = 'normal'
        self.cells = {}
        self.hitboxes = []
        self.dragged = None
        self.hover = None
        self.body_top = 25
        self._draw_scheduled = False
        self.canvas = app.tk.Canvas(self.tree, bg=PANEL_BG, highlightthickness=0,
                                    bd=0, relief='flat', cursor='fleur',
                                    takefocus=0)
        self.canvas.bind('<ButtonPress-1>', self._press)
        self.canvas.bind('<B1-Motion>', self._motion)
        self.canvas.bind('<ButtonRelease-1>', self._release)
        self.canvas.bind('<Button-3>', self._right_click)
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
        try:
            old = json.loads((self.path.parent/'pnl_organizer_hidden.json').read_text(encoding='utf-8'))
            if isinstance(old, list):
                return set(map(str, old)), []
        except (OSError, ValueError, TypeError):
            pass
        return set(), []

    def _save(self, hidden, order):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix('.tmp')
        try:
            tmp.write_text(json.dumps({'hidden': sorted(hidden), 'order': list(order)},
                                      ensure_ascii=False), encoding='utf-8')
            os.replace(tmp, self.path)
        finally:
            if tmp.exists():
                try: tmp.unlink()
                except OSError: pass

    def prepare(self, rows):
        self.source_rows = list(rows)
        self._recalculate()
        self.schedule_draw()

    def _recalculate(self):
        self.entries = ordered_organizer_entries(self.source_rows, self.hidden, self.order)
        self.display_entries = sort_organizer_entries(self.entries, self.sort_mode)
        blank = max(0, len(self.source_rows) - len(self.display_entries))
        self.cells = {}
        # The organizer stays bottom-aligned to last real B/P hand, not the
        # synthetic scroll-padding rows. Only visual positions are changed.
        for index, pair in enumerate(self.display_entries):
            if index + blank < len(self.source_rows):
                self.cells[str(self.source_rows[index + blank]['id'])] = pair

    def formatted_for(self, row_id):
        pair = self.cells.get(str(row_id))
        if not pair:
            return ''
        from display_rounding import ledger_amount
        amount = pair[1]
        return ('+' if amount > 0 else '') + ledger_amount(amount)

    def repaint_values(self):
        if not self.tree.winfo_exists():
            return
        for row in self.source_rows:
            iid = str(row['id'])
            if self.tree.exists(iid):
                # Only the new visual column. Never change any original 10 columns.
                self.tree.set(iid, 'organizer', self.formatted_for(iid))
        self.schedule_draw()

    def _change(self, hidden, order):
        try:
            self._save(hidden, order)
        except OSError as error:
            self.app.messagebox.showerror('盈亏整理未保存',
                '只整理显示数据的保存失败，B/P 原始记录未修改：' + str(error),
                parent=self.app.root)
            return False
        self.hidden, self.order = set(hidden), list(order)
        self._recalculate()
        self.repaint_values()
        return True

    def dismiss(self, rid):
        return self._change(set(self.hidden) | {str(rid)}, self.order)

    def cycle_sort(self):
        """Cycle display: original -> red top -> blue top -> original."""
        self.sort_mode = SORT_MODES[(SORT_MODES.index(self.sort_mode) + 1) % len(SORT_MODES)]
        self._recalculate()
        self.repaint_values()
        self._update_sort_heading()

    def _update_sort_heading(self):
        headings = {
            'normal': '盈亏整理 ↕',
            'win_top': '盈亏整理 红↑',
            'loss_top': '盈亏整理 红↓',
        }
        self.tree.heading('organizer', text=headings[self.sort_mode])

    def move(self, dragged, target):
        if str(dragged) == str(target):
            return False
        # Dragging a sorted number remains available; it adopts the visible
        # order as manual order and then returns to the usual manual mode.
        ordered = moved_organizer_entries(self.display_entries, dragged, target)
        if ordered == self.display_entries:
            return False
        previous_mode = self.sort_mode
        self.sort_mode = 'normal'
        if self._change(self.hidden, [rid for rid, amount in ordered]):
            self._update_sort_heading()
            return True
        self.sort_mode = previous_mode
        return False

    def _at_y(self, y, nearest=False):
        """Hit-test actual Canvas-drawn row boxes, NOT assumed Treeview heading pixels."""
        for top, bottom, rid in self.hitboxes:
            if top <= y < bottom:
                return rid
        if nearest and self.hitboxes:
            return min(self.hitboxes, key=lambda b:abs(y-(b[0]+b[1])/2))[2]
        return None

    def _press(self, event):
        self.dragged = self._at_y(event.y)
        self.hover = self.dragged
        if self.dragged is not None:
            self.canvas.configure(cursor='hand2')
        return 'break'

    def _motion(self, event):
        if self.dragged is None:
            return 'break'
        height = max(1, self.canvas.winfo_height())
        # Allow moving an item towards off-screen rows with ordinary mouse drag.
        if event.y < 15:
            self.tree.yview_scroll(-1, 'units')
            self.draw()
        elif event.y > height-15:
            self.tree.yview_scroll(1, 'units')
            self.draw()
        self.hover = self._at_y(event.y, nearest=True)
        self.schedule_draw()
        return 'break'

    def _release(self, event):
        dragged = self.dragged
        target = self._at_y(event.y, nearest=True) if dragged is not None else None
        self.dragged = None
        self.hover = None
        self.canvas.configure(cursor='fleur')
        if dragged is not None and target is not None and dragged != target:
            self.move(dragged, target)
        else:
            self.schedule_draw()
        return 'break'

    def _right_click(self, event):
        """No popup outside a drawn organizer amount; BP's own menu is untouched."""
        rid = self._at_y(event.y)
        if rid is None:
            return 'break'
        from tkinter import Menu
        amount = dict(self.entries).get(rid)
        if amount is None:
            return 'break'
        from display_rounding import ledger_amount
        menu = Menu(self.canvas, tearoff=0)
        menu.add_command(label='仅从盈亏整理删除：' + ledger_amount(amount),
                         command=lambda selected=rid:self.dismiss(selected))
        self.last_context_menu = menu
        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()
        return 'break'

    def _wheel(self, event):
        if event.delta:
            self.tree.yview_scroll(-1 if event.delta > 0 else 1, 'units')
            self.schedule_draw()
        return 'break'

    def _linux_wheel(self, step):
        self.tree.yview_scroll(step, 'units')
        self.schedule_draw()
        return 'break'

    def schedule_draw(self):
        try:
            if self.tree.winfo_exists() and not self._draw_scheduled:
                self._draw_scheduled = True
                self.tree.after_idle(self._scheduled_draw)
        except (RuntimeError, AttributeError):
            pass

    def _scheduled_draw(self):
        self._draw_scheduled = False
        try:
            if self.tree.winfo_exists():
                self.draw()
        except self.app.tk.TclError:
            pass

    def _body_start(self, x):
        """Find theme/DPI-dependent header height from the native Treeview."""
        for y in range(min(85, max(0, self.tree.winfo_height()))):
            if self.tree.identify_region(x, y) in ('cell', 'tree'):
                return y
        return 25

    def draw(self):
        self.hitboxes = []
        if not self.tree.winfo_exists():
            return
        tree_w, tree_h = self.tree.winfo_width(), self.tree.winfo_height()
        if tree_w < 5 or tree_h < 30:
            self.canvas.place_forget()
            return
        # Bbox lookup is anchored to the native displaycolumn, even if other
        # columns are resized or horizontal scrolling is active.
        reference = next((self.tree.bbox(iid, 'organizer')
                          for iid in self.tree.get_children()
                          if self.tree.bbox(iid, 'organizer')), None)
        if reference is None:
            self.canvas.place_forget()
            return
        left, _, col_w, _ = reference
        if left >= tree_w or left + col_w <= 0:
            self.canvas.place_forget()
            return
        x = max(0, left)
        width = max(1, min(left + col_w, tree_w) - x)
        self.body_top = self._body_start(min(tree_w - 1, x + max(1, width // 2)))
        height = max(1, tree_h - self.body_top)
        self.canvas.place(x=x, y=self.body_top, width=width, height=height)
        self.canvas.delete('all')
        self.canvas.configure(bg=PANEL_BG)
        self.canvas.create_rectangle(0, 0, width-1, height-1,
                                     fill=PANEL_BG, outline=FRAME_GREY, width=2)
        font = ('Microsoft YaHei', 10, 'bold')
        from display_rounding import ledger_amount
        for row_id, (rid, amount) in self.cells.items():
            if not self.tree.exists(row_id):
                continue
            bbox = self.tree.bbox(row_id, 'organizer')
            if not bbox:
                continue
            top = bbox[1] - self.body_top
            bottom = top + bbox[3]
            if bottom <= 0 or top >= height:
                continue
            self.hitboxes.append((max(0, top), min(height, bottom), rid))
            if self.dragged is not None and rid == self.hover:
                self.canvas.create_rectangle(2, top+1, width-3, bottom-1,
                                             fill='#dce8fa', outline='')
            text = ('+' if amount > 0 else '') + ledger_amount(amount)
            self.canvas.create_text(width-8, (top + bottom)/2, anchor='e',
                                    text=text, font=font,
                                    fill=RED_WIN if amount > 0 else BLUE_LOSS)
        # Long grey lines separate ONLY this organizer column from neighbours.
        self.canvas.create_line(1, 0, 1, height, fill=FRAME_GREY, width=2)
        self.canvas.create_line(width-2, 0, width-2, height, fill=FRAME_GREY, width=2)
