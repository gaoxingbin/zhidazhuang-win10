"""Selected-row editing, explicit ownership review and paged detail tables."""
from decimal import Decimal
from display_rounding import whole
from datetime import datetime
from history_edit import prepare_edit,finish_edit

def selected(app):
    return [app.row_by_id[str(i)] for i in app.tree.selection() if str(i) in app.row_by_id]

def review_table(app,title,headers,rows,warning):
    window=app.tk.Toplevel(app.root);window.title(title);window.geometry('980x520');window.transient(app.root)
    app.ttk.Label(window,text=warning,wraplength=940,foreground='#a52a2a').pack(fill='x',padx=12,pady=10)
    frame=app.ttk.Frame(window);frame.pack(fill='both',expand=True,padx=10)
    tree=app.ttk.Treeview(frame,columns=list(range(len(headers))),show='headings',selectmode='none')
    for i,h in enumerate(headers):tree.heading(str(i),text=h);tree.column(str(i),width=120,anchor='e')
    for row in rows:tree.insert('','end',values=[whole(v) if any(t in str(headers[i]) for t in ('金额','注额','盈亏','利润','资金')) else v for i,v in enumerate(row)])
    tree.pack(side='left',fill='both',expand=True);bar=app.ttk.Scrollbar(frame,orient='vertical',command=tree.yview);bar.pack(side='right',fill='y');tree.configure(yscrollcommand=bar.set)
    approved=[False]
    def finish(value):approved[0]=value;window.destroy()
    bar=app.ttk.Frame(window,padding=10);bar.pack(fill='x')
    app.ttk.Button(bar,text='确认并继续',command=lambda:finish(True)).pack(side='right',padx=6)
    app.ttk.Button(bar,text='取消，保留原历史',command=lambda:finish(False)).pack(side='right')
    window.grab_set();app.root.wait_window(window);return approved[0]

def begin(app,edits=None,deletes=(),reason='选中记录更正'):
    if app.busy or not app.controller or app.controller.closed:return
    old=app.controller;app.history_pending=True
    def reload(workspace,error=None):
        from desktop_app import desktop_controller
        try:
            c=desktop_controller(workspace.root);return c,c.snapshot(),c.batch_rows(),error
        except Exception as problem:return None,None,None,str(error or '')+'；'+str(problem)
    def prepare():
        try:
            old.close(False)
            return old.workspace,prepare_edit(old.workspace,edits,deletes,reason),None
        except Exception as error:return old.workspace,None,str(error)
    def completed(data):app.history_pending=False;app.replaced(data)
    def prepared(result):
        workspace,plan,error=result
        if error:app.submit(lambda:reload(workspace,error),completed,'正在保留原历史并重新打开……');return
        approve=True
        if plan['requires_confirmation']:
            records=plan['virtual_entry_mapping']
            rows=[(r['request_id'][:12],r['amount'],r['old_round'],r['new_round'],r['old_session'],r['new_session'],'旧版缺逐笔锚点' if r['legacy_missing_anchor'] else str(r['anchor_event'])) for r in records]
            approve=review_table(app,'虚拟追加归属变更确认',['追加编号','金额','原回合','重算回合','原会话','重算会话','原始锚点'],rows,'历史更正改变了回合边界。以下逐笔追加全部保留，但候选归属可能改变。旧版缺逐笔锚点的追加按原会话起点提出归属；不能确认时请选择取消。确认后才会切换数据库。')
        def commit():
            try:
                finish_edit(workspace,plan['ticket'],approve,confirm_virtual=approve and plan['requires_confirmation'])
                return reload(workspace)
            except Exception as error:return reload(workspace,str(error))
        app.submit(commit,completed,'正在校验候选库并安全切换，原库与完整备份保留……')
    app.submit(prepare,prepared,'正在完整备份并从第一口重算全部有效记录，完成前请勿关闭……')

