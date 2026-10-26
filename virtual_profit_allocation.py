"""Four-checkpoint virtual-profit allocation for the desktop derivative."""
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

def allocation_rows(goal):
    """Return preview only; never create ledger or virtual-account events."""
    try:
        value = Decimal(str(goal))
    except (InvalidOperation, ValueError):
        raise ValueError('请输入有效的预期盈利')
    if not value.is_finite() or value <= 0:
        raise ValueError('预期盈利必须为正数')
    if value < Decimal('0.01'):
        raise ValueError('预期盈利不得低于0.01')
    try:
        ratio = value / Decimal('1000')
        total = Decimal('0.00')
        rows = []
        for checkpoint, base in ((5, '5'), (10, '25'), (15, '70'), (20, '1000')):
            added = (Decimal(base) * ratio).quantize(Decimal('.01'), rounding=ROUND_HALF_UP)
            total += added
            rows.append((checkpoint, added, total))
        return rows
    except (InvalidOperation, OverflowError) as exc:
        raise ValueError('预期盈利金额超出可计算范围') from exc

def attach_allocation_panel(app, parent, tk, ttk):
    """Attach a collapsed preview to the existing sole expected-profit input."""
    box = ttk.Frame(parent)
    app.virtual_allocation_panel = box
    button = ttk.Button(box, text='虚拟利润分配 ▾')
    button.pack(anchor='w')
    body = ttk.Frame(box)
    app.virtual_allocation_body = body
    for column, title in enumerate(('下分关口', '本次新增', '累计虚拟利润')):
        ttk.Label(body, text=title).grid(row=0, column=column, padx=5, sticky='w')
    values = []
    for row, checkpoint in enumerate((5, 10, 15, 20), 1):
        ttk.Label(body, text=f'下分{checkpoint}口').grid(row=row, column=0, padx=5, sticky='w')
        added = tk.StringVar(value='—')
        total = tk.StringVar(value='—')
        values.append((added, total))
        ttk.Label(body, textvariable=added).grid(row=row, column=1, padx=5, sticky='e')
        ttk.Label(body, textvariable=total).grid(row=row, column=2, padx=5, sticky='e')
    app.virtual_allocation_values = values
    status = tk.StringVar(value='')
    ttk.Label(body, textvariable=status).grid(row=5, column=0, columnspan=3, sticky='w')
    ttk.Label(body, text='下分＝本回合闲口数－庄口数；此处仅预览，不自动追加或改动账户。').grid(
        row=6, column=0, columnspan=3, sticky='w')
    def refresh(*_):
        try:
            rows = allocation_rows(app.expected_profit.get().strip())
            for (_, added, total), (added_var, total_var) in zip(rows, values):
                added_var.set(format(added, '.2f'))
                total_var.set(format(total, '.2f'))
            # These are four independent additions, not a 1000-total split.
            # Keep the user aware that this panel is preview-only.
            status.set('四档分别新增，合计 '+format(rows[-1][2], '.2f')+'；仅供试算，不自动记账')
        except (ValueError, ArithmeticError):
            for added_var, total_var in values:
                added_var.set('—')
                total_var.set('—')
            status.set('请输入有效的正数预期盈利')
    shown = [False]
    def toggle():
        shown[0] = not shown[0]
        if shown[0]:
            body.pack(fill='x')
        else:
            body.pack_forget()
        button.configure(text='虚拟利润分配 ▴' if shown[0] else '虚拟利润分配 ▾')
    button.configure(command=toggle)
    app.toggle_virtual_allocation = toggle
    app.expected_profit.trace_add('write', refresh)
    refresh()
    return box
