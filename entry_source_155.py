"""Independent basis selector for the existing eighteen linked entry stakes."""
import json
import os
from pathlib import Path
from core.count_dynamic import selected_view
from display_rounding import whole

FILE='entry_source_155.json'
SOURCES=('average','amount','count')
NAMES={'average':'平均负','amount':'资金动态','count':'注码动态'}


def validate(source):
    if source not in SOURCES:raise ValueError('请选择平均负、资金动态或注码动态')
    return source


def load(directory):
    try:return validate(json.loads((Path(directory)/FILE).read_text(encoding='utf-8'))['source'])
    except (OSError,ValueError,TypeError,KeyError):return 'average'


def save(directory,source):
    source=validate(source)
    path=Path(directory)/FILE;path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix('.tmp')
    with tmp.open('w',encoding='utf-8') as f:
        json.dump({'source':source},f);f.flush();os.fsync(f.fileno())
    os.replace(tmp,path)
    return source


def dynamic_values(rows,amounts,rate=80,index=0):
    """Use exactly the two independently selected tiers shown by DynamicPanel."""
    out={}
    for mode in ('count','amount'):
        try:
            value=selected_view(rows,amounts,'{}:{}:{}'.format(mode,rate,index))['stake']
            out[mode]=whole(value) if value is not None else '—'
        except (ValueError,TypeError,IndexError,ArithmeticError):out[mode]='—'
    return out


class SourcePanel:
    def __init__(self,ui,parent):
        self.ui=ui;tk,ttk=ui.app.tk,ui.app.ttk
        self.frame=ttk.LabelFrame(parent,text='联动来源（单选）',padding=(10,8))
        self.frame.grid(row=0,column=2,rowspan=8,sticky='nw',padx=20)
        self.choice=tk.StringVar(parent,value=ui.ratio_source)
        self.quotes={};self.radios={}
        for row,source in enumerate(SOURCES):
            radio=ttk.Radiobutton(self.frame,text=NAMES[source],variable=self.choice,
                                  value=source,command=self.changed)
            radio.grid(row=row,column=0,sticky='w',pady=5)
            var=tk.StringVar(parent,value='—');self.quotes[source]=var;self.radios[source]=radio
            tk.Label(self.frame,textvariable=var,bg='white',anchor='e',width=13,
                     font=('Microsoft YaHei',11,'bold'),relief='solid',bd=1,padx=5).grid(
                         row=row,column=1,padx=10,sticky='ew',pady=5)
            if source!='average':
                ttk.Button(self.frame,text='选档',width=5,
                           command=lambda mode=source:self.open_tier(mode)).grid(row=row,column=2)
        ttk.Label(self.frame,text='动态金额取各自已选中的档位；选档后按左侧比例联动。',
                  wraplength=360).grid(row=3,column=0,columnspan=3,sticky='w',pady=(6,0))
        from edition import DIRECTION
        if DIRECTION=='B':
            # 241: 资金动态、注码动态只作观察，不能再选为联动来源。
            self.frame.configure(text='联动来源（241起固定为注码组合）')
            for radio in self.radios.values():radio.state(['disabled'])
        self.refresh()

    def changed(self):self.ui.set_link_source(self.choice.get())

    def open_tier(self,mode):
        from edition import DIRECTION
        if DIRECTION!='B' and not self.ui.set_link_source(mode):return   # 241: 只打庄只打开查看，不改联动来源
        panel=getattr(getattr(self.ui.app,'modification_ui',None),'dynamic_panel',None)
        if panel is None:return
        opened=getattr(panel,'count_open' if mode=='count' else 'amount_open')
        if not opened:
            (panel.toggle_count if mode=='count' else panel.toggle_amount)()
        else:
            (panel.count_window if mode=='count' else panel.amount_window).lift()

    def refresh(self):
        self.choice.set(self.ui.ratio_source)
        for source,var in self.quotes.items():
            value=self.ui.ratio_average if source=='average' else self.ui.ratio_sources.get(source,'—')
            from entry_ratio_154 import round_linked
            var.set(round_linked(value) or '—')
