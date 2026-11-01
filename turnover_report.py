"""Read-only turnover reports; no changes to accounting or database schema."""
import csv
import sqlite3
from decimal import Decimal
from pathlib import Path


def money(value):
    return format(Decimal(str(value)), '.2f')


def report(database, page=0, page_size=200, destination=None, symbol_direction='B'):
    from result_symbols import result_symbol,result_heading
    if type(page) is not int or page < 0 or not 1 <= page_size <= 1000:
        raise ValueError('流水查询页码或数量无效')
    database = Path(database).resolve()
    if destination is not None and Path(destination).resolve() == database:
        raise ValueError('导出文件不能覆盖数据库')
    db = sqlite3.connect(database.as_uri() + '?mode=ro', uri=True)
    output = None
    try:
        db.execute('BEGIN')
        # Valid B/P rows alone contribute; cash events and virtual targets do not.
        query = """SELECT global_count,json_extract(payload,'$.a'),
                   json_extract(payload,'$.b'),json_extract(state,'$.R')
                   FROM events WHERE valid=1 ORDER BY global_count,id"""
        total = Decimal(0)
        round_total = Decimal(0)
        round_number = None
        rows = []
        count = positive = round_count = 0
        if destination is not None:
            output = Path(destination).open('w', encoding='utf-8-sig', newline='')
            writer = csv.writer(output)
            writer.writerow(['全局口数',result_heading(symbol_direction),'回合号','本口流水','本回合累计流水','历史累计流水'])
        for number, result, stake, current_round in db.execute(query):
            if current_round != round_number:
                round_number = current_round
                round_total = Decimal(0)
                round_count = 0
            value = Decimal(str(stake or 0))
            if not value.is_finite() or value < 0:
                raise ValueError('存在无效注额，停止流水统计，请先核对历史记录')
            total += value
            round_total += value
            positive += int(value > 0)
            round_count += 1
            row = [number, result_symbol(str(result).upper(),symbol_direction), current_round, money(value), money(round_total), money(total)]
            if page * page_size <= count < (page + 1) * page_size:
                rows.append(row)
            if output is not None:
                writer.writerow(row)
            count += 1
        return {'total': money(total), 'round_total': money(round_total),
                'round': round_number or 0, 'count': count, 'positive_count': positive,
                'round_count': round_count, 'page': page, 'page_size': page_size,
                'pages': max(1, (count + page_size - 1) // page_size), 'rows': rows}
    finally:
        if output is not None:
            output.close()
        db.close()


def show(app):
    from edition import NAME
    from result_symbols import result_heading
    direction=app.view['modification']['settings']['direction']
    if not app.controller or app.busy:
        return
    existing = getattr(app, 'turnover_window', None)
    if existing is not None and existing.winfo_exists():
        existing.deiconify()
        existing.lift()
        return
    tk, ttk = app.tk, app.ttk
    window = tk.Toplevel(app.root)
    app.turnover_window = window
    window.title(NAME+' · 流水统计与明细')
    window.geometry('900x560')
    window.minsize(600, 360)
    summary = tk.StringVar(value='正在统计已保存记录……')
    ttk.Label(window, textvariable=summary, font=('Microsoft YaHei', 12, 'bold'),
              wraplength=850).pack(fill='x', padx=12, pady=10)
    ttk.Label(window, text='流水按记录注额累计，与输赢及佣金无关；虚拟追加、资金存取不计。\n'
              '未下注请记录0；已有的0.1记录会按0.1计入。回合归零不清历史总流水。',
              wraplength=850).pack(fill='x', padx=12, pady=(0, 8))
    frame = ttk.Frame(window)
    frame.pack(fill='both', expand=True, padx=10)
    headings = ['全局口数',result_heading(direction),'回合号','本口流水','本回合累计流水','历史累计流水']
    tree = ttk.Treeview(frame, columns=list(range(6)), show='headings')
    for index, heading in enumerate(headings):
        tree.heading(str(index), text=heading)
        tree.column(str(index), width=130, minwidth=90, anchor='e')
    vertical = ttk.Scrollbar(frame, orient='vertical', command=tree.yview)
    horizontal = ttk.Scrollbar(frame, orient='horizontal', command=tree.xview)
    tree.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
    tree.grid(row=0, column=0, sticky='nsew')
    vertical.grid(row=0, column=1, sticky='ns')
    horizontal.grid(row=1, column=0, sticky='ew')
    frame.columnconfigure(0, weight=1)
    frame.rowconfigure(0, weight=1)
    status = tk.StringVar()
    bar = ttk.Frame(window, padding=10)
    bar.pack(fill='x')
    page = [0]
    pages = [1]

    def load(target=None):
        if app.busy or not window.winfo_exists():
            return
        requested = page[0] if target is None else max(0, min(target, pages[0]-1))
        database = app.controller.ledger.path
        def done(data):
            if not window.winfo_exists():
                return
            page[0], pages[0] = data['page'], data['pages']
            tree.delete(*tree.get_children())
            for row in data['rows']:
                tree.insert('', 'end', values=row)
            summary.set('历史总流水：' + data['total'] + ' 元　｜　第' + str(data['round']) +
                        '回合流水：' + data['round_total'] + ' 元\n有效记录：' + str(data['count']) +
                        '口　其中注额大于0：' + str(data['positive_count']) + '口')
            status.set('第' + str(page[0]+1) + '/' + str(pages[0]) + '页，每页200口；新增或更正记录后点刷新')
        app.submit(lambda: report(database, requested,symbol_direction=direction), done, '正在只读统计全部历史流水……')

    def export():
        if app.busy:
            return
        destination = app.filedialog.asksaveasfilename(parent=window, title='导出全部流水明细',
                       defaultextension='.csv', initialfile=NAME+'_流水明细.csv',
                       filetypes=[('表格文件', '*.csv')])
        if not destination:
            return
        database = app.controller.ledger.path
        app.submit(lambda: report(database, destination=destination,symbol_direction=direction),
                   lambda _: app.messagebox.showinfo('流水已导出', '全部流水明细已导出。', parent=window)
                   if window.winfo_exists() else None, '正在导出全部流水明细……')

    for text, callback in [('上一页', lambda: load(page[0]-1)), ('下一页', lambda: load(page[0]+1)),
                           ('刷新', lambda: load(0)), ('导出全部明细', export)]:
        ttk.Button(bar, text=text, command=callback).pack(side='left', padx=3)
    ttk.Label(window, textvariable=status).pack(fill='x', padx=12, pady=(0, 8))
    app.turnover_tree = tree
    app.turnover_summary = summary
    app.turnover_load = load
    load()
