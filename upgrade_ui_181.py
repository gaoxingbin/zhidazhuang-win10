"""Desktop controls for the 181 edition."""

from decimal import Decimal
import json
import re
from pathlib import Path

import code_hole_169 as code_hole
from baccarat_long_indicators import chop_color, chop_label, lsi_color


class Preferences:
    def __init__(self, directory):
        self.path = Path(directory) / 'desktop-preferences-181.json' if directory is not None else None
        self.data = self.read()

    def read(self):
        if self.path is None:
            return {}
        try:
            data = json.loads(self.path.read_text(encoding='utf-8'))
            return data if isinstance(data, dict) else {}
        except (OSError, ValueError):
            return {}

    def save(self, **values):
        from upgrade_core import atomic_json
        updated = dict(self.read(), **values)
        if self.path is not None:
            atomic_json(self.path, updated)
        self.data = updated


def apply_unified(banker, players, bollinger, amounts):
    def adjust(quote, direction):
        raw = amounts.get(direction)
        if quote and raw is not None and not quote.get('manual_stake'):
            return dict(quote, amount=raw)
        return quote

    banker = adjust(banker, 'B')
    if 'P' in amounts:
        players = tuple((name, amounts['P']) for name, _ in players)
    if bollinger:
        bollinger = adjust(bollinger, bollinger['direction'])
    return banker, players, bollinger


def add_unified_amounts(ui, parent):
    app = ui.app
    box = app.ttk.Frame(parent, padding=(20, 4))
    box.pack(fill='x')
    box.columnconfigure((0, 2), weight=1, uniform='entry-catalogue')
    app.ttk.Separator(box, orient='vertical').grid(row=0, column=1, sticky='ns', padx=8)
    fields = {}
    groups = {}
    saved_fields = ui.upgrade_preferences.data.get('unified_fields', {})
    for side, column, caption in (('B', 0, '买庄统一注码'), ('P', 2, '买闲统一注码')):
        group = app.ttk.Frame(box)
        group.grid(row=0, column=column, sticky='ew')
        groups[side] = group
        if side == 'P' and getattr(ui, 'rules_206', False):
            ui.player_setting_widgets.append(group)
        enabled = app.tk.BooleanVar(box, value=side in ui.unified_amounts)
        raw = app.tk.StringVar(box, value=saved_fields.get(side, ui.unified_amounts.get(side, '')))
        fields[side] = enabled, raw
        app.ttk.Checkbutton(group, text=caption, variable=enabled).pack(side='left')
        app.ttk.Entry(group, textvariable=raw, width=12).pack(side='left', padx=(2, 10))

    def save():
        entries = {side: raw.get().strip() for side, (_, raw) in fields.items()}
        amounts = {side: entries[side] for side, (enabled, _) in fields.items() if enabled.get()}
        if any(not re.fullmatch(r'[0-9]+(?:\.[0-9]{1,2})?', value) for value in amounts.values()):
            app.messagebox.showerror('统一注码', '请填写有效的非负金额，最多两位小数。', parent=box.winfo_toplevel())
            return
        try:
            ui.upgrade_preferences.save(unified_fields=entries, unified_amounts=amounts)
        except OSError as error:
            app.messagebox.showerror('统一注码保存失败', str(error), parent=box.winfo_toplevel())
            return
        ui.unified_amounts = amounts
        ui._last_signal_signature = None
        if getattr(app, 'view', None):
            ui.update(app.view.get('six_model'), app.view['modification']['current'],
                      app.view.get('three_bead_road'))

    app.ttk.Button(box, text='应用', command=save).pack(in_=groups['B'] if getattr(ui, 'rules_206', False) else group, side='right')


def current_code_hole_previews(stats, base, raw, direction="庄"):
    from dynamic_controls import rounded

    stake = code_hole.base_value(raw)
    if stats is None or stake is None or direction not in ('庄', '闲'):
        return (('—', '#222222'),) * 2

    net = Decimal(str(stats['net']))
    win_side, loss_side = ('banker', 'player') if direction == '庄' else ('player', 'banker')
    payout = rounded(stake * Decimal('0.95')) if direction == '庄' else stake
    win = dict(stats, active=True, net=net + payout)
    loss = dict(stats, active=True, net=net - stake)
    win[win_side] += 1
    loss[loss_side] += 1
    return code_hole.present(win, base), code_hole.present(loss, base)


class CodeHolePreview:
    def __init__(self, app, parent):
        self.app = app
        self.stats = None
        self.base = ''
        self.frame = app.ttk.Frame(parent)
        self.labels = []
        for row, (caption, color) in enumerate((('假如赢', '#bd1935'), ('假如输', '#1558bb'))):
            app.ttk.Label(self.frame, text=caption, foreground=color).grid(row=row, column=0, sticky='w')
            label = app.ttk.Label(self.frame, text='—', width=12, anchor='e', foreground=color)
            label.grid(row=row, column=1, padx=(4, 0), sticky='e')
            self.labels.append(label)
        self.bet = getattr(app, 'bet', None)
        self.direction = getattr(app, 'direction', None)
        for source in (self.bet, self.direction):
            if source is not None:
                source.trace_add('write', self.refresh)

    def render(self, stats, base):
        self.stats, self.base = stats, base
        self.refresh()

    def refresh(self, *_):
        if self.bet is None or self.direction is None:
            return
        values = current_code_hole_previews(self.stats, self.base, self.bet.get().strip(),
                                            self.direction.get())
        for label, (text, _) in zip(self.labels, values):
            label.configure(text=text)


