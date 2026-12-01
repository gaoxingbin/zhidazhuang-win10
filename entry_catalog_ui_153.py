"""Display-only numbered catalogue of the supported entry models."""
from signal_mirror import mirror_text as M
from eight_entry_133 import EIGHT_NAMES
from casino_road_141 import PATTERNS
from boll_entry_161 import NAME as BOLL


from single_player_entry_193 import NAME as SINGLE_PLAYER


def catalogue():
    rows = [(name, 'original', name) for name in EIGHT_NAMES]
    for side, patterns in PATTERNS.items():
        for pattern in patterns:
            text = ''.join('庄' if c == 'B' else '闲' for c in pattern)
            if (side, pattern) in (('B', 'BBPP'), ('P', 'PPBB')):
                from pair_entry_204 import NAME
                text = NAME
            rows.append(('买{}：{}'.format('庄' if side == 'B' else '闲', text),
                         'casino', '{}:{}'.format(side, pattern)))
    rows.extend((name, 'original', name) for name in ('突破打单跳', '两庄打闲'))
    rows.append((BOLL, 'original', BOLL))
    rows.append((SINGLE_PLAYER, 'original', SINGLE_PLAYER))
    return tuple(rows)


def buy_side(key):
    if key == BOLL:
        return None
    if key.startswith('P:') or key in ('突破打单跳', '两庄打闲'):
        return 'P'
    return 'B'


def build_catalogue(app, parent, enabled, switch_one, pat_label, amounts, *, banker_only=False, player_widgets=None):
    """Reuse the eight persisted switches and the ONE shared casino switch."""
    tk, ttk = app.tk, app.ttk
    box = ttk.LabelFrame(parent, text='买点设置', padding=(8, 6))
    box.pack(fill='x', padx=12, pady=(0, 4))
    for column in (0, 2):
        box.columnconfigure(column, weight=1, uniform='entry-catalogue')
    colors = {'B': '#bd1935', 'P': '#1558bb', None: '#586474'}
    next_row = {'B': 1, 'P': 1}
    for side, column, heading in (('B', 0, '买庄'), ('P', 2, '买闲')):
        label = ttk.Label(box, text=M(heading), foreground=colors[side], font=('Microsoft YaHei', 10, 'bold'))
        label.grid(row=0, column=column, sticky='w', padx=3)
        if player_widgets is not None and side == 'P':
            player_widgets.append(label)
    variables, cells, amount_vars = {}, [], {}
    rows = tuple(row for row in catalogue()
                 if not banker_only or buy_side(row[2]) != 'P' or row[2] in ('突破打单跳', 'P:PPBB'))
    if player_widgets is not None:
        from entry_rules_206 import BEAD, BEAD_LABEL, REMOVED
        rows = tuple((BEAD_LABEL if key == BEAD else title, kind, key)
                     for title, kind, key in rows if key not in REMOVED)
    for index, (title, kind, key) in enumerate(rows):
        side = buy_side(key)
        cell = ttk.Frame(box, padding=(3, 3))
        if side is None:
            cell.grid(row=max(next_row.values()) + 1, column=0,
                      columnspan=3, sticky='ew', pady=(5, 1))
        else:
            cell.grid(row=next_row[side], column=0 if side == 'B' else 2,
                      sticky='ew', pady=1)
            next_row[side] += 1
            if player_widgets is not None and side == 'P':
                player_widgets.append(cell)
        cell.columnconfigure(0, weight=1)
        caption = '{:02d}. {}'.format(index+1, title)
        label = ttk.Label(cell, text=M(caption), foreground=colors[side], font=('Microsoft YaHei', 10, 'bold'))
        label.grid(row=0, column=0, sticky='w', padx=(0, 6))
        if kind == 'original':
            if key == '拍拍连':
                label.configure(textvariable=pat_label)
            var = tk.BooleanVar(parent, value=enabled[key])
            variables[key] = var
            ttk.Checkbutton(cell, text='开启', variable=var,
                            command=lambda n=key, v=var: switch_one(n, v)).grid(
                                row=1, column=0, sticky='w')
        elif kind == 'casino':
            # These ten recognizers have always shared a setting; do not
            # invent independent switches or change their saving semantics.
            ttk.Label(cell, text='共用开关', foreground='#586474').grid(
                row=1, column=0, sticky='w')
        else:
            ttk.Label(cell, text='自动', foreground='#586474').grid(
                row=1, column=0, sticky='w')
        var = tk.StringVar(parent, value=amounts.get(key, ''))
        amount_vars[key] = var
        ttk.Label(cell, text='注码').grid(row=1, column=1, padx=(6, 3))
        entry = tk.Entry(cell, textvariable=var, width=9, justify='center',
                         bg='white', font=('Microsoft YaHei', 10, 'bold'))
        entry.grid(row=1, column=2, sticky='e')
        if kind == 'automatic':
            entry.configure(state='readonly', readonlybackground='white')
        label.grid_configure(columnspan=3)
        cells.append(cell)
    ttk.Separator(box, orient='vertical').grid(
        row=0, column=1, rowspan=max(next_row.values()), sticky='ns', padx=8)
    return box, variables, tuple(cells), amount_vars
