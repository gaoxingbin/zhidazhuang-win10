"""One-window, always-visible presentation of modification-one requirements 1–25.

Only renders the existing accounting projection and calls existing controller
actions. Never changes funds, recording rules, or stored historical boundaries.
"""
from decimal import Decimal
from tkinter import messagebox, simpledialog
from core.modification_one import DEFAULT_DISCIPLINE
from core.downwind_recovery import rate_value
from edition import NAME, DIRECTION
from display_rounding import whole, whole_text

SECTIONS=[
 ('预盈输入与下风虚增','保留原1000元方案。预盈2000元时，虚拟追加合计2100元（预留5%）；前5/10/15口按原比例增加20/40/140元，扣除前三档200元，剩余1900元全部归第20口。'),
 ('资金动态13档与手动注码区间4档','加权平均负＝（账户真实亏损＋手动做盘虚拟追加＋预盈分档自动追加）÷下风口数；13档为加权平均负×1.3至×2.5；4档区间独立手动设置。'),
 ('庄闲回归历史记录','零轴起止，记录每回合峰值及从峰值到零轴的有效口数。'),
 ('历史排序与真实资金','历史峰值从大到小排列；最大动用资产只算真实净亏损。'),
 ('加权平均负与预盈分布','下风大于0且待回收为正时计算加权平均负；四个虚增节点独立列出。'),
 ('保留原功能与记录更正','保留原版操作按钮。修改或撤销有效牌面后应重算相应资金和统计。'),
 ('电脑版和安装包命名','展示当前实际版本名称；原需求名与现有发布名不一致的部分不伪称已一致。'),
 ('主界面与更多功能','主界面可切换注码动态六档与资金动态十三档；这里保留原十三档和全部25项。'),
 ('手机版同步修改','本窗口是Windows候选；手机版Sites上线和触控验收仍需要单独核对。'),
 ('当前回合与历史回合同规则','公式、精度与统计口径一致；各自以所属记录重新计算。'),
 ('当前与历史独立计算系统','当前和历史各自独立维护预盈、虚增、资金与统计，不混用账本。'),
 ('历史庄闲回归曲线明细','每次峰值记录单独显示到峰值、到归零及总有效口数。'),
 ('本回合最大动用资产曲线','按资金回合发生顺序绘制真实最高动用资金，每回合一个数据点。'),
 ('资金回合结束条件','资金回合按实际净赢抵偿真实亏损和虚增后归零/跨零结束；不以庄闲打平结束。'),
 ('最大动用资产统一口径','数字、历史及曲线统一按资金回合计算，绝不把虚拟盈利算入真实动用。'),
 ('时薪统计、分段与曲线','每小时口数改变时新开统计段；各段时间分别折算后汇总。'),
 ('真实净盈利时薪口径','使用全部实际赢输相抵的净盈利和全部有效口数；非正净盈利不显示正时薪。'),
 ('资金动态完整显示','13档四舍五入为整数，保留完整金额，不凑5/10倍数或截断。'),
 ('选中逐口区间统计','可输入任意有效起口、末口，查询区间净输赢与平均。'),
 ('区间只算真实资金','自动虚增、手动虚拟追加和做盘虚拟利润一律不计入区间。'),
 ('定盘令可编辑与保存','金色定盘令条文可以修改保存，不会改变任何资金和计算规则。'),
 ('定盘令全金色严格对称','主界面三角、软件名称、定盘令共用中心线；物理屏幕仍需验收。'),
 ('只打庄与只打闲独立版本','只打庄B、只打闲P分别结算、分别保存记录，不能混用。'),
 ('手动回合口数及时间','有效口数实时换算为小时分钟；用户手动结束并保留历史。'),
 ('下风总口数回归50%与100%','一个回合一组；每个项目单独一行。50%不结束，100%归零才结束。'),
]

