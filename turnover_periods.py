"""Independent dated turnover metadata, committed atomically with new hands."""
import csv
import sqlite3
import uuid
from datetime import date, datetime, timezone
from decimal import Decimal
from pathlib import Path
from turnover_report import money


def initialize(db):
    if db.execute("SELECT 1 FROM sqlite_master WHERE name='turnover_stamp_insert'").fetchone():
        return
    now = datetime.now(timezone.utc).isoformat()
    today = date.today().isoformat()
    # Trigger and hand insertion share the original transaction. A crash cannot
    # commit a new hand without its date/period, or create a duplicate stamp.
    db.execute('BEGIN IMMEDIATE')
    try:
        db.execute('CREATE TABLE IF NOT EXISTS turnover_periods(id TEXT PRIMARY KEY,name TEXT NOT NULL,start_utc TEXT,start_day TEXT,end_utc TEXT,end_day TEXT)')
        db.execute('CREATE UNIQUE INDEX IF NOT EXISTS turnover_one_active ON turnover_periods((1)) WHERE end_utc IS NULL')
        db.execute('CREATE TABLE IF NOT EXISTS turnover_stamps(request_id TEXT PRIMARY KEY,recorded_utc TEXT,recorded_day TEXT,period_id TEXT NOT NULL REFERENCES turnover_periods(id))')
        if not db.execute('SELECT 1 FROM turnover_periods WHERE end_utc IS NULL').fetchone():
            db.execute('INSERT INTO turnover_periods VALUES(?,?,?,?,NULL,NULL)', (uuid.uuid4().hex,'第1期',now,today))
        if db.execute('SELECT 1 FROM events e LEFT JOIN turnover_stamps t ON t.request_id=e.request_id WHERE e.valid=1 AND t.request_id IS NULL LIMIT 1').fetchone():
            db.execute('INSERT OR IGNORE INTO turnover_periods VALUES(?,?,?,?,?,?)', ('legacy','旧记录（日期未知）',None,None,now,today))
        db.execute("""CREATE TRIGGER turnover_stamp_insert AFTER INSERT ON events WHEN NEW.valid=1 BEGIN
                    INSERT INTO turnover_stamps(request_id,recorded_utc,recorded_day,period_id)
                    VALUES(NEW.request_id,strftime('%Y-%m-%dT%H:%M:%fZ','now'),
                           strftime('%Y-%m-%d','now','localtime'),
                           (SELECT id FROM turnover_periods WHERE end_utc IS NULL)); END""")
        db.commit()
    except BaseException:
        db.rollback()
        raise


def new_period(controller, name=''):
    name = name.strip()
    if len(name)>100:
        raise ValueError('流水期名称最多100字')
    initialize(controller.ledger.store.db)
    # Full database backup includes stamps and every old period.
    controller.backup_now()
    db = controller.ledger.store.db
    now = datetime.now(timezone.utc).isoformat()
    today = date.today().isoformat()
    with db:
        db.execute('UPDATE turnover_periods SET end_utc=?,end_day=? WHERE end_utc IS NULL',(now,today))
        number = db.execute("SELECT COUNT(*) FROM turnover_periods WHERE id!='legacy'").fetchone()[0]+1
        identity = uuid.uuid4().hex
        db.execute('INSERT INTO turnover_periods VALUES(?,?,?,?,NULL,NULL)',(identity,name or '第'+str(number)+'期',now,today))
    return identity


def validate_dates(start, end):
    for value in (start,end):
        if value and date.fromisoformat(value).isoformat()!=value:
            raise ValueError('日期请填写年-月-日，例如2026-10-23')
    if start and end and start>end:
        raise ValueError('开始日期不能晚于结束日期')


