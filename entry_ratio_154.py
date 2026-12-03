"""Six optional live ratios of the existing current-round weighted average."""
import json
import os
from pathlib import Path
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from entry_amounts_153 import KEYS, configured_proposal, pat_priority

RATIOS = (50, 60, 70, 80, 90, 100)
FILE = 'entry_ratio_154.json'


def selection(value):
    if value in (None, '', 'manual'):
        return None
    if str(value) not in tuple(map(str, RATIOS)):
        raise ValueError('请选择50%、60%、70%、80%、90%或100%')
    return int(value)


def load(directory):
    try:
        raw = json.loads((Path(directory)/FILE).read_text(encoding='utf-8'))
        return selection(raw.get('percent'))
    except (OSError, ValueError, TypeError, AttributeError):
        return None


def save(directory, value):
    percent = selection(value)
    path = Path(directory)/FILE
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix('.tmp')
    with tmp.open('w', encoding='utf-8') as f:
        json.dump({'percent': percent}, f)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)
    return percent


def round_linked(value):
    """Only linked quotes: round to nearest ten, half up; leave missing values blank."""
    try:
        value = Decimal(str(value))
        if not value.is_finite() or value < 0:
            return None
        return format(value.quantize(Decimal('1E1'), rounding=ROUND_HALF_UP), '.0f')
    except (InvalidOperation, ValueError, TypeError):
        return None


def amount(average, percent):
    percent = selection(percent)
    if percent is None:
        return None
    try:
        value = Decimal(str(average))
        if not value.is_finite() or value < 0:
            return None
        return round_linked(value * Decimal(percent) / 100)
    except (InvalidOperation, ValueError, TypeError):
        return None


def proposal(state, graph_amounts, full_amount, enabled, road,
             casino_amount, casino_enabled, manual_amounts, average, percent):
    priority = pat_priority(state, enabled, manual_amounts, graph_amounts)
    percent = selection(percent)
    if priority is not None:
        if priority['manual_stake'] or percent is None:
            return priority
        return dict(priority, amount=amount(average, percent) or '')
    if percent is None:
        return configured_proposal(state, graph_amounts, full_amount, enabled,
                                   road, casino_amount, casino_enabled, manual_amounts)
    linked = amount(average, percent)
    # Preserve existing signal arbitration even when the linked amount is unavailable.
    reference = linked if linked is not None else '0'
    amounts = dict.fromkeys(KEYS, reference)
    chosen = configured_proposal(state, graph_amounts, reference, enabled, road,
                                 reference, casino_enabled, amounts)
    if chosen:
        explicit = dict(graph_amounts or {})
        explicit.update((key, value) for key, value in (manual_amounts or {}).items() if value != '')
        from casino_road_141 import NAME as CASINO
        key = chosen.get('stake_key', chosen['name'])
        manual = explicit.get(key, '')
        if not manual and (key == CASINO or key.startswith(('B:', 'P:'))):
            manual = casino_amount
        chosen = dict(chosen, amount=manual or linked or '', manual_stake=bool(manual),
                      ratio_percent=percent, ratio_average_available=linked is not None)
    return chosen


class RatioPanel:
    def __init__(self, ui, parent):
        self.ui = ui
        tk, ttk = ui.app.tk, ui.app.ttk
        self.frame = ttk.LabelFrame(parent, text='21个买点注码｜来源 × 比例实时联动', padding=(12, 6))
        self.frame.pack(fill='x', padx=12, pady=(6, 8))
        self.choice = tk.StringVar(parent, value=str(ui.ratio_percent) if ui.ratio_percent else 'manual')
        self.average = tk.StringVar(parent, value=str(ui.ratio_average))
        ttk.Label(self.frame, text='当前联动金额', font=('Microsoft YaHei',10,'bold')).grid(row=0,column=0,sticky='w')
        tk.Label(self.frame,textvariable=self.average,bg='white',width=12,
                 font=('Microsoft YaHei',11,'bold'),relief='solid',bd=1).grid(row=0,column=1,padx=12,sticky='ew')
        ttk.Radiobutton(self.frame,text='手填注码（关闭联动）',variable=self.choice,
                        value='manual',command=self.changed).grid(row=1,column=0,columnspan=2,sticky='w',pady=3)
        self.quotes = {}
        self.radios = []
        self.values = []
        for row, percent in enumerate(RATIOS,2):
            radio=ttk.Radiobutton(self.frame,text='{}%'.format(percent),variable=self.choice,
                                 value=str(percent),command=self.changed)
            radio.grid(row=row,column=0,sticky='w',pady=2)
            var=tk.StringVar(parent,value='—')
            label=tk.Label(self.frame,textvariable=var,bg='white',width=12,anchor='e',
                           padx=5,font=('Microsoft YaHei',11,'bold'),relief='solid',bd=1)
            label.grid(row=row,column=1,sticky='ew',padx=12,pady=2)
            self.quotes[percent]=var
            self.radios.append(radio);self.values.append(label)
        from entry_source_155 import SourcePanel
        self.sources=SourcePanel(ui,self.frame)
        ttk.Label(self.frame,text='拍拍连优先采用独立手填注码，不参加比例联动。其他买点沿用原设置。',
                  font=('Microsoft YaHei',10)).grid(row=8,column=0,columnspan=3,sticky='w',pady=(6,0))
        from edition import DIRECTION
        if DIRECTION=='B':
            # 241: 只打庄的下注金额由“下一注▸注码组合”决定（合计四舍五入到整十）；
            # 比例和资金动态／注码动态只作观察，不再参与下注金额。
            self.frame.configure(text='买点注码｜由“下一注▸注码组合”决定（比例与动态只作观察）')
            for child in self.frame.winfo_children():
                if isinstance(child,ttk.Radiobutton):child.state(['disabled'])
            ttk.Label(self.frame,text='241起：正式买点的下注金额＝下一注▸注码组合的合计；资金动态、注码动态只作观察，不参与资金联动。',
                      foreground='#bd1935',wraplength=560).grid(row=9,column=0,columnspan=3,sticky='w',pady=(4,0))
        self.refresh()

    def changed(self):
        previous=self.ui.ratio_percent
        try:
            self.ui.ratio_percent=save(self.ui.switch_directory,self.choice.get())
        except (OSError,ValueError,TypeError) as exc:
            self.choice.set(str(previous) if previous else 'manual')
            self.ui.app.messagebox.showerror('比例保存失败',str(exc),parent=self.frame.winfo_toplevel())
            return
        self.ui.refresh_ratio_selection()

    def refresh(self):
        basis=self.ui.source_basis()
        self.average.set(round_linked(basis) or '—')
        self.sources.refresh()
        for percent,var in self.quotes.items():
            value=amount(basis,percent)
            var.set(value+' 元' if value is not None else '—')
