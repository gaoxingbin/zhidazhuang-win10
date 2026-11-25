"""Display-only numbered catalogue of the nineteen existing entry models."""
from eight_entry_133 import EIGHT_NAMES
from casino_road_141 import PATTERNS
from rolling_entry_143 import STOP
from boll_entry_161 import NAME as BOLL


def catalogue():
    rows = [(name, 'original', name) for name in EIGHT_NAMES]
    for side, patterns in PATTERNS.items():
        for pattern in patterns:
            text = ''.join('庄' if c == 'B' else '闲' for c in pattern)
            rows.append(('买{}：{}'.format('庄' if side == 'B' else '闲', text),
                         'casino', '{}:{}'.format(side, pattern)))
    rows.extend((name, 'original', name) for name in ('突破打单跳', '两庄打闲'))
    rows.append((BOLL, 'original', BOLL))
    return tuple(rows)


def build_catalogue(app, parent, enabled, switch_one, pat_label, amounts):
    """Reuse the eight persisted switches and the ONE shared casino switch."""
    tk, ttk = app.tk, app.ttk
    box = ttk.LabelFrame(parent, text='21个买点｜1—21编号对照', padding=(8, 6))
    box.pack(fill='x', padx=12, pady=(0, 4))
    for col in (0, 2, 4):
        box.columnconfigure(col, weight=1, uniform='entry-catalogue')
    for col in (1, 3):
        ttk.Separator(box, orient='vertical').grid(
            row=0, column=col, rowspan=7, sticky='ns', padx=8)
    variables, cells, amount_vars = {}, [], {}
    for index, (title, kind, key) in enumerate(catalogue()):
        column, row = divmod(index, 7)
        cell = ttk.Frame(box, padding=(3, 3))
        cell.grid(row=row, column=column*2, sticky='nsew', pady=1)
        cell.columnconfigure(0, weight=1)
        caption = '{:02d}. {}'.format(index+1, title)
        label = ttk.Label(cell, text=caption, font=('Microsoft YaHei', 10, 'bold'))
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
    ttk.Label(box, text='05拍拍连优先使用手填金额；其他空白沿用原设置；09—18共用赌场开关；19—21独立开关；两个新增买闲指标可独立设置注码。',
              font=('Microsoft YaHei', 9)).grid(
                  row=7, column=0, columnspan=5, sticky='w', pady=(5, 0))
    return box, variables, tuple(cells), amount_vars