def dated_report(database, period=None, start='', end='', page=0, destination=None):
    validate_dates(start,end)
    if type(page) is not int or page<0:
        raise ValueError('页码无效')
    database = Path(database).resolve()
    if destination and Path(destination).resolve()==database:
        raise ValueError('不能覆盖数据库')
    db = sqlite3.connect(database.as_uri()+'?mode=ro',uri=True)
    output = None
    try:
        db.execute('BEGIN')
        periods = [dict(zip(('id','name','start_utc','start_day','end_utc','end_day'),r)) for r in db.execute('SELECT * FROM turnover_periods ORDER BY rowid')]
        active = next(p['id'] for p in periods if p['end_utc'] is None)
        if period=='active':period=active
        if period is not None and period not in {p['id'] for p in periods}:
            raise ValueError('流水期不存在，请刷新')
        names = {p['id']:p['name'] for p in periods}
        totals = {p['id']:Decimal(0) for p in periods}
        daily = {}
        total = selected = unknown = Decimal(0)
        count = 0
        rows = []
        first = last = None
        if destination:
            output = Path(destination).open('w',encoding='utf-8-sig',newline='')
            writer = csv.writer(output)
            writer.writerow(['日期','录入时间（UTC）','流水期','全局口数','庄闲','注额流水','所选范围累计流水'])
        query = """SELECT e.global_count,json_extract(e.payload,'$.a'),json_extract(e.payload,'$.b'),
                   t.recorded_utc,t.recorded_day,COALESCE(t.period_id,'legacy') FROM events e
                   LEFT JOIN turnover_stamps t ON t.request_id=e.request_id
                   WHERE e.valid=1 ORDER BY e.global_count,e.id"""
        for number, result, stake, timestamp, day, pid in db.execute(query):
            value=Decimal(str(stake or 0))
            if not value.is_finite() or value<0:raise ValueError('历史注额无效，请先核对')
            total+=value
            if pid in totals:totals[pid]+=value
            if day is None:unknown+=value
            if period is not None and pid!=period:continue
            if (start or end) and day is None:continue
            if day and ((start and day<start) or (end and day>end)):continue
            selected+=value
            if day:
                first=day if first is None else min(first,day)
                last=day if last is None else max(last,day)
            key=day or '日期未知'
            daily[key]=daily.get(key,Decimal(0))+value
            row=[day or '日期未知',timestamp or '未知',names.get(pid,'日期未知'),number,str(result).upper(),money(value),money(selected)]
            if page*200<=count<(page+1)*200:rows.append(row)
            if output:writer.writerow(row)
            count+=1
        for p in periods:p['total']=money(totals[p['id']])
        begin=start or first
        finish=end or last
        days=(date.fromisoformat(finish)-date.fromisoformat(begin)).days+1 if begin and finish and begin<=finish else 0
        return {'total':money(total),'selected_total':money(selected),'unknown_total':money(unknown),
                'rows':rows,'count':count,'page':page,'pages':max(1,(count+199)//200),
                'periods':periods,'active':active,'selected_period':period,
                'daily':[[day,money(value)] for day,value in sorted(daily.items())],
                'start':begin or '未知','end':finish or '未知','days':days}
    finally:
        if output:output.close()
        db.close()


def export_daily(database, destination, period=None, start='', end=''):
    if Path(destination).resolve()==Path(database).resolve():
        raise ValueError('不能覆盖数据库')
    data=dated_report(database,period,start,end)
    with Path(destination).open('w',encoding='utf-8-sig',newline='') as output:
        writer=csv.writer(output)
        writer.writerow(['日期','当天流水'])
        writer.writerows(data['daily'])
    return data


def show(app):
    if app.busy or not app.controller:return
    existing=getattr(app,'turnover_window',None)
    if existing is not None and existing.winfo_exists():
        existing.deiconify();existing.lift()
        app.turnover_toggle.configure(text='收起流水 ▴')
        app.turnover_load_current()
        return
    tk,ttk=app.tk,app.ttk
    window=tk.Toplevel(app.root);app.turnover_window=window
    window.title('只打庄81858 记账流水 · 日期统计与独立分期')
    window.transient(app.root)
    def hide():
        pending=getattr(app,'turnover_refresh_after',None)
        if pending:
            app.root.after_cancel(pending);app.turnover_refresh_after=None
        window.withdraw()
        app.turnover_toggle.configure(text='记账流水 ▾')
    app.turnover_hide=hide
    window.protocol('WM_DELETE_WINDOW',hide)
    app.turnover_toggle.configure(text='收起流水 ▴')
    window.geometry('1060x660');window.minsize(680,480)
    summary=tk.StringVar(value='正在读取流水……')
    ttk.Label(window,textvariable=summary,font=('Microsoft YaHei',12,'bold'),wraplength=1000).pack(fill='x',padx=12,pady=8)
    ttk.Label(window,text='流水仅累计记录注额，不参与任何下注或资金计算。0.1按0.1计入；旧版无日期记录列为日期未知。日期范围含首尾两天。',wraplength=1000).pack(fill='x',padx=12)
    filters=ttk.Frame(window,padding=10);filters.pack(fill='x')
    selected=tk.StringVar();start=tk.StringVar();end=tk.StringVar()
    ttk.Label(filters,text='流水期').grid(row=0,column=0)
    combo=ttk.Combobox(filters,textvariable=selected,state='readonly',width=22);combo.grid(row=0,column=1,padx=4)
    ttk.Label(filters,text='开始日期').grid(row=0,column=2)
    ttk.Entry(filters,textvariable=start,width=12).grid(row=0,column=3,padx=4)
    ttk.Label(filters,text='结束日期').grid(row=1,column=2,pady=5)
    ttk.Entry(filters,textvariable=end,width=12).grid(row=1,column=3,padx=4)
    ttk.Label(filters,text='格式：2026-10-23').grid(row=1,column=0,columnspan=2,sticky='w')
    period_name=tk.StringVar()
    ttk.Label(filters,text='新一期名称').grid(row=2,column=0,sticky='w')
    ttk.Entry(filters,textvariable=period_name,width=22).grid(row=2,column=1,padx=4,pady=4)
    ttk.Label(filters,text='可留空，最多100字').grid(row=2,column=2,columnspan=3,sticky='w')
    notebook=ttk.Notebook(window);app.turnover_notebook=notebook;notebook.pack(fill='both',expand=True,padx=10,pady=5)
    def table(title,headers):
        frame=ttk.Frame(notebook);notebook.add(frame,text=title)
        tree=ttk.Treeview(frame,columns=list(range(len(headers))),show='headings')
        for i,h in enumerate(headers):tree.heading(str(i),text=h);tree.column(str(i),width=140,minwidth=85,anchor='e')
        v=ttk.Scrollbar(frame,orient='vertical',command=tree.yview);h=ttk.Scrollbar(frame,orient='horizontal',command=tree.xview)
        tree.configure(yscrollcommand=v.set,xscrollcommand=h.set)
        tree.grid(row=0,column=0,sticky='nsew');v.grid(row=0,column=1,sticky='ns');h.grid(row=1,column=0,sticky='ew')
        frame.columnconfigure(0,weight=1);frame.rowconfigure(0,weight=1)
        return tree
    daily=table('每日流水',['日期','当天流水'])
    detail=table('逐口明细',['日期','录入时间（UTC）','流水期','全局口数','庄闲','注额流水','所选范围累计流水'])
    periods_tree=table('历史分期',['流水期','开始日期','结束日期','状态','本期总流水'])
    bar=ttk.Frame(window,padding=8);bar.pack(fill='x')
    status=tk.StringVar();ttk.Label(window,textvariable=status).pack(fill='x',padx=12,pady=(0,8))
    state={'page':0,'pages':1,'choices':{},'active':None}
    def options():return state['choices'].get(selected.get(),'active'),start.get().strip(),end.get().strip()
    def load(page=0,active=False):
        if app.busy or not window.winfo_exists():return
        period,a,b=options()
        if active:period='active';start.set('');end.set('');a=b=''
        database=app.controller.ledger.path
        def done(data):
            if not window.winfo_exists():return
            if data['page']>=data['pages']:
                load(data['pages']-1);return
            state.update(page=data['page'],pages=data['pages'],active=data['active'])
            choices={'全部流水':None}
            for index,p in enumerate(data['periods'],1):choices[str(index)+' · '+p['name']+('（进行中）' if p['end_utc'] is None else '（已结束）')]=p['id']
            state['choices']=choices;combo['values']=list(choices)
            selected.set(next(k for k,v in choices.items() if v==data['selected_period']))
            for tree in (daily,detail,periods_tree):tree.delete(*tree.get_children())
            for row in data['daily']:daily.insert('','end',values=row)
            for row in data['rows']:detail.insert('','end',values=row)
            for p in data['periods']:periods_tree.insert('','end',values=(p['name'],p['start_day'] or '未知',p['end_day'] or '—','进行中' if p['end_utc'] is None else '已结束',p['total']))
            summary.set('所选流水：'+data['selected_total']+' 元　｜　历史总流水：'+data['total']+' 元\n日期：'+data['start']+' 至 '+data['end']+'　共'+str(data['days'])+'天（含首尾）')
            status.set('明细第'+str(data['page']+1)+'/'+str(data['pages'])+'页，每页200口；日期未知流水共'+data['unknown_total']+'元，日期筛选时不计入。')
        app.submit(lambda:dated_report(database,period,a,b,page),done,'正在查询日期与分期流水……')
    def finish():
        if app.busy:return
        name=period_name.get().strip()
        if len(name)>100:
            app.messagebox.showerror('名称过长','流水期名称最多100字',parent=window);return
        if not app.messagebox.askyesno('结束本期，开始新一期','只结束当前流水期，新一期从零累计。牌局、资金和历史记录不变。结束前会完整备份。继续吗？',parent=window):return
        def done(_):
            if window.winfo_exists():period_name.set('');load(active=True)
        app.submit(lambda:new_period(app.controller,name),done,'正在备份并开启新一期流水……')
    def export():
        if app.busy:return
        destination=app.filedialog.asksaveasfilename(parent=window,title='导出所选日期和流水期明细',defaultextension='.csv',initialfile='只打庄81858_日期流水.csv',filetypes=[('中文表格','*.csv')])
        if not destination:return
        p,a,b=options();database=app.controller.ledger.path
        app.submit(lambda:dated_report(database,p,a,b,destination=destination),lambda _:app.messagebox.showinfo('导出完成','所选范围流水明细已导出。',parent=window) if window.winfo_exists() else None,'正在导出流水……')
    ttk.Button(filters,text='查询 / 刷新',command=lambda:load()).grid(row=0,column=4,padx=5)
    ttk.Button(filters,text='查看当前期',command=lambda:load(active=True)).grid(row=1,column=4,padx=5)
    def daily_export():
        if app.busy:return
        destination=app.filedialog.asksaveasfilename(parent=window,title='导出所选每日流水',defaultextension='.csv',initialfile='只打庄81858_每日流水.csv',filetypes=[('中文表格','*.csv')])
        if not destination:return
        p,a,b=options();database=app.controller.ledger.path
        app.submit(lambda:export_daily(database,destination,p,a,b),lambda _:app.messagebox.showinfo('导出完成','所选范围每日流水已导出。',parent=window) if window.winfo_exists() else None,'正在导出每日流水……')
    for text,fn in [('上一页',lambda:load(max(0,state['page']-1))),('下一页',lambda:load(min(state['pages']-1,state['page']+1))),('导出所选明细',export),('结束本期，开始新一期',finish)]:ttk.Button(bar,text=text,command=fn).pack(side='left',padx=4)
    ttk.Button(bar,text='导出每日流水',command=daily_export).pack(side='left',padx=4)
    ttk.Button(bar,text='收起流水',command=hide).pack(side='right',padx=4)
    app.turnover_tree=detail;app.turnover_summary=summary;app.turnover_load=load
    app.turnover_daily_tree=daily;app.turnover_period_tree=periods_tree
    app.turnover_start=start;app.turnover_end=end;app.turnover_selector=selected;app.turnover_finish=finish
    app.turnover_period_name=period_name
    app.turnover_load_current=lambda:load(state['page'])
    def refresh_visible():
        app.turnover_refresh_after=None
        if not window.winfo_exists() or window.state()=='withdrawn' or getattr(app,'ui_closed',False):return
        if app.busy or getattr(app,'history_pending',False):
            app.turnover_refresh_after=app.root.after(150,refresh_visible);return
        load(state['page'])
    def schedule_refresh():
        if not window.winfo_exists() or window.state()=='withdrawn':return
        pending=getattr(app,'turnover_refresh_after',None)
        if pending:app.root.after_cancel(pending)
        app.turnover_refresh_after=app.root.after(150,refresh_visible)
    app.schedule_turnover_refresh=schedule_refresh
    load(active=True)

