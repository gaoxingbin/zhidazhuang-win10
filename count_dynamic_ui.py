"""Compact selectable count and amount dynamic suggestions; never records a bet."""
from core.count_dynamic import quotes, selected_view
from display_rounding import whole

class DynamicPanel:
    def __init__(self, owner, parent):
        self.owner=owner;self.app=a=owner.app;self.data=None
        self.mode=a.tk.StringVar(value='count');self.rate=a.tk.IntVar(value=80)
        self.amount=a.tk.IntVar(value=0)
        self.frame=a.ttk.Frame(parent);self.frame.grid(row=1,column=2,columnspan=2,sticky='w')
        bar=a.ttk.Frame(self.frame);bar.pack(anchor='w')
        self.count_open=False;self.amount_open=False
        self.count_arrow=a.ttk.Button(bar,text='▸',style='Fold.TButton',width=1,command=self.toggle_count);self.count_arrow.pack(side='left')
        a.ttk.Radiobutton(bar,text='注码动态',variable=self.mode,value='count',command=self.select).pack(side='left')
        self.amount_arrow=a.ttk.Button(bar,text='▸',style='Fold.TButton',width=1,command=self.toggle_amount);self.amount_arrow.pack(side='left')
        a.ttk.Radiobutton(bar,text='资金动态',variable=self.mode,value='amount',command=self.select).pack(side='left')
        self.count_window=a.tk.Toplevel(a.root);self.count_window.title('注码动态 · 六档');self.count_window.withdraw()
        self.count_window.protocol('WM_DELETE_WINDOW',self.toggle_count)
        self.count_frame=a.ttk.Frame(self.count_window,padding=6);self.count_frame.pack(anchor='w')
        self.values={}
        for i,rate in enumerate((90,80,70,60,50,40)):
            row=a.ttk.Frame(self.count_frame);row.grid(row=i//2,column=i%2,sticky='w',padx=(0,5))
            a.ttk.Radiobutton(row,text=str(rate)+'%',variable=self.rate,value=rate,command=self.select_count).pack(side='left')
            value=a.tk.StringVar(value='—');self.values[rate]=value
            a.ttk.Label(row,textvariable=value).pack(side='left')
        self.amount_window=a.tk.Toplevel(a.root);self.amount_window.title('资金动态 · 十三档');self.amount_window.withdraw()
        self.amount_window.protocol('WM_DELETE_WINDOW',self.toggle_amount)
        self.amount_frame=a.ttk.Frame(self.amount_window,padding=6);self.amount_frame.pack(anchor='w');self.amount_values=[]
        for i in range(13):
            value=a.tk.StringVar(value='—');self.amount_values.append(value)
            a.ttk.Radiobutton(self.amount_frame,textvariable=value,variable=self.amount,value=i,command=self.select_amount).grid(row=i//2,column=i%2,sticky='w',padx=(0,6))
        self.note=a.tk.StringVar();a.ttk.Label(self.count_window,textvariable=self.note).pack(anchor='w',padx=6,pady=4)

    def toggle_count(self):
        self.count_open=not self.count_open
        if self.count_open:self.count_window.deiconify();self.count_window.lift()
        else:self.count_window.withdraw()
        self.count_arrow.configure(text='▾' if self.count_open else '▸')
    def toggle_amount(self):
        self.amount_open=not self.amount_open
        if self.amount_open:self.amount_window.deiconify();self.amount_window.lift()
        else:self.amount_window.withdraw()
        self.amount_arrow.configure(text='▾' if self.amount_open else '▸')
    def select_count(self):self.mode.set('count');self.select()
    def select_amount(self):self.mode.set('amount');self.select()
    def select(self,sync_link=True):
        if self.data:self.refresh(self.data)
        if hasattr(self.owner,'live'):self.owner.live()
        linked=getattr(self.app,'six_model_ui',None)
        if sync_link and linked and hasattr(linked,'set_link_source'):
            linked.set_link_source(self.mode.get(),sync_dynamic=False)
        self.owner.save_setting('dynamic.choice',self.mode.get()+':'+str(self.rate.get())+':'+str(self.amount.get()))
    def render(self,data):
        choice=data.get('settings',{}).get('dynamic.choice','count:80:0').split(':')
        self.mode.set(choice[0]);self.rate.set(int(choice[1]));self.amount.set(int(choice[2]))
        self.refresh(data['current'])
    def refresh(self,current,need=None,amounts=None):
        self.data=current
        rows=current.get('count_dynamic',[])
        if need is not None:
            edges={r['rate']:r['boundary'] for r in rows if r['boundary'] is not None}
            from edition import DIRECTION
            rows=quotes(max(0,-current['diff']),need,edges,DIRECTION)
        for row in rows:self.values[row['rate']].set(whole(row['stake']) if row['stake'] else '—')
        amounts=current['dynamic'] if amounts is None else amounts
        for i,var in enumerate(self.amount_values):var.set('×'+format((13+i)/10,'.1f')+'：'+(whole(amounts[i]) if i<len(amounts) else '—'))
        if self.mode.get()=='count':
            row=next((r for r in rows if r['rate']==self.rate.get()),None)
            text='—'
            self.note.set(('边界 '+str(row['boundary'])+'口｜剩余 '+str(row['remaining'])+'口｜'+row['status']) if row and row['boundary'] is not None else '下风20口完成布局后启用')
        else:
            text='×'+format((13+self.amount.get())/10,'.1f')+'：'+(whole(amounts[self.amount.get()]) if len(amounts)>self.amount.get() else '—')
            self.note.set('资金动态：保留原十三档计算')
        selected=selected_view(rows,amounts,self.mode.get()+':'+str(self.rate.get())+':'+str(self.amount.get()),current.get('reserve',{}).get('remaining'))
        text=' / '.join(whole(v) if v is not None else '—' for v in selected['visible'])
        self.selected=selected
        self.app.dynamic_mode_label.set('注码动态：' if self.mode.get()=='count' else '资金动态：')
        self.app.sides['current']['interval'].set(text);self.owner.dynamic.set(text)
        capacity=current.get('reserve',{}).get('capacity')
        self.app.reserve_text.set((str(capacity) if capacity is not None else '—')+'注')
        linked=getattr(self.app,'six_model_ui',None)
        if linked and hasattr(linked,'set_dynamic_sources'):
            from entry_source_155 import dynamic_values
            linked.set_dynamic_sources(dynamic_values(rows,amounts,self.rate.get(),self.amount.get()))

