"""Compact selectable count and amount dynamic suggestions; never records a bet."""
from core.count_dynamic import quotes

class DynamicPanel:
    def __init__(self, owner, parent):
        self.owner=owner;self.app=a=owner.app;self.data=None
        self.mode=a.tk.StringVar(value='count');self.rate=a.tk.IntVar(value=80)
        self.amount=a.tk.IntVar(value=0)
        self.frame=a.ttk.Frame(parent);self.frame.grid(row=4,column=0,columnspan=4,sticky='ew')
        bar=a.ttk.Frame(self.frame);bar.pack(anchor='w')
        self.count_open=True;self.amount_open=False
        self.count_arrow=a.ttk.Button(bar,text='▾',style='Fold.TButton',width=1,command=self.toggle_count);self.count_arrow.pack(side='left')
        a.ttk.Radiobutton(bar,text='注码动态',variable=self.mode,value='count',command=self.select).pack(side='left')
        self.amount_arrow=a.ttk.Button(bar,text='▸',style='Fold.TButton',width=1,command=self.toggle_amount);self.amount_arrow.pack(side='left')
        a.ttk.Radiobutton(bar,text='金额动态',variable=self.mode,value='amount',command=self.select).pack(side='left')
        self.count_frame=a.ttk.Frame(self.frame);self.count_frame.pack(anchor='w')
        self.values={}
        for i,rate in enumerate((90,80,70,60,50,40)):
            row=a.ttk.Frame(self.count_frame);row.grid(row=i//3,column=i%3,sticky='w',padx=(0,5))
            a.ttk.Radiobutton(row,text=str(rate)+'%',variable=self.rate,value=rate,command=self.select_count).pack(side='left')
            value=a.tk.StringVar(value='—');self.values[rate]=value
            a.ttk.Label(row,textvariable=value).pack(side='left')
        self.amount_frame=a.ttk.Frame(self.frame);self.amount_values=[]
        for i in range(13):
            value=a.tk.StringVar(value='—');self.amount_values.append(value)
            a.ttk.Radiobutton(self.amount_frame,textvariable=value,variable=self.amount,value=i,command=self.select_amount).grid(row=i//3,column=i%3,sticky='w',padx=(0,6))
        self.note=a.tk.StringVar();a.ttk.Label(self.frame,textvariable=self.note).pack(anchor='w')

    def toggle_count(self):
        self.count_open=not self.count_open
        if self.count_open:self.count_frame.pack(after=self.frame.winfo_children()[0],anchor='w')
        else:self.count_frame.pack_forget()
        self.count_arrow.configure(text='▾' if self.count_open else '▸')
    def toggle_amount(self):
        self.amount_open=not self.amount_open
        if self.amount_open:self.amount_frame.pack(before=self.frame.winfo_children()[-1],anchor='w')
        else:self.amount_frame.pack_forget()
        self.amount_arrow.configure(text='▾' if self.amount_open else '▸')
    def select_count(self):self.mode.set('count');self.select()
    def select_amount(self):self.mode.set('amount');self.select()
    def select(self):
        if self.data:self.refresh(self.data)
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
        for row in rows:self.values[row['rate']].set(row['stake'] or '—')
        amounts=current['dynamic'] if amounts is None else amounts
        for i,var in enumerate(self.amount_values):var.set('×'+format((13+i)/10,'.1f')+'：'+(str(amounts[i]) if i<len(amounts) else '—'))
        if self.mode.get()=='count':
            row=next((r for r in rows if r['rate']==self.rate.get()),None)
            text=(str(self.rate.get())+'%：'+(row['stake'] or '—')) if row else '—'
            self.note.set(('边界 '+str(row['boundary'])+'口｜剩余 '+str(row['remaining'])+'口｜'+row['status']) if row and row['boundary'] is not None else '下风20口完成布局后启用')
        else:
            text='×'+format((13+self.amount.get())/10,'.1f')+'：'+(str(amounts[self.amount.get()]) if len(amounts)>self.amount.get() else '—')
            self.note.set('金额动态：保留原十三档计算')
        self.app.sides['current']['interval'].set(text);self.owner.dynamic.set(text)
