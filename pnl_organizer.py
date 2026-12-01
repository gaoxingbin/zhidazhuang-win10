"""Display-only 盈亏整理 (104): native column, reliable drag/right-click events.

Only the independent organizer JSON is written. The original B/P ledger,
bets, profits, funds and account engine are never modified by these methods.
"""
import json
import os
from bisect import bisect_left
from decimal import Decimal, InvalidOperation
from pathlib import Path

MIN_IGNORED = Decimal('0.1')
RED_WIN = '#c92336'
BLUE_LOSS = '#1558bb'
FRAME_GREY = '#858585'
PANEL_BG = '#f4f4f4'


def ordered_organizer_entries(rows, hidden=(), manual_order=(), overrides=None):
    """Natural display order. Manual organizer overrides never touch ledger rows."""
    hidden = set(map(str, hidden))
    overrides = overrides or {}
    seen, eligible = set(), []
    for row in rows:
        try:
            rid = str(row['id'])
            amount = Decimal(str(overrides.get(rid, row['profit'])))
        except (ValueError, TypeError, KeyError, InvalidOperation):
            continue
        if not amount.is_finite() or (abs(amount) <= MIN_IGNORED and rid not in overrides) or rid in hidden or rid in seen:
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
    zeros = [item for item in current if item[1] == 0]
    if mode == 'win_top':
        # Top -> middle: small wins to big wins.
        # Middle -> bottom: big losses to small losses.
        return (sorted(wins, key=lambda item: item[1]) +
                sorted(losses, key=lambda item: abs(item[1]), reverse=True) + zeros)
    # Blue on top, red on bottom; their largest values still face.
    return (zeros + sorted(losses, key=lambda item: abs(item[1])) +
            sorted(wins, key=lambda item: item[1], reverse=True))


def sort_selected_organizer_entries(entries, selected_ids, mode='win_top'):
    """Sort only the selected display slots; all unselected slots are unchanged."""
    current = list(entries)
    selected = set(map(str, selected_ids))
    slots = [i for i, (rid, _) in enumerate(current) if str(rid) in selected]
    if len(slots) < 2:
        return current
    picked = sort_organizer_entries([current[i] for i in slots], mode)
    for index, item in zip(slots, picked):
        current[index] = item
    return current