def edit_selected(app):
    if app.busy or not app.controller:return
    rows=selected(app)
    if len(rows)!=1:app.messagebox.showinfo('修改选中口','请先在下方单击选中一口记录。');return
    row=rows[0];window=app.tk.Toplevel(app.root);window.title('修改第'+str(row['count'])+'口');window.transient(app.root)
    from edition import DIRECTION
    from result_symbols import result_symbol,actual_result,result_heading
    direction=app.tk.StringVar(value=result_symbol(row['result'],DIRECTION));stake=app.tk.StringVar(value=str(row['bet'] or 0))
    app.ttk.Label(window,text='结果 B/P').grid(row=0,column=0,padx=12,pady=8)
    app.ttk.Label(window,text=result_heading(DIRECTION)).grid(row=0,column=0,padx=12)
    app.ttk.Combobox(window,textvariable=direction,values=('B','P'),state='readonly',width=12).grid(row=0,column=1,padx=12)
    app.ttk.Label(window,text='下注金额（0仍计口）').grid(row=1,column=0,padx=12,pady=8)
    app.ttk.Entry(window,textvariable=stake,width=16).grid(row=1,column=1,padx=12)
    patch=[None]
    def accept():
        from app_controller import amount
        try:
            value=amount(stake.get() or 0)
            if value<0:raise ValueError('金额不能为负数')
        except ValueError as e:app.messagebox.showerror('请检查金额',str(e),parent=window);return
        patch[0]={'a':actual_result(direction.get(),DIRECTION),'b':value};window.destroy()
    app.ttk.Button(window,text='备份并更正',command=accept).grid(row=2,column=0,padx=12,pady=12)
    app.ttk.Button(window,text='取消',command=window.destroy).grid(row=2,column=1,pady=12)
    window.grab_set();app.root.wait_window(window)
    if patch[0] is not None:begin(app,{row['id']:patch[0]},reason='修改选中口')

def delete_rows(app,rows):
    if not rows:app.messagebox.showinfo('删除选中记录','请先选择需要删除的记录。');return
    from edition import DIRECTION
    from result_symbols import result_symbol,result_heading
    if review_table(app,'确认删除 '+str(len(rows))+' 口',['全局口数',result_heading(DIRECTION),'注额','本口盈亏'],[(r['count'],result_symbol(r['result'],DIRECTION),r['bet'],r['profit']) for r in rows],'共选中 '+str(len(rows))+' 口。删除后这些口不再计数，后续自动连续编号；原始记录可从更正前完整备份恢复。关联资金存取流水保留。'):
        begin(app,deletes=[r['id'] for r in rows],reason='删除选中记录')

def delete_selected(app):
    if not app.busy and app.controller:delete_rows(app,selected(app))

def undo_recent(app):
    if app.busy or not app.controller:return
    if not app.view['state']['S']:app.messagebox.showinfo('撤销最近N口','目前没有可撤销的正式记录。');return
    from tkinter.simpledialog import askinteger
    n=askinteger('撤销最近N口','撤销最近多少口？删除前会展示完整选择并备份。',parent=app.root,minvalue=1,maxvalue=app.view['state']['S'])
    if n is None:return
    def fetch():
        import json
        return [{'id':eid,'count':json.loads(state)['S'],'result':json.loads(payload).get('a'),'bet':json.loads(payload).get('b'),'profit':json.loads(state)['D']} for eid,payload,state in app.controller.ledger.store.db.execute('SELECT id,payload,state FROM events WHERE valid=1 ORDER BY id DESC LIMIT ?',(n,))]
    app.submit(fetch,lambda rows:delete_rows(app,rows),'正在读取最近记录供删除确认……')