class All25Panel:
    def __init__(self,owner,parent):
        self.owner=owner;self.app=owner.app
        self.ttk=self.app.ttk;self.tk=self.app.tk
        ttk=self.ttk;tk=self.tk
        self.data=None;self.cards=[];self.fields=[];self.page=0
        self.side=tk.StringVar(value='current')
        self.sort=tk.StringVar(value='latest')
        self.goal=tk.StringVar(value='1000')
        self.rate=tk.StringVar(value='100')
        self.range_start=tk.StringVar(value='1')
        self.range_end=tk.StringVar(value='1')
        self.wage_rate=tk.StringVar(value='')
        self.info={}
        top=ttk.Frame(parent);top.pack(fill='x',pady=(14,6))
        ttk.Separator(top).pack(fill='x')
        ttk.Label(top,text='修改一：全部25条（同一窗口）',font=('Microsoft YaHei',13,'bold')).pack(anchor='w',pady=(8,2))
        ttk.Label(top,text='按编号逐项排列，无第二层隐藏窗口；向下滚动查看，每项数据独占一行。').pack(anchor='w')
        row=ttk.Frame(parent);row.pack(fill='x',pady=4)
        ttk.Label(row,text='数据系统：').pack(side='left')
        selector=ttk.Combobox(row,textvariable=self.side,values=('current','history'),state='readonly',width=12)
        selector.pack(side='left')
        selector.bind('<<ComboboxSelected>>',lambda e:self.render(self.data))
        ttk.Label(row,text='current＝当前　history＝历史（切换不改账）').pack(side='left',padx=8)
        for index,(title,description) in enumerate(SECTIONS,1):
            f=ttk.LabelFrame(parent,text=f'{index:02d}. {title}',padding=8)
            f.pack(fill='x',padx=3,pady=5)
            ttk.Label(f,text=description,wraplength=660,justify='left',foreground='#585858').pack(anchor='w',fill='x',pady=(0,5))
            v=tk.StringVar(value='正在读取本地账本…')
            ttk.Label(f,textvariable=v,justify='left',wraplength=660,anchor='w').pack(anchor='w',fill='x')
            self.info[index]=v;self.cards.append(f)
            if index==1:
                line=ttk.Frame(f);line.pack(anchor='w',pady=4)
                ttk.Label(line,text='修改所选系统预盈：').pack(side='left')
                ttk.Entry(line,textvariable=self.goal,width=12).pack(side='left',padx=4)
                ttk.Button(line,text='保存',command=self.save_goal).pack(side='left')
            if index in (12,13,16):
                chart=tk.Canvas(f,height=120,bg='white',highlightthickness=1,highlightbackground='#bbbbbb')
                chart.pack(fill='x',pady=(4,5))
                self.fields.append((index,chart))
            if index==16:
                line=ttk.Frame(f);line.pack(anchor='w',pady=4)
                ttk.Label(line,text='修改每小时口数：').pack(side='left')
                ttk.Entry(line,textvariable=self.wage_rate,width=10).pack(side='left',padx=4)
                ttk.Button(line,text='新增时薪统计段',command=lambda:self.owner.save_setting('wage.rate',self.wage_rate.get())).pack(side='left')
            if index==19:
                line=ttk.Frame(f);line.pack(anchor='w',pady=4)
                ttk.Label(line,text='起口').pack(side='left')
                ttk.Entry(line,textvariable=self.range_start,width=9).pack(side='left',padx=4)
                ttk.Label(line,text='末口').pack(side='left')
                ttk.Entry(line,textvariable=self.range_end,width=9).pack(side='left',padx=4)
                ttk.Button(line,text='查询',command=self.query_interval).pack(side='left',padx=4)
            if index==21:
                self.discipline=tk.Text(f,height=4,wrap='word',font=('Microsoft YaHei',10))
                self.discipline.pack(fill='x',pady=4)
                ttk.Button(f,text='保存三条定盘令',command=lambda:self.owner.save_setting(
                    'discipline',self.discipline.get('1.0','end-1c'))).pack(anchor='w')
                self.discipline_saved=None
            if index==24:
                line=ttk.Frame(f);line.pack(anchor='w',pady=4)
                ttk.Label(line,text='一小时=').pack(side='left')
                ttk.Entry(line,textvariable=self.owner.clock_rate,width=9).pack(side='left')
                ttk.Label(line,text='口').pack(side='left')
                ttk.Button(line,text='保存每小时口数',command=lambda:self.owner.save_setting(
                    'clock.rate',self.owner.clock_rate.get())).pack(side='left',padx=5)
                ttk.Button(line,text='结束本回合',command=self.owner.end_clock).pack(side='left')
            if index==25:
                controls=ttk.Frame(f);controls.pack(anchor='w',pady=3)
                for key,label in [('latest','最新回合'),('small','从小到大'),('large','从大到小')]:
                    ttk.Radiobutton(controls,text=label,variable=self.sort,value=key,
                                    command=self.reset_page).pack(side='left',padx=4)
                rates=ttk.Frame(f);rates.pack(anchor='w',pady=3)
                ttk.Label(rates,text='每小时口数：').pack(side='left')
                ttk.Entry(rates,textvariable=self.rate,width=10).pack(side='left',padx=4)
                ttk.Label(rates,text='口/小时').pack(side='left')
                ttk.Button(rates,text='保存',command=self.save_rate).pack(side='left',padx=6)
                box=ttk.Frame(f);box.pack(fill='x',pady=5)
                self.recovery=tk.Text(box,height=20,wrap='word',font=('Microsoft YaHei',10),
                                      state='disabled',relief='solid',borderwidth=1)
                self.recovery.pack(side='left',fill='both',expand=True)
                recovery_scroll=ttk.Scrollbar(box,orient='vertical',command=self.recovery.yview)
                recovery_scroll.pack(side='right',fill='y')
                self.recovery.configure(yscrollcommand=recovery_scroll.set)
                controls=ttk.Frame(f);controls.pack(anchor='w')
                ttk.Button(controls,text='上一页',command=lambda:self.change_page(-1)).pack(side='left')
                self.pages=tk.StringVar(value='')
                ttk.Label(controls,textvariable=self.pages).pack(side='left',padx=10)
                ttk.Button(controls,text='下一页',command=lambda:self.change_page(1)).pack(side='left')
        self.rate.trace_add('write',lambda *_:self.recovery_update() if self.data else None)

    def set_text(self,widget,text):
        widget.configure(state='normal')
        widget.delete('1.0','end')
        widget.insert('1.0',text)
        widget.configure(state='disabled')
    def save_goal(self):
        if not self.data:return
        from core.modification_one import positive
        try:positive(self.goal.get())
        except ValueError as exc:messagebox.showerror('预盈',str(exc));return
        self.owner.save_setting(self.side.get()+'.goal',self.goal.get())
    def save_rate(self):
        try:v=rate_value(self.rate.get())
        except ValueError as exc:messagebox.showerror('每小时口数',str(exc));return
        self.owner.save_setting('recovery.rate',v)
    def reset_page(self):
        self.page=0;self.recovery_update()
    def change_page(self,change):
        if not self.data:return
        total=len(self.data['recovery']['rows'])
        self.page=max(0,min(max(0,(total-1)//30),self.page+change))
        # The 25 read-only detail fields share the same rounding as the dashboard.
        # Keep ×1.3 / ×1.4 multipliers and 0.95 commission text unchanged.
        for field in self.info.values():
            field.set(whole_text(field.get()))
        self.recovery_update()
    def recovery_update(self):
        if not self.data:return
        rows=list(self.data['recovery']['rows'])
        if self.sort.get()=='small':rows.sort(key=lambda x:(x['peak'],-x['number']))
        elif self.sort.get()=='large':rows.sort(key=lambda x:(-x['peak'],-x['number']))
        self.page=min(self.page,max(0,(len(rows)-1)//30))
        self.pages.set(f'第{self.page+1} / {max(1,(len(rows)+29)//30)}页　共{len(rows)}回合')
        try:rate=Decimal(rate_value(self.rate.get()))
        except ValueError:rate=None
        lines=[]
        for r in rows[30*self.page:30*(self.page+1)]:
            lines.append(f'第{r["number"]}回合')
            for label,value in self.owner.recovery_fields(r,rate):
                lines.append('    '+label+'： '+str(value))
            lines.append('─────────────────────────')
        self.set_text(self.recovery,'\n'.join(lines) if lines else '暂无回合记录')
    def query_interval(self):
        if not self.app.controller or self.app.busy:return
        try:
            start,end=int(self.range_start.get()),int(self.range_end.get())
            if start<1 or end<start:raise ValueError
        except ValueError:
            messagebox.showerror('区间','起口、末口必须为有效整数');return
        def done(result):
            text=f"第{result['start']}—{result['end']}口：有效{result['count']}口\n真实净输赢：{result['profit']}\n平均每口：{result['average'] or '—'}"
            self.info[19].set(whole_text(text));self.info[20].set(whole_text(text))
        self.app.submit(lambda:self.app.controller.modification.interval(start,end),done,'正在查询真实输赢区间……')
    def chart(self,canvas,values):
        canvas.delete('all')
        if not values:
            canvas.create_text(25,30,text='暂无历史曲线数据',anchor='w');return
        vals=[float(x) for x in values]
        if len(vals)>120:vals=vals[::max(1,len(vals)//120)]
        width=max(540,canvas.winfo_width());height=int(canvas['height'])
        lo=min(vals+[0]);hi=max(vals+[0]);span=hi-lo or 1
        points=[]
        for i,v in enumerate(vals):
            points.extend((24+(width-48)*i/max(1,len(vals)-1),height-22-(v-lo)/span*(height-44)))
        if len(points)>2:canvas.create_line(*points,fill='#a87b23',width=2)
        for i in sorted(set([0,len(vals)-1])):
            x,y=points[2*i:2*i+2]
            canvas.create_oval(x-3,y-3,x+3,y+3,fill='#a87b23',outline='')
            canvas.create_text(x,y-8,text=whole(vals[i]),anchor='s',font=('Arial',9))
    def render(self,data):
        if not data:return
        self.data=data
        side=self.side.get() if self.side.get() in ('current','history') else 'current'
        selected=data[side];settings=data['settings']
        s=selected
        self.goal.set(settings[side+'.goal'])
        distribution=s['distribution']
        total=distribution[-1]['cumulative'] if distribution else '—'
        self.info[1].set(f"所选预盈：{settings[side+'.goal']}\n四档虚拟追加总额：{total}\n"+
            '\n'.join(f"下风{r['deficit']}口｜本档新增{r['addition']}｜累计{r['cumulative']}" for r in distribution))
        dynamic=s['dynamic']
        downwind=max(0,-int(s['diff']))
        net_real=Decimal(s.get('real_for_average',s['real']))
        manual_added=Decimal(s.get('manual_target','0'))
        auto_added=Decimal(s.get('auto_target','0'))
        outstanding=manual_added+auto_added-net_real
        breakdown=(f"当前下风：{downwind}口\n"
                   f"真实净盈亏：{net_real}元\n"
                   f"手动虚拟做盘追加：{manual_added}元\n"
                   f"预盈分档自动追加：{auto_added}元\n"
                   f"待回收合计：{outstanding}元\n"
                   f"加权平均负＝({-net_real}＋{manual_added}＋{auto_added}) ÷ {downwind}＝{s['average']}元"
                   if downwind and outstanding>0 else
                   f"当前下风：{downwind}口\n真实净盈亏：{net_real}元\n"
                   f"手动虚拟做盘追加：{manual_added}元\n预盈分档自动追加：{auto_added}元\n"
                   "当前无正数平均负，动态下注不显示。")
        self.info[2].set(breakdown+'\n'+'\n'.join(
            f"第{i+1}档 ×{(13+i)/10:.1f}：{dynamic[i] if i<len(dynamic) else '—'}" for i in range(13))+
            '\n\n'+ '\n'.join(f"注码区间第{i+1}档（手填）：{self.app.tiers[side][i].get()}" for i in range(4)))
        histories=s['returns'];current=s['return_current']
        group=f"已完成峰值记录{len(histories)}笔；进行中第{current['number']}回合，当前最高峰值{current['peak']}口"
        returned=[f"第{r['number']}回合｜{r['side']}领先峰值{r['peak']}口｜到峰值{r['to_peak']}口｜到归零{r['to_zero']}口｜共{r['total']}口"
                  for r in histories]
        self.info[3].set(group+'\n'+'\n'.join(returned[:25]))
        self.info[4].set(f"历史峰值笔数：{len(histories)}｜按峰值降序\n本回合最大动用资产：{s['max_assets']}")
        self.info[5].set(f"加权平均负：{s['average']}\n"+
             '\n'.join(f"下风{r['deficit']}口：新增{r['addition']}，累计{r['cumulative']}" for r in s['distribution']))
        self.info[6].set('原版“按口号更正、恢复备份、流水统计、自动自检”等操作均保留在窗口上半部。')
        self.info[7].set('当前候选：'+NAME+'；本次为界面重排，不改变原有程序编号。')
        self.info[8].set('主界面前三档：'+(' / '.join(map(str,dynamic[:3])) if dynamic else '—')+'\n第4—13档已在第2条完整展示。')
        self.info[9].set('手机版Sites是否已上线本次界面：尚未验证，不标记为完成。')
        self.info[10].set('\n'.join(f"{key}：有效{data[key]['count']}口｜净差{data[key]['diff']}｜加权平均负{data[key]['average']}"
                                    for key in ('current','history')))
        unified_target=Decimal(s.get('manual_target','0'))+Decimal(s.get('auto_target','0'))
        actual_profit=Decimal(s.get('real_for_average',s['real']))
        virtual_balance=(self.app.view.get('virtual',{}).get('combined_assets','—') if side=='current' and hasattr(self.app,'view') else '请切换当前系统查看')
        self.info[11].set(f"所选系统：{side}\n真实账户净盈亏：{actual_profit}\n手动虚拟追加：{s.get('manual_target',0)}\n预盈自动追加：{s.get('auto_target',0)}\n本回合虚拟追加总计（只算一次）：{unified_target}\n虚拟资产（仅辅助参考，非真实资金）：{virtual_balance}\n原虚拟重开后小计：{s['target']}\n预盈设置：{settings[side+'.goal']}")
        self.info[12].set('\n'.join(returned[:20]) if returned else '没有已完成的庄闲回归峰值记录')
        money=[float(r['max_assets']) for r in s['money_rounds']]+[float(s['max_assets'])]
        self.info[13].set(f"已完成资金回合{len(s['money_rounds'])}个\n当前真实最大动用资产：{s['max_assets']}")
        self.info[14].set(f"真实账户净盈亏：{actual_profit}\n手动虚拟追加：{s.get('manual_target',0)}\n预盈自动追加：{s.get('auto_target',0)}\n虚拟合计（不重复）：{unified_target}\n当前待回收：{max(Decimal(0),unified_target-actual_profit)}")
        self.info[15].set(f"本回合真实最大动用资产：{s['max_assets']}\n已完成资金回合峰值："+
                         (' / '.join(r['max_assets'] for r in s['money_rounds'][-15:]) or '暂无'))
        wage=data['wage_total']
        self.info[16].set(f"累计有效：{wage['count']}口\n折算：{wage['hours']}小时\n实际净输赢：{wage['profit']}\n综合时薪：{wage['hourly'] or '—'}\n"+
                          '\n'.join(f"第{i}段｜{w['rate']}口/时｜{w['count']}口｜净{w['profit']}｜时薪{w['hourly'] or '—'}"
                             for i,w in enumerate(data['wages'],1)))
        self.info[17].set('总净输赢：'+wage['profit']+'\n综合时薪：'+str(wage['hourly'] or '净盈利非正，暂不显示正时薪'))
        self.info[18].set('\n'.join(f"第{i+1}档：{x}" for i,x in enumerate(dynamic)) if dynamic else '当前没有可计算平均负；无金额可显示。')
        self.info[19].set('本项显示起止口数和实际净输赢，点击下面查询按钮。')
        if self.info[20].get() in ('正在读取本地账本…',''):
            self.info[20].set('请在第19条选择起止口号并查询；不使用虚拟利润。')
        self.info[21].set('主界面定盘令仍可点击；在本区直接编辑三条正文并保存。')
        discipline=settings.get('discipline') or '\n'.join(t.format(side='庄' if DIRECTION=='B' else '闲') for t in DEFAULT_DISCIPLINE)
        if getattr(self,'discipline_saved',None)!=discipline and self.app.root.focus_get()!=self.discipline:
            self.discipline.delete('1.0','end');self.discipline.insert('1.0',discipline)
            self.discipline_saved=discipline
        self.info[22].set('主界面定盘令位置不改动；字体可见边界严格对称仍以实机检查为准。')
        self.info[23].set('当前方向：'+('只打庄B；庄赢净0.95倍' if DIRECTION=='B' else '只打闲P；闲赢净1倍')+
                          '\n本程序与另一方向账户相互独立。')
        self.info[24].set(self.owner.clock_label(data['clock'][0])+'\n'+
                          '\n'.join(self.owner.clock_label(r) for r in data['clock'][1:]))
        self.info[25].set('一轮一个分组，每条口数、小时单独一行；可切换排序和翻页。')
        if not getattr(self,'rate_ready',False):
            self.rate.set(settings.get('recovery.rate','100'));self.rate_ready=True
        for idx,canvas in self.fields:
            if idx==12:
                self.chart(canvas,[r['peak'] for r in histories])
            elif idx==13:self.chart(canvas,money)
            elif idx==16:self.chart(canvas,[float(x['hourly'] or 0) for x in data['wages']])
        self.recovery_update()