def parse_organizer_amount(raw):
    """Input is a signed finite decimal (not a ledger transaction)."""
    try:
        amount = Decimal(str(raw).strip().replace(',', ''))
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError('请输入有效的数字，例如 +90 或 -50')
    if not amount.is_finite():
        raise ValueError('只能输入有限的数字')
    return amount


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
        self.round_modes = {}
        self.controls = []
        self.hidden, self.order, self.overrides = self._load()
        self.source_rows = []
        self.entries = []
        self.display_entries = []
        self.sort_mode = 'normal'
        self.cells = {}
        self.hitboxes = []
        self.dragged = None
        self.hover = None
        self.selected_ids = []
        self._drag_action = None
        self._right_anchor = None
        self._right_moved = False
        self.editor = None
        self.editor_rid = None
        self.body_top = 25
        self._draw_scheduled = False
        self.canvas = app.tk.Canvas(self.tree, bg=PANEL_BG, highlightthickness=0,
                                    bd=0, relief='flat', cursor='fleur',
                                    takefocus=0)
        self.sort_controls = app.tk.Frame(self.tree, bg=PANEL_BG, bd=0)
        for icon, color, mode in (
                ('↑', RED_WIN, 'win_top'), ('↑', BLUE_LOSS, 'loss_top'),
                ('↕', '#333333', 'normal')):
            app.tk.Button(self.sort_controls, text=icon, fg=color, width=1,
                          padx=0, pady=0, bd=1, font=('Microsoft YaHei', 10, 'bold'),
                          command=lambda chosen=mode: self.set_sort(chosen)).pack(side='left')
        self.canvas.bind('<ButtonPress-1>', self._press)
        self.canvas.bind('<B1-Motion>', self._motion)
        self.canvas.bind('<ButtonRelease-1>', self._release)
        self.canvas.bind('<ButtonPress-3>', self._right_press)
        self.canvas.bind('<B3-Motion>', self._right_motion)
        self.canvas.bind('<ButtonRelease-3>', self._right_click)
        self.canvas.bind('<MouseWheel>', self._wheel)
        self.canvas.bind('<Button-4>', lambda event:self._linux_wheel(-1))
        self.canvas.bind('<Button-5>', lambda event:self._linux_wheel(1))
        self.tree.bind('<Configure>', lambda event:self.schedule_draw(), add='+')

    def _load(self):
        try:
            saved = json.loads(self.path.read_text(encoding='utf-8'))
            if isinstance(saved, dict):
                self.round_modes = {int(key): mode for key, mode in saved.get("round_modes", {}).items()
                                    if mode in (*SORT_MODES, 'original')}
                return set(map(str, saved.get('hidden', []))), list(map(str, saved.get('order', []))), {}
        except (OSError, ValueError, TypeError):
            pass
        try:
            old = json.loads((self.path.parent/'pnl_organizer_hidden.json').read_text(encoding='utf-8'))
            if isinstance(old, list):
                return set(map(str, old)), [], {}
        except (OSError, ValueError, TypeError):
            pass
        return set(), [], {}

    def _save(self, hidden, order, overrides=None):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix('.tmp')
        if overrides is None:
            overrides = getattr(self, 'overrides', {})
        try:
            tmp.write_text(json.dumps({'hidden': sorted(hidden), 'order': list(order),
                                       'overrides': dict(overrides),
                                       'round_modes': getattr(self, 'round_modes', {})},
                                      ensure_ascii=False), encoding='utf-8')
            os.replace(tmp, self.path)
        finally:
            if tmp.exists():
                try: tmp.unlink()
                except OSError: pass

    def prepare(self, rows, history=None):
        self.source_rows = list(rows if history is None else history)
        self._recalculate()
        self.schedule_draw()

    def _recalculate(self):
        natural = getattr(self, 'natural_view', False)
        self.entries = ordered_organizer_entries(self.source_rows, self.hidden,
                                                 () if natural else self.order,
                                                 getattr(self, 'overrides', {}))
        round_modes = getattr(self, 'round_modes', {})
        boundaries = sorted(round_modes)
        groups = {}
        positions = {}
        self.dividers = {}
        self.divider_successors = {}
        prior_count = None
        for row in self.source_rows:
            count = int(row.get('count', 0))
            rid = str(row['id'])
            group = bisect_left(boundaries, count)
            groups.setdefault(group, []).append(rid)
            positions[rid] = group
            if prior_count in round_modes:
                self.divider_successors[prior_count] = rid
            if count in round_modes:
                self.dividers[rid] = (count, False)
            prior_count = count


        entries_by_group = {}
        for entry in self.entries:
            entries_by_group.setdefault(positions[entry[0]], []).append(entry)
        self.cells = {}
        if self.sort_mode != 'normal':
            entries = sort_organizer_entries(self.entries, self.sort_mode)
            ids = [str(row['id']) for row in self.source_rows]
            self.cells.update(zip(ids[len(ids) - len(entries):], entries))
            self.display_entries = list(self.cells.values())
            return

        self.display_entries = []
        for group, rows in groups.items():
            boundary = boundaries[group - 1] if group else None
            mode = self.round_modes[boundary] if group and not natural else 'normal'
            entries = entries_by_group.get(group, ())
            if mode == 'original':
                amounts = dict(entries)
                entries = [(rid, amounts[rid]) for rid in rows if rid in amounts]
            else:
                entries = sort_organizer_entries(entries, mode)
            self.display_entries.extend(entries)
        # Keep every amount, identity and group ordering unchanged. Only the
        # visual row slots are packed against the latest real B/P row.
        # Empty/hidden entries leave space at the top, never at the bottom.
        ids = [str(row['id']) for row in self.source_rows]
        self.cells.update(zip(ids[len(ids) - len(self.display_entries):],
                              self.display_entries))
        # Small numbers are left out and the column is packed to the bottom,
        # so a round's first number can sit lower than its B/P row.  Draw each
        # restart line right above that round's first visible number, so the
        # numbers under the line are exactly the ones its arrows reorder.
        slots = list(self.cells.items())
        for index, boundary in enumerate(boundaries):
            first = next((slot for slot, (rid, _) in slots
                          if positions.get(rid, 0) > index), None)
            if first is None:
                continue
            self.dividers = {row_id: mark for row_id, mark in self.dividers.items()
                             if mark[0] != boundary}
            self.dividers[first] = (boundary, True)

    def set_round_sort(self, count, mode):
        if count not in self.round_modes or mode not in SORT_MODES:
            return
        previous = self.round_modes, self.sort_mode, getattr(self, 'natural_view', False)
        if self.sort_mode == 'normal' and previous[2]:
            self.round_modes = dict.fromkeys(self.round_modes, 'original')
        else:
            self.round_modes = dict(self.round_modes)
        self.round_modes[count] = 'original' if mode == 'normal' else mode
        self.sort_mode = 'normal'
        self.natural_view = False
        if not self._change(self.hidden, self.order):
            self.round_modes, self.sort_mode, self.natural_view = previous

    def mark_round(self, count):
        if count <= 0 or count in self.round_modes:
            return
        previous = self.round_modes
        self.round_modes = dict(previous)
        self.round_modes[count] = 'normal'
        if not self._change(self.hidden, self.order):
            self.round_modes = previous

    def formatted_for(self, row_id):
        pair = self.cells.get(str(row_id))
        if not pair:
            return ''
        from display_rounding import ledger_amount
        amount = pair[1]
        return ledger_amount(abs(amount))

    def repaint_values(self):
        if not self.tree.winfo_exists():
            return
        for iid in self.tree.get_children():
            if self.tree.exists(iid):
                # Only the new visual column. Never change any original 10 columns.
                self.tree.set(iid, 'organizer', self.formatted_for(iid))
        self.schedule_draw()

    def _change(self, hidden, order, overrides=None):
        if overrides is None:
            overrides = getattr(self, 'overrides', {})
        try:
            self._save(hidden, order, overrides)
        except OSError as error:
            self.app.messagebox.showerror('盈亏整理未保存',
                '只整理显示数据的保存失败，B/P 原始记录未修改：' + str(error),
                parent=self.app.root)
            return False
        self.hidden, self.order, self.overrides = set(hidden), list(order), dict(overrides)
        self._recalculate()
        self.repaint_values()
        return True

    def dismiss(self, rid):
        return self._change(set(self.hidden) | {str(rid)}, self.order)

    def edit_amount(self, rid, raw_amount):
        """Only the organizer JSON changes; all source_rows stay byte-for-byte."""
        rid = str(rid)
        if rid not in dict(self.entries):
            return False
        amount = parse_organizer_amount(raw_amount)
        overrides = dict(getattr(self, 'overrides', {}))
        original = next((row['profit'] for row in self.source_rows
                         if str(row['id']) == rid), None)
        if original is not None and amount == Decimal(str(original)):
            overrides.pop(rid, None)
        else:
            overrides[rid] = str(amount)
        return self._change(self.hidden, self.order, overrides)

    def sort_selected(self, selected_ids, mode='win_top'):
        """Persist a local olive-sort as display order; leave every other slot alone."""
        if mode not in ('win_top', 'loss_top'):
            raise ValueError('unknown local sort mode')
        changed = sort_selected_organizer_entries(self.display_entries, selected_ids, mode)
        if changed == self.display_entries:
            return False
        old_mode = self.sort_mode
        self.sort_mode = 'normal'
        self.natural_view = False
        if self._change(self.hidden, [rid for rid, _ in changed]):
            return True
        self.sort_mode = old_mode
        return False

    def set_sort(self, mode):
        if mode not in SORT_MODES:
            raise ValueError('unknown organizer display mode: ' + str(mode))
        self.sort_mode = mode
        self.natural_view = mode == 'normal'
        self._recalculate()
        self.repaint_values()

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
        self.natural_view = False
        if self._change(self.hidden, [rid for rid, amount in ordered]):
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

    def _select_range(self, anchor, target):
        ids = [rid for rid, _ in self.display_entries]
        if anchor not in ids or target not in ids:
            return
        a, b = ids.index(anchor), ids.index(target)
        self.selected_ids = ids[min(a, b):max(a, b) + 1]
        self.schedule_draw()

    def _scroll_drag(self, y):
        height = max(1, self.canvas.winfo_height())
        if y < 15:
            self.tree.yview_scroll(-1, 'units')
            self.draw()
        elif y > height - 15:
            self.tree.yview_scroll(1, 'units')
            self.draw()

    def _press(self, event):
        x = getattr(event, 'x', -1)
        for left, top, right, bottom, action in getattr(self, 'controls', ()):
            if left <= x < right and top <= event.y < bottom:
                action()
                return 'break'
        self.dragged = self._at_y(event.y)
        self.hover = self.dragged
        # Plain drag selects a local range. Ctrl+drag keeps manual reorder.
        self._drag_action = 'move' if getattr(event, 'state', 0) & 0x0004 else 'select'
        if self.dragged is not None:
            self.selected_ids = [self.dragged]
            self.canvas.configure(cursor='hand2')
            self.schedule_draw()
        return 'break'

    def _motion(self, event):
        if self.dragged is None:
            return 'break'
        self._scroll_drag(event.y)
        self.hover = self._at_y(event.y, nearest=True)
        if self._drag_action == 'select' and self.hover is not None:
            self._select_range(self.dragged, self.hover)
        else:
            self.schedule_draw()
        return 'break'

    def _release(self, event):
        dragged = self.dragged
        target = self._at_y(event.y, nearest=True) if dragged is not None else None
        action = self._drag_action
        self.dragged = None
        self.hover = None
        self._drag_action = None
        self.canvas.configure(cursor='fleur')
        if action == 'move' and dragged is not None and target is not None and dragged != target:
            self.move(dragged, target)
        elif action == 'select' and dragged is not None and target is not None:
            self._select_range(dragged, target)
        else:
            self.schedule_draw()
        return 'break'

    def _right_press(self, event):
        rid = self._at_y(event.y)
        self._right_anchor = rid
        self._right_moved = False
        return 'break'

    def _right_motion(self, event):
        if self._right_anchor is None:
            return 'break'
        self._right_moved = True
        self._scroll_drag(event.y)
        rid = self._at_y(event.y, nearest=True)
        if rid is not None:
            self._select_range(self._right_anchor, rid)
        return 'break'

    def _cancel_inline_editor(self, event=None):
        editor = getattr(self, 'editor', None)
        self.editor = None
        self.editor_rid = None
        if editor is not None:
            editor.destroy()
        return 'break'

    def _commit_inline_editor(self, event=None):
        if self.editor is None:
            return 'break'
        try:
            value = parse_organizer_amount(self.editor.get())
        except ValueError as error:
            self.app.messagebox.showerror('盈亏整理金额无效', str(error), parent=self.app.root)
            self.editor.focus_set()
            return 'break'
        rid = self.editor_rid
        current = dict(self.entries).get(rid)
        if current is None:
            return self._cancel_inline_editor()
        # The editor changes magnitude only; keep the existing win/loss sign.
        if current == 0:
            current = next((Decimal(str(row['profit'])) for row in self.source_rows
                            if str(row['id']) == rid), current)
        value = value.copy_abs().copy_sign(current)
        if self.edit_amount(rid, value):
            self._cancel_inline_editor()
        return 'break'

    def _edit_inline(self, rid):
        rid = str(rid)
        amount = dict(self.entries).get(rid)
        if amount is None:
            return
        self._cancel_inline_editor()
        box = next(((t, b) for t, b, key in self.hitboxes if key == rid), None)
        if box is None:
            return
        self.editor_rid = rid
        self.editor = self.app.tk.Entry(self.canvas, justify='right',
                                        font=('Microsoft YaHei', 10, 'bold'))
        self.editor.insert(0, str(amount.copy_abs()))
        self.editor.bind('<Return>', self._commit_inline_editor)
        self.editor.bind('<Escape>', self._cancel_inline_editor)
        self.editor.place(x=5, y=max(0, box[0] + 1),
                          width=max(30, self.canvas.winfo_width()-12),
                          height=max(19, box[1]-box[0]-2))
        self.editor.focus_set()
        self.editor.select_range(0, 'end')

    def _position_editor(self):
        if getattr(self, 'editor', None) is None:
            return
        box = next(((t, b) for t, b, rid in self.hitboxes
                    if rid == self.editor_rid), None)
        if box is None:
            self._cancel_inline_editor()
            return
        self.editor.place_configure(y=max(0, box[0] + 1),
                                    width=max(30, self.canvas.winfo_width()-12),
                                    height=max(19, box[1]-box[0]-2))

    def _right_click(self, event):
        """Context menu is limited to organizer; never affects native BP rows."""
        if getattr(self, '_right_moved', False):
            self._right_moved = False
            self._right_anchor = None
            return 'break'
        rid = self._at_y(event.y)
        self._right_anchor = None
        if rid is None:
            return 'break'
        from tkinter import Menu
        amount = dict(self.entries).get(rid)
        if amount is None:
            return 'break'
        if rid not in getattr(self, 'selected_ids', []):
            self.selected_ids = [rid]
            self.schedule_draw()
        selected = [key for key in self.selected_ids if key in dict(self.entries)]
        from display_rounding import ledger_amount
        menu = Menu(self.canvas, tearoff=0)
        menu.add_command(label='修改', command=lambda key=rid:self._edit_inline(key))
        if len(selected) > 1:
            menu.add_command(label='单独整理（红赢在上）',
                             command=lambda ids=tuple(selected):self.sort_selected(ids,'win_top'))
            menu.add_command(label='单独整理（蓝输在上）',
                             command=lambda ids=tuple(selected):self.sort_selected(ids,'loss_top'))
        else:
            menu.add_command(label='仅从盈亏整理删除：' + ledger_amount(amount),
                             command=lambda key=rid:self.dismiss(key))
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
        self.controls = []
        if not self.tree.winfo_exists():
            return
        tree_w, tree_h = self.tree.winfo_width(), self.tree.winfo_height()
        if tree_w < 5 or tree_h < 30:
            self.canvas.place_forget()
            self.sort_controls.place_forget()
            return
        # Bbox lookup is anchored to the native displaycolumn, even if other
        # columns are resized or horizontal scrolling is active.
        reference = next((self.tree.bbox(iid, 'organizer')
                          for iid in self.tree.get_children()
                          if self.tree.bbox(iid, 'organizer')), None)
        if reference is None:
            self.canvas.place_forget()
            self.sort_controls.place_forget()
            return
        left, _, col_w, _ = reference
        if left >= tree_w or left + col_w <= 0:
            self.canvas.place_forget()
            self.sort_controls.place_forget()
            return
        x = max(0, left)
        width = max(1, min(left + col_w, tree_w) - x)
        self.body_top = self._body_start(min(tree_w - 1, x + max(1, width // 2)))
        if left >= 0 and width >= 105:
            self.sort_controls.place(x=x+2, y=max(0, (self.body_top-23)//2), height=min(23, self.body_top))
        else:
            self.sort_controls.place_forget()
        height = max(1, tree_h - self.body_top)
        self.canvas.place(x=x, y=self.body_top, width=width, height=height)
        self.canvas.delete('all')
        self.canvas.configure(bg=PANEL_BG)
        self.canvas.create_rectangle(0, 0, width-1, height-1,
                                     fill=PANEL_BG, outline=FRAME_GREY, width=2)
        font = ('Microsoft YaHei', 10, 'bold')
        from display_rounding import ledger_amount
        for row_id in self.tree.get_children():
            pair = self.cells.get(row_id)
            if pair is None:
                continue
            rid, amount = pair
            bbox = self.tree.bbox(row_id, 'organizer')
            if not bbox:
                continue
            top = bbox[1] - self.body_top
            bottom = top + bbox[3]
            if bottom <= 0 or top >= height:
                continue
            self.hitboxes.append((max(0, top), min(height, bottom), rid))
            if rid in getattr(self, 'selected_ids', []):
                self.canvas.create_rectangle(2, top+1, width-3, bottom-1,
                                             fill='#dce8fa', outline='')
            elif self.dragged is not None and rid == self.hover:
                self.canvas.create_rectangle(2, top+1, width-3, bottom-1,
                                             fill='#e8eef8', outline='')
            middle = (top + bottom) / 2
            text = ledger_amount(abs(amount))
            self.canvas.create_text(width-24, middle, anchor='e',
                                    text=text, font=font,
                                    fill=RED_WIN if amount > 0 else (BLUE_LOSS if amount < 0 else '#555555'))
            self.canvas.create_text(width-10, middle, text='×', fill='#555555')
            self.controls.append((width-20, top, width-2, bottom,
                                  lambda key=rid: self.dismiss(key)))
        for row_id, (count, above) in getattr(self, 'dividers', {}).items():
            bbox = self.tree.bbox(row_id, 'organizer') if self.tree.exists(row_id) else None
            if not bbox:
                successor = self.divider_successors.get(count)
                bbox = self.tree.bbox(successor, 'organizer') if successor and self.tree.exists(successor) else None
                if not bbox:
                    continue
                above = True
            y = bbox[1] - self.body_top + (0 if above else bbox[3])
            if not 0 <= y <= height:
                continue
            y = min(y, height-1)
            self.canvas.create_line(2, y, width-2, y, fill=FRAME_GREY, dash=(4, 3))
            if width >= 56:
                top = max(0, min(y-8, height-17))
                for x, icon, color, mode in (
                        (11, '↑', RED_WIN, 'win_top'),
                        (28, '↑', BLUE_LOSS, 'loss_top'),
                        (45, '↕', '#333333', 'normal')):
                    self.canvas.create_rectangle(x-8, top, x+8, top+16,
                                                 fill=PANEL_BG, outline=FRAME_GREY)
                    self.canvas.create_text(x, top+8, text=icon, fill=color)
                    self.controls.insert(0, (x-8, top, x+9, top+17,
                                             lambda boundary=count, chosen=mode:
                                             self.set_round_sort(boundary, chosen)))
        # Long grey lines separate ONLY this organizer column from neighbours.
        self.canvas.create_line(1, 0, 1, height, fill=FRAME_GREY, width=2)
        self.canvas.create_line(width-2, 0, width-2, height, fill=FRAME_GREY, width=2)
        self._position_editor()
