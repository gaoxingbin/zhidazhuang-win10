from statistics_display import capacity_text
"""Widgets extending the preserved desktop dashboard."""
from decimal import Decimal
from core.modification_one import DEFAULT_DISCIPLINE,Summary,D,positive
from edition import NAME,DIRECTION
from display_rounding import whole, whole_text

class ModificationUI:
    def __init__(self,app,top,assets,tools):
        self.app=app;tk=app.tk;ttk=app.ttk;self.data=None
        # The entire stack shares the functional panel centerline.
        header=ttk.Frame(top);header.grid(row=0,column=0,sticky='ew')
        for child in list(top.grid_slaves(column=0)):
            if child is not header:child.grid_configure(row=int(child.grid_info()['row'])+1)
        # Preserve the approved red/gold plaque and both animal motifs.
        # Clicking the banner opens the rules; no extra triangle is drawn.
        from plaque_art_59 import DRAGON_PNG,TIGER_PNG
        from tkinter import font as tkfont
        self.dragon_icon=tk.PhotoImage(master=app.root,data=DRAGON_PNG)
        self.tiger_icon=tk.PhotoImage(master=app.root,data=TIGER_PNG)
        from approved_plaque_asset import APPROVED_PLAQUE_IMAGE
        self.reference_plaque=tk.PhotoImage(master=app.root,data=APPROVED_PLAQUE_IMAGE)
        # Prefer a real Windows 行书/行楷 face when installed. Use a
        # familiar Chinese calligraphic fallback without bundling fonts.
        families={name.lower():name for name in tkfont.families(app.root)}
        choices=('STXingkai','华文行楷','汉仪行楷','行楷',
                 'KaiTi','楷体','FangSong','仿宋','Microsoft YaHei')
        self.plaque_font_family=next((families[name.lower()]
                                    for name in choices if name.lower() in families),
                                    'Microsoft YaHei')
        self.banner=tk.Canvas(header,height=44,highlightthickness=0,bg='#edf2fa',
                              cursor='hand2',bd=0)
        self.banner.pack(fill='x')
        self.banner.bind('<Configure>',self.draw_banner)
        self.banner.bind('<Button-1>',lambda e:self.toggle_discipline())
        self.discipline=tk.Text(header,height=5,wrap='word',foreground='#68421c',font=('Microsoft YaHei',11,'bold'))
        self.discipline_controls=ttk.Frame(header)
        ttk.Button(self.discipline_controls,text='保存条文',command=self.save_discipline).pack(anchor='e')
        self.discipline_open=False
        self.goal=app.expected_profit;self.goal.set('1000');self.goal.trace_add('write',lambda *_:self.live())
        app.expected_profit_entry.bind('<FocusOut>',lambda e:self.save_goal())
        app.expected_profit_entry.bind('<Return>',lambda e:self.save_goal())
        self.dynamic=app.tk.StringVar(value='—')
        from count_dynamic_ui import DynamicPanel
        self.dynamic_panel=DynamicPanel(self,app.core_current)
        # The dynamic top three stakes are already on the same line as
        # 加权平均负; avoid a redundant second row beneath that display.
        # Move hand count and hourly clock into More Functions. The entire
        # upper dashboard now ends at the last virtual P/L line.
        self.clock_holder=ttk.Frame(app.more_extra)
        self.clock_holder.grid(row=6,column=0,columnspan=3,sticky='ew')
        ttk.Button(app.more_extra,text='时薪及口数 ▾',style='Fold.TButton',command=self.toggle_clock).grid(row=5,column=0,columnspan=2,sticky='w',pady=1)
        self.clock_frame=ttk.Frame(self.clock_holder);self.clock_rate=tk.StringVar();self.clock_text=tk.StringVar()
        row=ttk.Frame(self.clock_frame);row.pack(fill='x');ttk.Label(row,text='一小时＝').pack(side='left')
        rate=ttk.Entry(row,textvariable=self.clock_rate,width=7);rate.pack(side='left');ttk.Label(row,text='口').pack(side='left')
        self.clock_rate.trace_add('write',lambda *_:self.clock_live())
        rate.bind('<FocusOut>',lambda e:self.save_setting('clock.rate',self.clock_rate.get()));rate.bind('<Return>',lambda e:self.save_setting('clock.rate',self.clock_rate.get()))
        ttk.Label(self.clock_frame,textvariable=self.clock_text,wraplength=240).pack(anchor='w')
        ttk.Button(self.clock_frame,text='结束本回合',command=self.end_clock).pack(anchor='w')
        self.old_clock=ttk.LabelFrame(self.clock_frame,text='已结束回合（点击查看）');self.old_clock.pack(fill='x')
        self.clock_open=False
        # Always-visible 1–25 sections in the original More Functions surface.
        all_features=ttk.Frame(tools)
        all_features.grid(row=9,column=0,columnspan=2,sticky='ew',pady=3)
        from modification_all25_ui import All25Panel
        self.all25=All25Panel(self,all_features)
        # Preserve all 25 reporting items; fold them until the user opens them.
        all_features.grid_remove()
        def toggle_all25():
            if all_features.winfo_ismapped():
                all_features.grid_remove()
                show_all25.configure(text='展开原25条详细统计 ▾')
            else:
                all_features.grid()
                show_all25.configure(text='收起原25条详细统计 ▴')
        show_all25=ttk.Button(tools,text='展开原25条详细统计 ▾',style='Fold.TButton',command=toggle_all25)
        show_all25.grid(row=8,column=0,columnspan=2,sticky='ew',pady=4)
        self.details=None
        self.recovery_window=None
        self.average_window=None
        self.reserve_window=None
        ttk.Button(tools,text='B9 比例追加与节点记录',command=self.open_b9).grid(row=10,column=0,columnspan=2,sticky='ew',pady=3)
    def toggle_reserve(self):
        a=self.app
        if self.reserve_window and self.reserve_window.winfo_exists():self.reserve_window.destroy();self.reserve_window=None;return
        if not self.data or a.busy:return
        w=a.tk.Toplevel(a.root);self.reserve_window=w;w.title('可动用注码余额');w.geometry('430x240')
        f=a.ttk.Frame(w,padding=12);f.pack(fill='both',expand=True)
        self.reserve_total=a.tk.StringVar(value=self.data['current']['reserve']['total'] or '')
        self.reserve_remaining=a.tk.StringVar();self.reserve_average=a.tk.StringVar()
        for row,label in enumerate(('总资产','剩余资产','真实平均输')):a.ttk.Label(f,text=label+'：').grid(row=row,column=0,sticky='w',pady=6)
        a.ttk.Entry(f,textvariable=self.reserve_total,width=20).grid(row=0,column=1,sticky='w')
        a.ttk.Label(f,textvariable=self.reserve_remaining).grid(row=1,column=1,sticky='w')
        a.ttk.Label(f,textvariable=self.reserve_average).grid(row=2,column=1,sticky='w')
        a.ttk.Label(f,text='剩余资产＝总资产＋本资金回合真实净盈亏。\n可动用注数＝剩余资产÷真实平均输，向下取整。\n不计虚拟追加；切换动态档位不会改变可动用注数。',wraplength=400).grid(row=3,column=0,columnspan=2,sticky='w',pady=6)
        def save():
            value=self.reserve_total.get()
            def task():a.controller.modification.set_reserve_budget(value);return a.controller.snapshot()
            a.submit(task,a.render,'正在保存总资产……')
        a.ttk.Button(f,text='保存总资产',command=save).grid(row=4,column=0,columnspan=2,sticky='w')
        self.refresh_reserve();return w
    def refresh_reserve(self):
        if not self.data:return
        r=self.data['current'].get('reserve',{})
        from core.count_dynamic import selected_view
        current=self.data['current']
        selected=selected_view(current.get('count_dynamic',[]),current['dynamic'],self.data.get('settings',{}).get('dynamic.choice','count:80:0'),r.get('remaining'))
        capacity=r.get('capacity')
        self.app.reserve_text.set((str(capacity) if capacity is not None else '—')+'注')
        if self.reserve_window and self.reserve_window.winfo_exists():
            self.reserve_remaining.set(whole(r.get('remaining')) if r.get('remaining') else '—')
            self.reserve_average.set(whole(r.get('real_average')) if r.get('real_average') else '—')
    def open_b9(self):
        a=self.app
        if not self.data or a.busy:return
        b=self.data['current']['b9'];w=a.tk.Toplevel(a.root);w.title(NAME+' · B9比例追加');w.geometry('760x540')
        enabled=a.tk.BooleanVar(value=b['enabled']);stake=a.tk.StringVar(value=b['stake'])
        a.ttk.Checkbutton(w,text='启用B9自动虚拟追加',variable=enabled).pack(anchor='w')
        row=a.ttk.Frame(w);row.pack(fill='x');a.ttk.Label(row,text='起始注（15对应目标平均负130）：').pack(side='left')
        a.ttk.Entry(row,textvariable=stake,width=12).pack(side='left')
        plan_text=a.tk.StringVar()
        def show_plan(*_):
            try:
                from core.b9_plan import nodes
                base=positive(stake.get());stages=nodes(base)
                total=sum((amount for _,amount in stages),D(0))
                plan_text.set('前20口累计虚拟追加：'+whole(total)+'\n各档：'+'；'.join(str(node)+'口 '+whole(amount) for node,amount in stages)+'\n100口及以后目标平均负：'+whole(D(130)*base/15))
            except (ValueError,ArithmeticError):plan_text.set('请输入有效起始注金额')
        stake.trace_add('write',show_plan);show_plan()
        a.ttk.Label(w,textvariable=plan_text,wraplength=730,foreground='#164cc3').pack(anchor='w',pady=5)
        a.ttk.Label(w,text='首次下风20锁定实际平均负；30—100每10个下风口分八档补差。\n100后每10个下风口继续补足130×起始注÷15；达标不补，同一节点不重复。\n启用时前四档追加也按起始注÷15等比缩放，B9起始注优先于预盈输入。\n资金动态按加权平均负×1.3至×2.5计算，不设金额封顶；虚拟追加不改变真实资金。设置从当前口以后生效。',wraplength=730).pack(anchor='w',pady=8)
        def save():
            enabled_value=enabled.get();stake_value=stake.get()
            def task():a.controller.modification.set_b9(enabled_value,stake_value);return a.controller.snapshot()
            a.submit(task,a.render,'正在保存B9比例规则……');w.destroy()
        a.ttk.Button(w,text='保存规则',command=save).pack(anchor='w')
        text=a.tk.Text(w,wrap='none');text.pack(fill='both',expand=True)
        text.insert('end','口号 | 下风节点 | 真实分母 | 追加前平均负 | 目标 | 本次虚拟追加\n')
        for r in b['rows']:
            text.insert('end',' | '.join(str(r[k]) for k in ('count','node','denominator','before','target','addition'))+'\n')
        text.configure(state='disabled')
        return w
    def toggle_tiers(self):
        # 240: the four stake tiers now live in the 注码动态 ▸ menu.
        win=getattr(self,'tiers_window',None)
        if win is not None and win.winfo_exists():
            win.destroy();self.tiers_window=None;return
        a=self.app;w=a.tk.Toplevel(a.root);self.tiers_window=w
        w.title('注码动态｜四档注码设置')
        # The existing four editable tiers are reused, not duplicated as new settings.
        tiers=a.ttk.LabelFrame(w,text='注码档位（四档）',padding=8)
        tiers.pack(fill='x',padx=8,pady=7)
        tier_line=a.ttk.Frame(tiers);tier_line.pack(anchor='w')
        for position,value in enumerate(a.tiers['current'],1):
            a.ttk.Label(tier_line,text='第'+str(position)+'档').pack(side='left',padx=(3,1))
            editor=a.ttk.Entry(tier_line,textvariable=value,width=6,justify='right')
            editor.pack(side='left',padx=(0,5))
        save=a.ttk.Button(tiers,text='保存注码档位',command=a.save_tiers)
        save.pack(anchor='w',pady=(5,0))
    def toggle_average_history(self):
        if self.average_window and self.average_window.winfo_exists():
            self.average_window.destroy();self.average_window=None;return
        a=self.app;w=a.tk.Toplevel(a.root);self.average_window=w
        w.title('最大平均负历史');w.geometry('520x520')
        a.ttk.Label(w,text='本回合最大平均负与历史记录（240 前结束的资金回合保留原来的最大加权平均负）').pack(anchor='w',padx=9,pady=(8,0))
        body=a.ttk.Frame(w);body.pack(fill='both',expand=True,padx=8,pady=(0,8))
        self.average_text=a.tk.Text(body,wrap='word',font=('Microsoft YaHei',12))
        scroll=a.ttk.Scrollbar(body,command=self.average_text.yview)
        self.average_text.configure(yscrollcommand=scroll.set)
        scroll.pack(side='right',fill='y');self.average_text.pack(side='left',fill='both',expand=True)
        self.refresh_average_history()
    def refresh_average_history(self):
        if not self.data:return
        s=self.data['current'];lines=[]
        try:since=int(self.app.controller.modification.settings().get('average.real.since','0'))
        except (AttributeError,ValueError,TypeError):since=0
        def entry(number,tiers,peak,status,old=False):
            name='最大加权平均负（旧）' if old else '最大平均负'
            return f"第{number}资金回合（{status}）\n注码范围：{' / '.join(tiers) if tiers else '更新前未记录'}\n本回合{name}：{whole(peak)}\n"
        lines.append(entry(s['money_number'],s['money_tiers'],s['max_average'],'进行中'))
        for row in sorted(s['money_rounds'],key=lambda r:(-r.get('max_average',0),r['number'])):
            lines.append(entry(row['number'],row.get('tiers',[]),row.get('max_average','更新前未记录'),'已结束',row.get('end',0)<=since))
        self.average_text.configure(state='normal');self.average_text.delete('1.0','end')
        self.average_text.insert('1.0',whole_text('\n'.join(lines)));self.average_text.configure(state='disabled')
    def draw_banner(self,event=None):
        """Scale approved art inside the center; click the plaque to open the rules."""
        import math
        c=self.banner;c.delete('all')
        w=max(1,c.winfo_width());h=max(1,c.winfo_height());x=w/2
        if w<20 or h<12:return
        # Keep finish/zoom controls outside the art. Both sides reserve the
        # same space so the plaque and its record buttons share a centerline.
        controls=[getattr(self.app,name,None) for name in ('dashboard_finish_button','dashboard_zoom_button')]
        margin=max([control.winfo_reqwidth()+6 for control in controls if control is not None]+[40])
        available=max(64,w-2*margin-8)
        animal_width=min(62,max(18,int(available*.16)))
        plaque_width=min(260,max(32,int(available-2*(animal_width+5))))
        plaque_height=max(10,min(30,int(h*.59)))
        def scaled(source,width,height):
            # Tk-only scaling keeps the original PNG art and transparency,
            # with no extra runtime or image-file dependency in the installer.
            sx=max(1,math.ceil(source.width()*6/max(1,width)))
            sy=max(1,math.ceil(source.height()*6/max(1,height)))
            return source.zoom(6,6).subsample(sx,sy)
        key=(plaque_width,plaque_height,animal_width)
        if getattr(self,'banner_art_key',None)!=key:
            self.banner_plaque=scaled(self.reference_plaque,plaque_width,plaque_height)
            self.banner_dragon=scaled(self.dragon_icon,animal_width,plaque_height)
            self.banner_tiger=scaled(self.tiger_icon,animal_width,plaque_height)
            self.banner_art_key=key
        art=self.banner_plaque;half=art.width()/2;art_y=h-plaque_height/2-2
        # Golden cloud scrolls on both edges; keep the rest of the 56 layout.
        for sign in (-1,1):
            bx=x+sign*(half+animal_width*.50+4)
            for step in (0,1):
                cy=h-8-step*5;offset=sign*(13+step*9)
                c.create_arc(bx+offset-12,cy-5,bx+offset+12,cy+4,
                             start=25 if sign<0 else 155,extent=290,
                             style='arc',outline='#d6a038',width=1.4,tags='cloud')
                c.create_oval(bx+offset-2,cy-1,bx+offset+2,cy+3,
                              outline='#ffe19b',width=1,tags='cloud')
        # Anchor integer image edges, avoiding independent center rounding
        # that gave odd-width art different left/right gaps on small windows.
        plaque_left=round(x-art.width()/2)
        animal_top=round(art_y-self.banner_dragon.height()/2)
        c.create_image(plaque_left-5-self.banner_dragon.width(),animal_top,
                       anchor='nw',image=self.banner_dragon,tags='dragon')
        c.create_image(plaque_left+art.width()+5,animal_top,
                       anchor='nw',image=self.banner_tiger,tags='tiger')
        c.create_image(plaque_left,round(art_y-art.height()/2),anchor='nw',
                       image=art,tags=('plaque','reference-image','centered'))
        from tkinter import font as tkfont
        from edition import DIRECTION
        edition_name='只打庄81858' if DIRECTION=='B' else '只打闲81858'
        size=max(6,min(11,int(h*.22)))
        font=tkfont.Font(root=self.app.root,family='Microsoft YaHei',size=size,weight='bold')
        while size>5 and font.measure(edition_name)>art.width()*.50:
            size-=1;font.configure(size=size)
        self.banner_edition_font=font
        title_x=plaque_left+art.width()/2
        title_bottom=max(9,art_y-art.height()/2-2)
        c.create_text(title_x+1,title_bottom+1,text=edition_name,anchor='s',font=font,
                      fill='#683006',tags='edition-shadow')
        c.create_text(title_x,title_bottom,text=edition_name,anchor='s',font=font,
                      fill='#ffe08e',tags='edition-title')
    def toggle_discipline(self):
        self.discipline_open=not self.discipline_open
        if self.discipline_open:self.discipline.pack(fill='x');self.discipline_controls.pack(fill='x')
        else:self.discipline.pack_forget();self.discipline_controls.pack_forget()
        self.draw_banner()
    def save_discipline(self):self.save_setting('discipline',self.discipline.get('1.0','end-1c'))
    def save_setting(self,key,value):
        a=self.app
        if not a.controller or a.busy:return
        def task():a.controller.modification.set(key,value);return a.controller.snapshot()
        a.submit(task,a.render,'正在保存设置并重算……')
    def save_goal(self):
        if not self.app.suppress_live:self.save_setting('current.goal',self.goal.get())
    def render(self,data):
        self.data=data
        self.refresh_reserve()
        a=self.app;a.suppress_live=True
        if a.root.focus_get() is not a.expected_profit_entry:self.goal.set(data['settings']['current.goal'])
        self.clock_rate.set(data['settings']['clock.rate'])
        if not self.discipline_open:
            self.discipline.delete('1.0','end');self.discipline.insert('1.0',data['settings'].get('discipline') or '\n'.join(t.format(side='庄' if DIRECTION=='B' else '闲') for t in DEFAULT_DISCIPLINE))
        for side in ('current','history'):
            a.sides[side]['average'].set(whole(data[side]['average']));a.sides[side]['interval'].set(' / '.join(whole(v) for v in data[side]['dynamic'][:3]) or '—')
        self.dynamic_panel.render(data)
        a.suppress_live=False;self.live();self.clock_live()
        # live() already refreshed both selected tiers with the displayed preview.
        # Never replace those quotes with older snapshot values here.
        for widget in self.old_clock.winfo_children():widget.destroy()
        for row in data['clock'][1:]:
            self.app.ttk.Button(self.old_clock,text='第'+str(row['number'])+'回合 ▸',style='Fold.TButton',command=lambda r=row:self.app.messagebox.showinfo('本回合已结束',self.clock_label(r))).pack(anchor='w')
        self.all25.render(data)
        if self.average_window and self.average_window.winfo_exists():self.refresh_average_history()
        if self.details and self.details.winfo_exists():self.refresh_details()
        if self.recovery_window and self.recovery_window.winfo_exists():self.refresh_recovery()
    def live(self):
        if self.data is None:return
        try:
            # Preview goal changes immediately; committed records still keep actual cash.
            current=self.data['current'];goal=positive(self.goal.get());old=D(self.data['settings']['current.goal'])
            from core.modification_one import goal_nodes
            reached=set(current['reached'])
            b=current.get('b9',{})
            if b.get('enabled'):old=goal=D(b['stake'])*1000/15
            old_nodes=dict(goal_nodes(old));new_nodes=dict(goal_nodes(goal))
            if b.get('enabled'):
                from core.b9_plan import nodes
                old_nodes=new_nodes=dict(nodes(b['stake']))
            scaled_auto=D(current.get('auto_target',0))+sum(new_nodes[n]-old_nodes[n] for n in reached if n in old_nodes)
            manual=D(current.get('manual_target',0))
            real_for_average=D(current.get('real_for_average',current['real']))
            need_average=manual+scaled_auto-real_for_average
            avg=need_average/D(-current['diff']) if current['diff']<0 and need_average>0 else None
            from core.modification_one import integer
            self.app.sides['current']['average'].set(str(integer(avg)) if avg is not None else '—')
            if hasattr(self.app, 'six_model_ui'):
                self.app.six_model_ui.set_weighted_average(str(integer(avg)) if avg is not None else '—')
            from core.b9_plan import dynamic
            b=current.get('b9',{});text=' / '.join(whole(v) for v in dynamic(avg,b.get('stake') if b.get('enabled') else None)[:3]) or '—'
            self.app.sides['current']['interval'].set(text);self.dynamic.set(text)
            if hasattr(self,'dynamic_panel'):
                self.dynamic_panel.refresh(current,need_average,dynamic(avg,b.get('stake') if b.get('enabled') else None))
            from core.modification_one import net,integer
            stake=D(str(self.app.bet.get() or 0))
            for kind,win in [('win',True),('loss',False)]:
                current_added=D(0)
                change=net(DIRECTION,stake,DIRECTION) if win else -stake
                for side,totals,averages in [('current',self.app.preview_totals,self.app.preview_averages),('history',self.app.history_totals,self.app.history_averages)]:
                    r=self.data[side];diff=r['diff']+(1 if win else -1)
                    g=goal if side=='current' else D(self.data['settings']['history.goal'])
                    old_goal=D(self.data['settings'][side+'.goal'])
                    b=r.get('b9',{})
                    if b.get('enabled'):old_goal=g=D(b['stake'])*1000/15
                    old_auto=dict(goal_nodes(old_goal));new_auto=dict(goal_nodes(g))
                    if b.get('enabled'):
                        from core.b9_plan import nodes
                        old_auto=new_auto=dict(nodes(b['stake']))
                    reached=set(r['reached'])
                    changed=sum(new_auto[n]-old_auto[n] for n in reached)
                    crossed=sum(a for n,a in new_auto.items() if -diff>=n and n not in reached)
                    if side=='history' and current.get('b9',{}).get('enabled'):
                        changed=D(0);crossed=current_added
                    average_need=(D(r.get('manual_target',0))+D(r.get('auto_target',0))
                                  +changed+crossed-D(r.get('real_for_average',r['real']))-change)
                    b=r.get('b9',{});extra=D(0)
                    if side=='current' and b.get('enabled') and b.get('baseline') is not None and -diff>b.get('max_deficit',0):
                        from core.b9_plan import addition
                        extra=addition(-diff,D(b['baseline']),average_need,-diff,b['stake'])
                    if side=='current':current_added=crossed+extra
                    average_need+=extra
                    # The projected amount and average share the current weighted
                    # loss basis, including manual and automatic virtual additions.
                    # r['real'] - r['target'] is a different accounting subtotal.
                    totals[kind].set(whole(-average_need))
                    averages[kind].set(str(integer(average_need/D(-diff))) if diff<0 and average_need>0 else '—')
        except (ValueError,ArithmeticError):pass
    def toggle_clock(self):
        self.clock_open=not self.clock_open
        if self.clock_open:self.clock_frame.pack(fill='x')
        else:self.clock_frame.pack_forget()
    def clock_label(self,row,rate=None):
        from core.modification_one import duration
        t=duration(row['count'],row['rate'] if rate is None else rate)
        time='请填写每小时口数' if t is None else str(t['hours'])+'小时'+whole(t['minutes'])+'分钟'
        return '第'+str(row['number'])+'回合｜'+('本回合已结束｜共' if row['ended'] else '本回合进行中｜累计')+str(row['count'])+'口｜折算'+time
    def clock_live(self):
        if self.data:
            try:self.clock_text.set(self.clock_label(self.data['clock'][0],self.clock_rate.get()))
            except ValueError:self.clock_text.set('请输入每小时有效口数（正数）')
    def end_clock(self):
        a=self.app
        if not a.controller or a.busy:return
        rate=self.clock_rate.get()
        def task():a.controller.modification.set('clock.rate',rate);a.controller.modification.finish_clock();return a.controller.snapshot()
        a.submit(task,a.render,'正在保存手动回合……')
    def open_details(self):
        a=self.app;tk=a.tk;ttk=a.ttk
        if self.details and self.details.winfo_exists():self.details.lift();return
        self.details=tk.Toplevel(a.root);self.details.title(NAME+' 更多功能');self.details.geometry('760x650')
        self.side=tk.StringVar(value='current');ttk.Combobox(self.details,textvariable=self.side,values=('current','history'),state='readonly').pack(anchor='w');self.side.trace_add('write',lambda *_:self.refresh_details())
        ttk.Button(self.details,text='下风总口数回归50%与100%统计',command=self.open_recovery).pack(fill='x',padx=8,pady=4)
        params=ttk.Frame(self.details);params.pack(fill='x');ttk.Button(params,text='修改所选系统预盈',command=self.edit_side_goal).pack(side='left');ttk.Button(params,text='设置时薪每小时口数',command=self.wage_rate).pack(side='left')
        self.start=tk.StringVar(value='1');self.end=tk.StringVar(value=str(a.view['state']['S']))
        ttk.Label(params,text='区间').pack(side='left');ttk.Entry(params,textvariable=self.start,width=7).pack(side='left');ttk.Entry(params,textvariable=self.end,width=7).pack(side='left');ttk.Button(params,text='查询选中范围',command=self.query).pack(side='left')
        selected=list(a.tree.selection())
        if selected:
            counts=[a.row_by_id[x]['count'] for x in selected if x in a.row_by_id]
            if counts:self.start.set(str(min(counts)));self.end.set(str(max(counts)))
        self.result=tk.StringVar();ttk.Label(self.details,textvariable=self.result).pack(anchor='w')
        self.text=tk.Text(self.details,wrap='none',height=15);self.text.pack(fill='both',expand=True)
        self.chart_choice=tk.StringVar(value='本回合最大动用资产')
        selector=ttk.Combobox(self.details,textvariable=self.chart_choice,values=('本回合最大动用资产','时薪'),state='readonly');selector.pack(anchor='w');self.chart_choice.trace_add('write',lambda *_:self.refresh_details())
        self.chart=tk.Canvas(self.details,height=180,bg='white');self.chart.pack(fill='x');self.refresh_details()

    def open_recovery(self):
        a=self.app;tk=a.tk;ttk=a.ttk
        if self.recovery_window and self.recovery_window.winfo_exists():
            self.recovery_window.lift();return
        self.recovery_window=tk.Toplevel(a.root)
        self.recovery_window.title('下风总口数回归50%与100%统计')
        # Each round is a separate expandable section; each metric occupies one line.
        self.recovery_window.geometry('640x650')
        bar=ttk.Frame(self.recovery_window);bar.pack(fill='x',padx=8,pady=8)
        self.recovery_order=tk.StringVar(value='latest')
        for value,title in [('latest','最新回合'),('small','从小到大'),('large','从大到小')]:
            ttk.Radiobutton(bar,text=title,variable=self.recovery_order,value=value,command=self.refresh_recovery).pack(side='left',padx=6)
        ttk.Label(bar,text='每小时口数：').pack(side='left',padx=(18,2))
        self.recovery_rate=tk.StringVar(value=self.data.get('settings',{}).get('recovery.rate','100'))
        entry=ttk.Entry(bar,width=9,textvariable=self.recovery_rate)
        entry.pack(side='left')
        ttk.Label(bar,text='口／小时').pack(side='left')
        self.recovery_rate.trace_add('write',lambda *_:self.refresh_recovery())
        def save_rate(event=None):
            from downwind_recovery import rate_value
            try:value=rate_value(self.recovery_rate.get())
            except ValueError as error:
                a.messagebox.showerror('每小时口数',str(error));return
            self.save_setting('recovery.rate',value)
        entry.bind('<FocusOut>',save_rate);entry.bind('<Return>',save_rate)
        self.recovery_info=tk.StringVar()
        ttk.Label(self.recovery_window,textvariable=self.recovery_info).pack(anchor='w',padx=8)
        ttk.Label(self.recovery_window,text='点击回合左侧的小三角，逐项查看口数和小时。每项单独一行。',
                  foreground='#555555').pack(anchor='w',padx=8,pady=(0,4))
        area=ttk.Frame(self.recovery_window);area.pack(fill='both',expand=True,padx=8,pady=8)
        # A two-column vertical detail list replaces the old 13-column wide table.
        self.recovery_tree=ttk.Treeview(area,columns=('value',),show='tree headings',selectmode='browse')
        self.recovery_tree.heading('#0',text='回合 / 统计项目')
        self.recovery_tree.heading('value',text='统计数值')
        self.recovery_tree.column('#0',width=375,minwidth=285,stretch=True,anchor='w')
        self.recovery_tree.column('value',width=160,minwidth=125,stretch=False,anchor='e')
        vertical=ttk.Scrollbar(area,orient='vertical',command=self.recovery_tree.yview)
        self.recovery_tree.configure(yscrollcommand=vertical.set)
        self.recovery_tree.grid(row=0,column=0,sticky='nsew')
        vertical.grid(row=0,column=1,sticky='ns')
        area.grid_columnconfigure(0,weight=1);area.grid_rowconfigure(0,weight=1)
        self.recovery_tree.bind('<<TreeviewOpen>>',self.expand_recovery)
        self.recovery_rows={}
        self.recovery_first_render=True
        self.refresh_recovery()

    def recovery_fields(self,row,rate):
        from decimal import Decimal
        def count(number):
            return '未完成' if number is None else str(number)+'口'
        def hours(number):
            if number is None:return '未完成'
            if rate is None:return '—'
            return whole(Decimal(number)/rate)+'小时'
        return [
            ('回合状态',row['state']),
            ('最大下风峰值',str(row['peak'])+'口'),
            ('到达最高峰值：实际口数',count(row['to_peak'])),
            ('到达最高峰值：折算时间',hours(row['to_peak'])),
            ('峰值到回归50%：实际口数',count(row['peak_to_half'])),
            ('峰值到回归50%：折算时间',hours(row['peak_to_half'])),
            ('本轮累计回归50%：实际口数',count(row['total_half'])),
            ('本轮累计回归50%：折算时间',hours(row['total_half'])),
            ('峰值到回归100%：实际口数',count(row['peak_to_zero'])),
            ('峰值到回归100%：折算时间',hours(row['peak_to_zero'])),
            ('本轮累计回归100%：实际口数',count(row['total_zero'])),
            ('本轮累计回归100%：折算时间',hours(row['total_zero'])),
        ]

    def populate_recovery(self,parent):
        if parent not in self.recovery_rows:return
        tree=self.recovery_tree
        children=tree.get_children(parent)
        # Only create the twelve detail lines when this round is opened.
        if children and not str(children[0]).endswith('.placeholder'):return
        for child in children:tree.delete(child)
        from decimal import Decimal
        from downwind_recovery import rate_value
        try:rate=Decimal(rate_value(self.recovery_rate.get()))
        except ValueError:rate=None
        for index,(label,value) in enumerate(self.recovery_fields(self.recovery_rows[parent],rate)):
            tree.insert(parent,'end',iid=parent+'.field'+str(index),text=label,values=(value,))

    def expand_recovery(self,event=None):
        if not hasattr(self,'recovery_tree'):return
        self.populate_recovery(self.recovery_tree.focus())

    def refresh_recovery(self):
        if not self.data or not self.recovery_window or not self.recovery_window.winfo_exists() or not hasattr(self,'recovery_tree'):return
        from decimal import Decimal
        from downwind_recovery import rate_value
        rows=list(self.data.get('recovery',{}).get('rows',[]))
        try:rate=Decimal(rate_value(self.recovery_rate.get()))
        except ValueError:rate=None
        order=self.recovery_order.get()
        if order=='small':rows.sort(key=lambda x:(x['peak'],-x['number']))
        elif order=='large':rows.sort(key=lambda x:(-x['peak'],-x['number']))
        self.recovery_info.set('全部回合：'+str(len(rows))+'；一回合一组，每个项目单独一行。'+(' 请填写有效正数。' if rate is None else ''))
        tree=self.recovery_tree
        children=tree.get_children()
        opened={iid for iid in children if tree.item(iid,'open')}
        old=tree.yview()[0] if children else 0
        if children:tree.delete(*children)
        self.recovery_rows={}
        for row in rows:
            iid='round-'+str(row['number'])
            self.recovery_rows[iid]=row
            tree.insert('','end',iid=iid,text='第'+str(row['number'])+'回合',values=('',),open=False)
            tree.insert(iid,'end',iid=iid+'.placeholder',text='（点击展开）',values=('',))
        if self.recovery_first_render and rows:
            opened.add('round-'+str(rows[0]['number']))
        self.recovery_first_render=False
        for iid in opened:
            if iid in self.recovery_rows:
                self.populate_recovery(iid)
                tree.item(iid,open=True)
        if rows:tree.yview_moveto(old)
    def edit_side_goal(self):
        from tkinter.simpledialog import askstring
        side=self.side.get();v=askstring('独立预盈','所选系统预盈',initialvalue=self.data['settings'][side+'.goal'],parent=self.details)
        if v is not None:self.save_setting(side+'.goal',v)
    def wage_rate(self):
        from tkinter.simpledialog import askstring
        v=askstring('时薪统计','一小时＝多少口；修改后开启新阶段',parent=self.details)
        if v is not None:self.save_setting('wage.rate',v)
    def query(self):
        a=self.app
        try:start=int(self.start.get());end=int(self.end.get())
        except ValueError:a.messagebox.showerror('区间无效','请输入起止口号');return
        def done(r):self.result.set(f"第{r['start']}—{r['end']}口｜{r['count']}口｜真实净输赢 {whole(r['profit'])}｜平均每口 {whole(r['average']) if r['average'] is not None else '—'}")
        a.submit(lambda:a.controller.modification.interval(start,end),done,'正在查询真实资金区间……')
    def refresh_details(self):
        import json
        if not self.data:return
        side=self.side.get();s=self.data[side]
        self.text.delete('1.0','end')
        sections=[('资金动态13档',s['dynamic']),('起注基准',str(D(self.data['settings'][side+'.goal'])*15/1000)),('预盈分布',s['distribution']),('本回合最大动用资产',s['max_assets']),('资金回合历史',s['money_rounds']),('庄闲回归（峰值倒序）',s['returns']),('进行中庄闲回归',s['return_current']),('时薪阶段',self.data['wages']),('综合时薪',self.data['wage_total'])]
        for title,value in sections:
            self.text.insert('end',title+'\n')
            if title=='资金动态13档':
                self.text.insert('end','　'.join('×'+str((13+i)/10)+'：'+str(v) for i,v in enumerate(value)))
            elif title=='预盈分布':
                for r in value:self.text.insert('end',f"下风{r['deficit']}口：本档新增 {r['addition']}，累计 {r['cumulative']}\n")
            elif title=='资金回合历史':
                for r in value:self.text.insert('end',f"第{r['number']}资金回合｜{'手动结束' if r.get('type')=='manual' else '自动归零'}｜{r.get('hands','—')}口｜最大动用资产 {r['max_assets']}｜真实净盈亏 {r.get('real_profit','—')}｜未追回目标 {r.get('unrecovered_goal','—')}｜最大下风{r.get('max_downwind','未记录')}口｜最大上风{r.get('max_upwind','未记录')}口｜最大可动用{capacity_text(r.get('max_capacity'),r.get('max_capacity_details'),r.get('capacity_partial',False))}\n")
            elif title=='庄闲回归（峰值倒序）':
                for r in value:self.text.insert('end',f"第{r['number']}回合｜{'庄' if r['side']=='B' else '闲'}领先{r['peak']}口｜到峰值{r['to_peak']}口｜峰值到归零{r['to_zero']}口｜共{r['total']}口\n")
            elif title=='进行中庄闲回归':self.text.insert('end',f"第{value['number']}回合｜最高领先{value['peak']}口｜累计{value['count']}口")
            elif title=='时薪阶段':
                for i,r in enumerate(value,1):self.text.insert('end',f"第{i}阶段｜每小时{r['rate']}口｜累计{r['count']}口｜真实净输赢{r['profit']}｜折算{r['hours']}小时"+(f"｜时薪{r['hourly']}" if r['hourly'] else '')+'\n')
            elif title=='综合时薪':self.text.insert('end',f"共{value['count']}口｜真实净输赢{value['profit']}｜折算{value['hours']}小时"+(f"｜综合时薪{value['hourly']}" if value['hourly'] else ''))
            else:self.text.insert('end',str(value))
            self.text.insert('end','\n\n')
        # Read-only diagnostic text: never alter stake input or stored accounting.
        rendered=self.text.get('1.0','end-1c')
        self.text.delete('1.0','end');self.text.insert('1.0',whole_text(rendered))
        self.chart.delete('all');rows=s['money_rounds']+([{'number':s['money_number'],'max_assets':s['max_assets']}] if s['count'] else [])
        if self.chart_choice.get()=='时薪':rows=[{'number':i+1,'max_assets':w['hourly']} for i,w in enumerate(self.data['wages']) if w['hourly'] is not None]
        if not rows:return
        width=max(700,self.chart.winfo_width());maximum=max([D(r['max_assets']) for r in rows]+[D(1)])
        points=[]
        for i,r in enumerate(rows):
            x=35+i*(width-70)/max(1,len(rows)-1);y=145-float(D(r['max_assets'])/maximum)*110;points.extend((x,y));self.chart.create_text(x,y-12,text=r['max_assets']);self.chart.create_text(x,165,text=str(r['number']))
        if len(points)>2:self.chart.create_line(*points,fill='#b58b28',width=2)


