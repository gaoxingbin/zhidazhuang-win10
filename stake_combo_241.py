"""241: 注码组合（下一注 ▸）— the stake filled into 下一注 when a formal buy point appears.

Five per-hand items, each with its own tick box (ticked = counted):
  1. 平均负            real casino loss ÷ downwind hands          (automatic)
  2. 平均码洞          small-round 码洞 ÷ small-round downwind     (automatic)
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

FILE = 'stake_combo_241.json'
ITEMS = (('real', '平均负'), ('code_hole', '平均码洞'),
         ('manual', '手动虚拟追加'), ('auto', '自动虚拟追加'), ('increment', '增量资金'))
# 241: 自动虚拟追加默认关，其余四项默认开
DEFAULT_CHECKS = {'real': True, 'code_hole': True, 'manual': True, 'auto': False, 'increment': True}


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
        # 241: 小回合平均码洞＝码洞÷下风口数。下风时码洞显示为负数（蓝色），按金额大小计入：
        # 码洞 -500、下风10口 → 平均码洞 50。负溢出或没有下风（显示 —）时不计入。
        from code_hole_169 import average_present
        raw = average_present(small_round, code_hole_base)[0]
        code_hole = number(str(abs(D(raw)))) if raw not in ('—', '') else None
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
    """下一注 ▸ 注码组合：每行左边数值框、右边开关；开着的项目相加＝合计（四舍五入到整十填进下一注）。"""

    def __init__(self, app, directory, on_change):
        self.app, self.directory, self.on_change = app, directory, on_change
        self.settings = load(directory)
        self.window = None
        self.anchor = None

    def toggle(self, anchor=None):
        if self.window is not None and self.window.winfo_exists():
            self.window.destroy(); self.window = None; return
        a = self.app; tk, ttk = a.tk, a.ttk
        w = self.window = tk.Toplevel(a.root); w.title('注码组合｜开着的项目相加＝下一注金额')
        w.transient(a.root); w.resizable(False, False)
        anchor = anchor or self.anchor
        if anchor is not None:
            try:
                anchor.update_idletasks()
                w.geometry('+%d+%d' % (anchor.winfo_rootx(), max(0, anchor.winfo_rooty() - 250)))
            except Exception:
                pass
        body = ttk.Frame(w, padding=10); body.pack(fill='both', expand=True)
        ttk.Label(body, text='项目', foreground='#5d6472').grid(row=0, column=0, sticky='w')
        ttk.Label(body, text='每口金额', foreground='#5d6472').grid(row=0, column=1, sticky='e', padx=(10, 6))
        ttk.Label(body, text='开关', foreground='#5d6472').grid(row=0, column=2, sticky='w')
        self.check_vars, self.value_vars = {}, {}
        for row, (key, label) in enumerate(ITEMS, 1):
            ttk.Label(body, text=label, font=('Microsoft YaHei', 10, 'bold')).grid(row=row, column=0, sticky='w', pady=3)
            if key == 'increment':
                self.increment_var = tk.StringVar(value=self.settings['increment'])
                box = ttk.Frame(body); box.grid(row=row, column=1, sticky='e', padx=(10, 6))
                entry = ttk.Entry(box, textvariable=self.increment_var, width=9, justify='right'); entry.pack(side='left')
                entry.bind('<Return>', lambda *_: self.changed()); entry.bind('<FocusOut>', lambda *_: self.changed())
                ttk.Button(box, text='清零', width=4, command=self.clear_increment).pack(side='left', padx=(4, 0))
            else:
                v = tk.StringVar(value='—'); self.value_vars[key] = v
                tk.Label(body, textvariable=v, width=10, anchor='e', relief='solid', bd=1, bg='#ffffff',
                         font=('Microsoft YaHei', 10, 'bold')).grid(row=row, column=1, sticky='e', padx=(10, 6))
            var = tk.BooleanVar(value=self.settings['checks'].get(key, False))
            self.check_vars[key] = var
            ttk.Checkbutton(body, text='开', variable=var, command=self.changed).grid(row=row, column=2, sticky='w')
        ttk.Separator(body).grid(row=len(ITEMS) + 1, column=0, columnspan=3, sticky='ew', pady=6)
        ttk.Label(body, text='合计（每口，四舍五入到整十）').grid(row=len(ITEMS) + 2, column=0, sticky='w')
        self.total_var = tk.StringVar(value='—')
        ttk.Label(body, textvariable=self.total_var, foreground='#bd1935', font=('Microsoft YaHei', 12, 'bold')).grid(
            row=len(ITEMS) + 2, column=1, sticky='e', padx=(10, 6))
        ttk.Label(body, text='平均负、平均码洞、手动/自动虚拟追加自动填（虚拟追加按下风口数分摊成每口）；\n增量资金手动填。正式买点出现时，合计自动填进下一注；无信号买庄用小回合平均数。',
                  foreground='#5d6472').grid(row=len(ITEMS) + 3, column=0, columnspan=3, sticky='w', pady=(6, 0))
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
        t = number(total(items, self.settings['checks']))
        self.total_var.set(show(rounded_ten(t)) if t is not None else '—')


def rounded_ten(value):
    """241: 合计四舍五入到整十（与联动金额相同）。"""
    from decimal import ROUND_HALF_UP
    return (value / 10).quantize(D(1), rounding=ROUND_HALF_UP) * 10
