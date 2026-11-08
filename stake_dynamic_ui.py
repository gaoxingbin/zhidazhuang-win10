"""Six compact quotes; a black triangle opens both dynamic modes."""
STATUS = {'layout': '待20口', 'recovered': '已追回', 'boundary': '到界待处理'}


class StakeDynamicUI:
    def __init__(self, app, parent, quotes_parent):
        self.app=app;self.window=None;self.rows=[];self.money=[]
        self.frame=app.ttk.Frame(quotes_parent)
        self.frame.pack(side='bottom',fill='x')
        self.values=[]
        for i,rate in enumerate((90,80,70,60,50,40)):
            var=app.tk.StringVar(value=f'{rate}% —');self.values.append(var)
            app.tk.Label(self.frame,textvariable=var,font=app.ui_fonts['asset_value'],anchor='w',bd=0,padx=0,pady=0,highlightthickness=0).grid(row=i//2,column=i%2,sticky='w',padx=(0,3))
        self.button=app.tk.Button(parent,text='▸',fg='black',bd=0,padx=2,pady=0,command=self.toggle)
        self.button.grid(row=3,column=3,sticky='w')

    def refresh(self,data,need=None,money=None):
        current=data['current'];self.rows=[dict(row) for row in current['stake_dynamic']]
        self.money=list(current['dynamic'] if money is None else money)
        if need is not None:
            from core.stake_recovery import Recovery
            tracker=Recovery({row['rate']:row['boundary'] for row in self.rows if row['boundary'] is not None},self.rows[0]['origin'])
            self.rows=tracker.rows(max(0,-current['diff']),need)
        for var,row in zip(self.values,self.rows):
            var.set(f"{row['rate']}% {row['stake'] or ('—' if row['state']=='layout' else '已平' if row['state']=='recovered' else '到界')}")
        if self.window and self.window.winfo_exists():
            for tree in (self.code_tree,self.money_tree):tree.delete(*tree.get_children())
            for row in self.rows:
                self.code_tree.insert('','end',values=(f"{row['rate']}%",row['boundary'] if row['boundary'] is not None else '—',row['remaining'] if row['remaining'] is not None else '—',row['stake'] or STATUS[row['state']]))
            for i,stake in enumerate(self.money,13):self.money_tree.insert('','end',values=(f'{i/10:.1f}倍',stake))
            self.need.set('当前待追回：'+(str(need) if need is not None else current['average_need'])+'元')

    def toggle(self):
        if self.window and self.window.winfo_exists():
            self.window.destroy();self.window=None;self.button.configure(text='▸');return
        a=self.app;w=a.tk.Toplevel(a.root);self.window=w
        w.title('动态下注 · 注码动态 / 金额动态');w.geometry('490x470');w.minsize(410,400)
        self.button.configure(text='▾');w.protocol('WM_DELETE_WINDOW',self.toggle)
        tabs=a.ttk.Notebook(w);tabs.pack(fill='both',expand=True,padx=8,pady=8);self.tabs=tabs
        code,money=a.ttk.Frame(tabs),a.ttk.Frame(tabs)
        tabs.add(code,text='注码动态（6档）');tabs.add(money,text='金额动态（13档）')
        self.need=a.tk.StringVar();a.ttk.Label(code,textvariable=self.need).pack(anchor='w',pady=5)
        a.ttk.Label(code,text='赢钱沿用边界；输钱按最新下风重算边界。\n比例指下风回归比例。金额已计入下一口庄赢5%抽水。',wraplength=450).pack(anchor='w',pady=5)
        self.code_tree=a.ttk.Treeview(code,columns=('rate','boundary','remaining','stake'),show='headings',height=6)
        for key,title in [('rate','回归比例'),('boundary','保留边界'),('remaining','剩余口数'),('stake','押庄金额')]:
            self.code_tree.heading(key,text=title);self.code_tree.column(key,width=105,minwidth=70,anchor='center')
        self.code_tree.pack(fill='x',pady=6)
        a.ttk.Label(code,text='下注额＝当前待追回金额÷剩余口数÷0.95，向上取到分。\n沿用实际账目更新；达到边界仍有待追回金额时显示待处理。',wraplength=450).pack(anchor='w',pady=5)
        self.money_tree=a.ttk.Treeview(money,columns=('rate','stake'),show='headings',height=13)
        for key,title in [('rate','原金额倍率'),('stake','原金额动态提示')]:
            self.money_tree.heading(key,text=title);self.money_tree.column(key,width=205,anchor='center')
        self.money_tree.pack(fill='both',expand=True)
        if hasattr(a,'modification_ui') and a.modification_ui.data:self.refresh(a.modification_ui.data)
