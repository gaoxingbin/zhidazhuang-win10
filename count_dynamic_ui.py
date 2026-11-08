"""Dynamic mode and full tier distribution behind the dashboard triangle."""
from core.count_dynamic import quotes, selected_view

class DynamicPanel:
    def __init__(self, owner, parent):
        self.owner=owner;self.app=a=owner.app;self.data=None
        self.mode=a.tk.StringVar(value='count');self.rate=a.tk.IntVar(value=80);self.amount=a.tk.IntVar(value=0)
        self.window=a.tk.Toplevel(a.root);self.window.title('动态下注');self.window.withdraw()
        self.window.protocol('WM_DELETE_WINDOW',self.toggle)
        self.frame=a.ttk.Frame(self.window,padding=8);self.frame.pack(fill='both',expand=True)
        bar=a.ttk.Frame(self.frame);bar.pack(anchor='w')
        for key,label in (('amount','资金动态'),('count','注码动态')):
            a.ttk.Radiobutton(bar,text=label,variable=self.mode,value=key,command=self.select).pack(side='left')
        self.heading=a.tk.StringVar();a.ttk.Label(self.frame,textvariable=self.heading).pack(anchor='w',pady=5)
        self.count_frame=a.ttk.Frame(self.frame);self.amount_frame=a.ttk.Frame(self.frame)
        self.values={};self.amount_values=[]
        for i,rate in enumerate((90,80,70,60,50,40)):
            row=a.ttk.Frame(self.count_frame);row.grid(row=i//2,column=i%2,sticky='w',padx=(0,8))
            a.ttk.Radiobutton(row,text=str(rate)+'%',variable=self.rate,value=rate,command=self.select_count).pack(side='left')
            value=a.tk.StringVar(value='—');self.values[rate]=value;a.ttk.Label(row,textvariable=value).pack(side='left')
        for i in range(13):
            value=a.tk.StringVar(value='—');self.amount_values.append(value)
            a.ttk.Radiobutton(self.amount_frame,textvariable=value,variable=self.amount,value=i,command=self.select_amount).grid(row=i//2,column=i%2,sticky='w',padx=(0,8))
        self.note=a.tk.StringVar();a.ttk.Label(self.frame,textvariable=self.note).pack(anchor='w',pady=5)
        a.ttk.Button(self.frame,text='关闭',command=self.toggle).pack(anchor='e')
        self.open=False;self.count_open=False;self.amount_open=False
        self.count_window=self.amount_window=self.window
        self.show_mode()

    def show_mode(self):
        self.count_frame.pack_forget();self.amount_frame.pack_forget()
        frame=self.count_frame if self.mode.get()=='count' else self.amount_frame
        frame.pack(anchor='w',before=self.frame.winfo_children()[-2])
        self.heading.set('注码动态分布 · 六档' if self.mode.get()=='count' else '资金动态分布 · 十三档')
        self.count_open=self.open and self.mode.get()=='count';self.amount_open=self.open and self.mode.get()=='amount'
    def toggle(self):
        self.open=not self.open;self.show_mode()
        if self.open:self.window.deiconify();self.window.lift()
        else:self.window.withdraw()
    def toggle_count(self):
        if self.open and self.mode.get()=='count':self.toggle()
        else:self.mode.set('count');self.open=False;self.toggle()
    def toggle_amount(self):
        if self.open and self.mode.get()=='amount':self.toggle()
        else:self.mode.set('amount');self.open=False;self.toggle()
    def select_count(self):self.mode.set('count');self.select()
    def select_amount(self):self.mode.set('amount');self.select()
    def select(self):
        self.show_mode()
        if self.data:self.refresh(self.data)
        self.owner.save_setting('dynamic.choice',self.mode.get()+':'+str(self.rate.get())+':'+str(self.amount.get()))
    def render(self,data):
        choice=data.get('settings',{}).get('dynamic.choice','count:80:0').split(':')
        self.mode.set(choice[0]);self.rate.set(int(choice[1]));self.amount.set(int(choice[2]));self.show_mode();self.refresh(data['current'])
    def refresh(self,current,need=None,amounts=None):
        self.data=current;rows=current.get('count_dynamic',[])
        if need is not None:
            edges={r['rate']:r['boundary'] for r in rows if r['boundary'] is not None}
            from edition import DIRECTION
            rows=quotes(max(0,-current['diff']),need,edges,DIRECTION)
        for row in rows:self.values[row['rate']].set(row['stake'] or '—')
        amounts=current['dynamic'] if amounts is None else amounts
        for i,var in enumerate(self.amount_values):var.set('×'+format((13+i)/10,'.1f')+'：'+(str(amounts[i]) if i<len(amounts) else '—'))
        if self.mode.get()=='count':
            row=next((r for r in rows if r['rate']==self.rate.get()),None)
            self.note.set(('边界 '+str(row['boundary'])+'口｜剩余 '+str(row['remaining'])+'口｜'+row['status']) if row and row['boundary'] is not None else '下风20口完成布局后启用')
        else:self.note.set('主界面固定显示1.3、1.4、1.5档金额；所选档位联动可动用注数')
        selected=selected_view(rows,amounts,self.mode.get()+':'+str(self.rate.get())+':'+str(self.amount.get()),current.get('reserve',{}).get('remaining'))
        text=' / '.join(str(v) if v is not None else '—' for v in selected['visible']);self.selected=selected
        self.app.sides['current']['interval'].set(text);self.owner.dynamic.set(text)
        self.app.dynamic_mode_label.set('注码动态：' if self.mode.get()=='count' else '资金动态：')
        self.app.reserve_text.set((str(selected['capacity']) if selected['capacity'] is not None else '—')+'注')