class CurrentCodeHole:
    def __init__(self, app, parent, directory):
        self.app = app
        self.preferences = Preferences(directory)
        self.stats = None
        self.frame = app.ttk.Frame(parent)
        self.base = app.tk.StringVar(self.frame, value=self.preferences.data.get('current_code_hole', '150'))
        current = app.ttk.Frame(self.frame)
        current.pack(anchor='w')
        app.ttk.Label(current, text='码洞').pack(side='left')
        self.reading = app.ttk.Label(current, text='—', width=12)
        self.reading.pack(side='left', padx=(4, 8))
        app.ttk.Label(current, text='基础注码').pack(side='left')
        entry = app.ttk.Entry(current, textvariable=self.base, width=8)
        entry.pack(side='left', padx=3)
        entry.bind('<Return>', self.save)
        app.ttk.Button(current, text='保存', command=self.save).pack(side='left')

        self.average_reading = app.ttk.Label(self.frame, text='平均码洞：—')
        self.average_reading.pack(anchor='w')
        self.preview = CodeHolePreview(app, self.frame)
        self.preview.frame.pack(anchor='w', pady=(2, 0))

    def save(self, event=None):
        raw = self.base.get().strip()
        if code_hole.base_value(raw) is None:
            self.app.notice.set('请输入有效的码洞基础注码')
            return
        try:
            self.preferences.save(current_code_hole=raw)
        except OSError as error:
            self.app.notice.set(str(error))
            return
        self.render(self.stats)

    def render(self, stats):
        self.stats = stats
        source = dict(stats, active=bool(stats['hands'])) if stats else None
        label, color = code_hole.present(source, self.preferences.data.get('current_code_hole', '150'))
        self.reading.configure(text=label, foreground=color)
        avg_source = dict(stats, active=True) if stats else None
        average, average_color = code_hole.average_present(avg_source, self.preferences.data.get('current_code_hole', '150'))
        self.average_reading.configure(text='平均码洞：'+average, foreground=average_color)
        self.preview.render(stats, self.preferences.data.get('current_code_hole', '150'))


class IndicatorDescriptions:
    def __init__(self, parent):
        from tkinter import ttk
        self.button = ttk.Button(parent, text='▸', width=2, command=self.toggle)
        self.button.grid(row=0, column=3, rowspan=2)
        self.details = ttk.Frame(parent)
        self.details.grid(row=2, column=0, columnspan=4, sticky='w')
        self.details.grid_remove()
        self.labels = [ttk.Label(self.details) for _ in range(3)]
        for label in self.labels:
            label.pack(anchor='w')
        self.expanded = False

    def toggle(self):
        self.expanded = not self.expanded
        self.button.configure(text='▾' if self.expanded else '▸')
        if self.expanded:
            self.details.grid()
        else:
            self.details.grid_remove()

    def render(self, chop, model, count):
        label = chop_label(chop)
        description = {'集中': '集中，偏长路', '一般': '拉锯，不长不短', '曲折': '不集中，偏短路'}.get(label, label)
        self.labels[0].configure(text='CHOP：'+description, foreground=chop_color(chop))
        for label, period, states in ((self.labels[1], 60, model.lsi60_states),
                                      (self.labels[2], 120, model.lsi_states)):
            if count < period:
                label.configure(text=f'LSI{period}：{count}/{period}', foreground='#374151')
            else:
                side = states[-1]
                description = {1: '偏庄', -1: '偏闲', 0: '中性'}[side]
                label.configure(text=f'LSI{period}：{description}', foreground=lsi_color(side))


def add_quick_results(app, parent, *, loss_parent=None):
    panel = app.ttk.Frame(parent)
    if loss_parent is None:
        panel.grid(row=0, column=2, sticky='ew')
    else:
        panel.pack(fill='x',expand=True)
    app.quick_result_panel = panel
    fields = []
    for index, (caption, color) in enumerate((('赢：', '#bd1935'), ('输：', '#1558bb'))):
        host = loss_parent if index==1 and loss_parent is not None else panel
        column = 0 if loss_parent is not None else index
        host.columnconfigure(column, weight=1, uniform='quick-result')
        frame = app.tk.Frame(host, highlightbackground=color, highlightthickness=1)
        frame.grid(row=0, column=column, sticky='ew', padx=1)
        app.tk.Label(frame, text=caption, foreground=color).pack(side='left')
        value = app.tk.StringVar(frame)
        entry = app.tk.Entry(frame, textvariable=value, foreground=color, width=4, relief='flat')
        entry.pack(side='left', fill='x', expand=True)
        app.edit_widgets.append((entry, 'normal'))
        fields.append(value)
    app.quick_result_fields = fields

    def confirm():
        from app_controller import amount
        values = [(side, field.get().strip()) for side, field in zip(('B', 'P'), fields)
                  if field.get().strip()]
        if len(values) != 1:
            app.notice.set('请只在赢或输其中一框填写金额')
            return
        side, raw = values[0]
        try:
            amount(raw)
            if not re.fullmatch(r'[0-9]+(?:\.[0-9]{1,2})?', raw):
                raise ValueError('请输入非负金额，最多两位小数')
        except ValueError as error:
            app.notice.set(str(error))
            return
        app.adjust_quick_result(side == 'B', raw)

    button = app.ttk.Button(panel if loss_parent is None else loss_parent,
                            text='确定', command=confirm, style='AnalysisCompact.TButton')
    button.grid(row=0, column=2 if loss_parent is None else 1, sticky='ew', padx=1)
    app.record_buttons.append(button)