def detail_history(app,kind):
    if not app.controller:return
    window=app.tk.Toplevel(app.root);window.title('历史回合' if kind=='rounds' else '虚拟利润逐笔追加历史');window.geometry('1020x600')
    columns=('W','X','Y','Z','AB','AC') if kind=='rounds' else ('request_id','round','original_round','session','amount','created_ns')
    headers=('回合号','回合真实盈亏','结束类型','历史口数','回合口数','结算资金') if kind=='rounds' else ('追加编号','当前归属回合','原始回合','会话','追加金额','登记时间')
    frame=app.ttk.Frame(window);frame.pack(fill='both',expand=True,padx=8,pady=8)
    tree=app.ttk.Treeview(frame,columns=columns,show='headings')
    for key,label in zip(columns,headers):tree.heading(key,text=label);tree.column(key,width=155,anchor='e' if key not in ('Y','request_id','created_ns') else 'w')
    tree.tag_configure('gain',foreground='#b51d36');tree.tag_configure('loss',foreground='#1767aa');tree.pack(side='left',fill='both',expand=True)
    scroll=app.ttk.Scrollbar(frame,orient='vertical',command=tree.yview);scroll.pack(side='right',fill='y');tree.configure(yscrollcommand=scroll.set)
    page=[0];page_label=app.tk.StringVar();bar=app.ttk.Frame(window,padding=8);bar.pack(fill='x')
    def load(delta=0):
        if not window.winfo_exists():return
        # 213: wait for the current save instead of silently skipping.
        if app.busy or not app.controller or app.controller.closed:
            app.root.after(150,lambda:load(delta));return
        page[0]=max(0,page[0]+delta)
        def done(rows):
            if not window.winfo_exists():return
            kept=set(tree.selection())
            tree.delete(*tree.get_children())
            if kind=='virtual':records.clear()
            for row in rows:
                if kind=='virtual':records[row['request_id']]=row
                values=[]
                for key in columns:
                    value=row[key]
                    if key in ('X','AC','amount'):value=whole(value)
                    if key=='created_ns':value=datetime.fromtimestamp(value/1000000000).strftime('%Y-%m-%d %H:%M:%S')
                    values.append(value)
                profit=Decimal(str(row['X'])) if kind=='rounds' else Decimal(str(row['amount']))
                tree.insert('','end',iid=row['request_id'] if kind=='virtual' else None,values=values,tags=('gain' if profit>=0 else 'loss',))
            again=[iid for iid in tree.get_children() if iid in kept]
            if again:tree.selection_set(again)
            page_label.set('第'+str(page[0]+1)+'页　每页200条　可持续查询全部历史')
        app.submit(lambda:app.controller.round_rows(200,page[0]*200) if kind=='rounds' else app.controller.virtual.rows(200,page[0]*200),done,'正在查询完整历史明细……')
    app.ttk.Button(bar,text='上一页',command=lambda:load(-1)).pack(side='left');app.ttk.Button(bar,text='下一页',command=lambda:load(1)).pack(side='left',padx=6);app.ttk.Label(bar,textvariable=page_label).pack(side='left',padx=10)
    if kind=='virtual':
        # Stable request IDs identify entries across pages, edit and deletion.
        tree.configure(selectmode='extended')
        records={}
        def virtual_selection():
            return [records[rid] for rid in tree.selection() if rid in records]
        def finished(view):
            app.render(view)
            if window.winfo_exists():window.after(120,lambda:load(0))
        def edit_virtual():
            chosen=virtual_selection()
            if len(chosen)!=1:app.messagebox.showinfo('修改虚拟追加','先选中一笔虚拟利润记录。',parent=window);return
            row=chosen[0]
            from tkinter.simpledialog import askstring
            new=askstring('修改本笔虚拟追加','原金额 '+whole(row['amount'])+' 元；输入新金额（删除请用删除按钮）：',initialvalue=str(row['amount']),parent=window)
            if new is None:return
            from app_controller import amount
            try:
                value=amount(new,positive=True)
            except ValueError as exc:app.messagebox.showerror('金额有误',str(exc),parent=window);return
            if not app.messagebox.askyesno('确认修改单笔虚拟追加','将所选 '+str(row['request_id'])[:12]+'… 从 '+whole(row['amount'])+' 元改为 '+whole(value)+' 元；将先备份并重新计算全部做盘数据。真实下注不变。确认？',parent=window):return
            app.submit(lambda:app.controller.revise_virtual(row['request_id'],value),finished,'正在备份并更新单笔虚拟追加……')
        def delete_virtual():
            chosen=virtual_selection()
            if not chosen:app.messagebox.showinfo('删除虚拟追加','请先选中一笔或多笔虚拟追加记录。',parent=window);return
            total=sum((Decimal(str(row['amount'])) for row in chosen),Decimal(0))
            preview='、'.join(whole(row['amount'])+'元' for row in chosen[:5])
            if not app.messagebox.askyesno('删除虚拟追加确认','将撤销所选'+str(len(chosen))+'笔虚拟追加（'+preview+'），共'+str(total)+'元。先备份；实际账户与真实下注不变，做盘参考自动重算。确认删除？',parent=window):return
            app.submit(lambda:app.controller.remove_virtual_entries([row['request_id'] for row in chosen]),finished,'正在备份并删除所选虚拟追加……')
        def add_virtual():
            if app.busy:return
            from tkinter.simpledialog import askstring
            raw=askstring('新增一笔手动虚拟追加','仅增加本回合手动追加；自动预增规则和真实账户不变：',parent=window)
            if raw is None:return
            from app_controller import amount
            try:stake=amount(raw,positive=True)
            except ValueError as exc:
                app.messagebox.showerror('金额错误',str(exc),parent=window);return
            app.submit(lambda:app.controller.append_virtual(stake),finished,'正在登记新一笔手动虚拟追加……')
        app.ttk.Button(bar,text='新增一笔追加',command=add_virtual).pack(side='right',padx=4)
        app.ttk.Button(bar,text='修改选中追加',command=edit_virtual).pack(side='right',padx=4)
        app.ttk.Button(bar,text='删除选中追加',command=delete_virtual).pack(side='right',padx=4)
        app.ttk.Button(bar,text='修改手动总额',command=app.edit_virtual_total).pack(side='right',padx=4)
    # 213: refresh the open page after every saved hand or money change.
    app.summary_windows=getattr(app,'summary_windows',[])+[(window,lambda:load(0))]
    load()


