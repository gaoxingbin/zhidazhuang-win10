"""240: 注码组合 — the stake filled into 注码框 when a formal buy point appears.

Five per-hand items, each with its own tick box (ticked = counted):
  1. 真实平均负        real casino loss ÷ downwind hands          (automatic)
  2. 小回合平均码洞     small-round 码洞 ÷ small-round downwind     (automatic)
  3. 手动虚拟追加      manual virtual additions ÷ downwind hands  (automatic)
  4. 自动虚拟追加      automatic virtual additions ÷ downwind     (automatic; the
                      automatic addition itself stays OFF by default)
  5. 增量资金          any extra per-hand amount typed by hand    (editable, can be cleared)

The ticked items are added together and linked straight into 注码框 (rounded
to the nearest ten like every linked quote); 资金动态 / 注码动态 are no longer
multiplied in. Nothing here writes the ledger or changes a settlement rule.
"""
import json
from decimal import Decimal as D, InvalidOperation
from pathlib import Path

FILE = 'stake_combo_240.json'
ITEMS = (('real', '真实平均负'), ('code_hole', '小回合平均码洞'),
         ('manual', '手动虚拟追加'), ('auto', '自动虚拟追加'), ('increment', '增量资金'))
DEFAULT_CHECKS = {'real': True, 'code_hole': False, 'manual': True, 'auto': True, 'increment': True}


def number(value):
    """A finite positive Decimal, or None for —, blank, zero or negative."""
    try:
        value = D(str(value).strip())
    except (InvalidOperation, ValueError, TypeError, AttributeError):
        return None
    return value if value.is_finite() and value > 0 else None


def load(directory):
    data = {}
    try:
        data = json.loads((Path(directory) / FILE).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        pass
    checks = dict(DEFAULT_CHECKS, **{k: bool(v) for k, v in (data.get('checks') or {}).items() if k in DEFAULT_CHECKS})
    increment = data.get('increment', '')
    return {'checks': checks, 'increment': str(increment) if number(increment) else ''}


def save(directory, settings):
    increment = str(settings.get('increment', '')).strip()
    if increment and number(increment) is None:
        raise ValueError('增量资金请填正数，或留空清零')
    data = {'checks': {k: bool(settings['checks'].get(k)) for k in DEFAULT_CHECKS}, 'increment': increment}
    from upgrade_core import atomic_json
    atomic_json(Path(directory) / FILE, data)
    return data


def values(current, small_round, code_hole_base, increment):
    """Per-hand amount of every item (Decimal or None)."""
    current = current or {}
    code_hole = None
    try:
        from code_hole_169 import average_present
        code_hole = number(average_present(small_round, code_hole_base)[0])
    except Exception:
        code_hole = None
    return {'real': number(current.get('average_exact')), 'code_hole': code_hole,
            'manual': number(current.get('manual_average')), 'auto': number(current.get('auto_average')),
            'increment': number(increment)}


def total(items, checks):
    """Sum of the ticked items as a string, or '—' when nothing applies."""
    parts = [items[k] for k, _ in ITEMS if checks.get(k) and items.get(k) is not None]
    return str(sum(parts, D(0))) if parts else '—'


def show(value, places=2):
    if value is None:
        return '—'
    value = value.quantize(D(1) / (10 ** places))
    text = format(value, 'f').rstrip('0').rstrip('.')
    return text or '0'


class StakeComboWindow:
    """▸ box beside 注码框: tick boxes, amounts and the live total."""

    def __init__(self, app, directory, on_change):
        self.app, self.directory, self.on_change = app, directory, on_change
        self.settings = load(directory)
        self.window = None

    def toggle(self):
        if self.window is not None and self.window.winfo_exists():
            self.window.destroy(); self.window = None; return
        a = self.app; tk, ttk = a.tk, a.ttk
        w = self.window = tk.Toplevel(a.root); w.title('注码组合（勾选的项目相加＝注码框金额）')
        w.transient(a.root)
        body = ttk.Frame(w, padding=10); body.pack(fill='both', expand=True)
        self.check_vars, self.value_vars = {}, {}
        for row, (key, label) in enumerate(ITEMS):
            var = tk.BooleanVar(value=self.settings['checks'].get(key, False))
            self.check_vars[key] = var
            ttk.Checkbutton(body, text=label, variable=var, command=self.changed).grid(row=row, column=0, sticky='w', pady=3)
            if key == 'increment':
                self.increment_var = tk.StringVar(value=self.settings['increment'])
                box = ttk.Frame(body); box.grid(row=row, column=1, sticky='e')
                entry = ttk.Entry(box, textvariable=self.increment_var, width=8, justify='right'); entry.pack(side='left')
                entry.bind('<Return>', lambda *_: self.changed()); entry.bind('<FocusOut>', lambda *_: self.changed())
                ttk.Button(box, text='清零', width=4, command=self.clear_increment).pack(side='left', padx=(4, 0))
            else:
                v = tk.StringVar(value='—'); self.value_vars[key] = v
                ttk.Label(body, textvariable=v, width=10, anchor='e').grid(row=row, column=1, sticky='e')
        ttk.Separator(body).grid(row=len(ITEMS), column=0, columnspan=2, sticky='ew', pady=6)
        ttk.Label(body, text='合计（每口）').grid(row=len(ITEMS) + 1, column=0, sticky='w')
        self.total_var = tk.StringVar(value='—')
        ttk.Label(body, textvariable=self.total_var, foreground='#bd1935', font=('Microsoft YaHei', 12, 'bold')).grid(
            row=len(ITEMS) + 1, column=1, sticky='e')
        ttk.Label(body, text='正式买点出现时，合计四舍五入到整十后自动填进注码框；\n无信号买庄仍用小回合平均输。', foreground='#5d6472').grid(
            row=len(ITEMS) + 2, column=0, columnspan=2, sticky='w', pady=(6, 0))
        self.refresh()

    def clear_increment(self):
        self.increment_var.set(''); self.changed()

    def changed(self):
        settings = {'checks': {k: v.get() for k, v in self.check_vars.items()},
                    'increment': self.increment_var.get().strip()}
        try:
            self.settings = save(self.directory, settings)
        except (OSError, ValueError) as error:
            self.app.messagebox.showerror('注码组合', str(error), parent=self.window)
            self.increment_var.set(self.settings['increment'])
            return
        self.on_change()
        self.refresh()

    def refresh(self, items=None):
        if self.window is None or not self.window.winfo_exists():
            return
        items = items if items is not None else getattr(self, 'last_items', {}) or {}
        for key, var in self.value_vars.items():
            var.set(show(items.get(key)))
        self.total_var.set(show(number(total(items, self.settings['checks']))))
