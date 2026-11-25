"""Shared presentation of B148 asset statistics; no state writes."""
from core.asset_stats_148 import FIELDS, display

def color(text):
    if text=='胜溢出':return '#b71932'
    if text=='负溢出' or text.startswith('-'):return '#1767aa'
    return '#222222'

class AssetStatsPanel:
    def __init__(self,app,parent,keys=None,*,outcome_counts=False):
        self.outcome_counts=outcome_counts
        self.frame=app.ttk.Frame(parent)
        self.fields={}
        self.labels={}
        for i,(label,key) in enumerate((f for f in FIELDS if keys is None or f[1] in keys)):
            var=app.tk.StringVar(value='—')
            self.fields[key]=var
            if outcome_counts and key=='average':
                label='平均盈亏'
            app.ttk.Label(self.frame,text=label).grid(row=i,column=0,sticky='w',padx=(0,16),pady=1)
            value=app.ttk.Label(self.frame,textvariable=var,font=app.ui_fonts['core_value'])
            value.grid(row=i,column=1,sticky='e',pady=1)
            self.labels[key]=value
        self.frame.columnconfigure(1,weight=1)

    def render(self,view):
        if not view:return
        values=display(view,outcome_counts=self.outcome_counts)
        for key,var in self.fields.items():
            value=values[key]
            var.set(value)
            fg=color(value)
            if self.outcome_counts and key in ('net_hands','net','average'):
                try:
                    from decimal import Decimal
                    if Decimal(value)>0:
                        fg='#b71932'
                except ArithmeticError:
                    pass
            self.labels[key].configure(foreground=fg)