def summary_window(app):
    if not app.controller or app.busy:return
    window=app.tk.Toplevel(app.root);window.title('长期总览与回合盈亏总览');window.geometry('820x660')
    tree=app.ttk.Treeview(window,columns=('label','value'),show='headings',height=22)
    tree.heading('label',text='统计项目（与主版辅助统计核对）');tree.heading('value',text='当前值')
    tree.column('label',width=430,anchor='w');tree.column('value',width=300,anchor='e');tree.pack(side='left',fill='both',expand=True,padx=8,pady=8)
    bar=app.ttk.Scrollbar(window,orient='vertical',command=tree.yview);bar.pack(side='left',fill='y');tree.configure(yscrollcommand=bar.set)
    labels=[('history_count','历史有效口数'),('banker','历史庄B口数'),('player','历史闲P口数'),('banker_rate','庄百分比'),('player_rate','闲百分比'),('history_diff','历史庄闲差'),('lead','谁领先'),('lead_count','领先口数'),('zero_returns','历史回归零轴次数'),('manual_diff','当前手动区间差'),('round_count','当前回合口数'),('next_round','当前或下一回合号'),('round_profit','本回合真实下注盈亏'),('history_profit','历史所有真实下注盈亏'),('initial','初始账户资产'),('funds','赌场真实账户资产（含存取）'),('round_capital','当前回合本金（真实资金结转）'),('cash_total','累计追加/取出真实资金'),('settled_rounds','历史已结算回合数'),('last_profit','最近已结束回合盈亏'),('last_funds','最后一局结算后资金')]
    money={'round_profit','history_profit','initial','funds','round_capital','cash_total','last_profit','last_funds'}
    def load():
        if not window.winfo_exists():return
        if app.busy or not app.controller or app.controller.closed:app.root.after(150,load);return
        def done(data):
            if not window.winfo_exists():return
            tree.delete(*tree.get_children())
            for key,label in labels:
                value=data[key]
                if key.endswith('_rate'):value=whole(Decimal(value)*100)+'%'
                elif key in money:value=whole(value)
                tree.insert('','end',iid=key,values=(label,value))
        app.submit(app.controller.overview,done,'正在核对全部历史、归零次数和真实资金统计……')
    app.summary_windows=getattr(app,'summary_windows',[])+[(window,load)]
    load()
