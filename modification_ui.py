"""Widgets extending the preserved desktop dashboard."""
from decimal import Decimal
from core.modification_one import DEFAULT_DISCIPLINE,Summary,D,positive
from edition import NAME,DIRECTION

class ModificationUI:
    def __init__(self,app,top,assets,tools):
        self.app=app;tk=app.tk;ttk=app.ttk;self.data=None
        # The entire stack shares the functional panel centerline.
        header=ttk.Frame(top);header.grid(row=0,column=0,sticky='ew')
        for child in list(top.grid_slaves(column=0)):
            if child is not header:child.grid_configure(row=int(child.grid_info()['row'])+1)
        # The approved ceremonial design is a REAL Tk canvas in the app,
        # not merely a generated picture. The black arrow, golden heading,
        # red/gold plaque and the two small animal motifs are all visible.
        from plaque_art import DRAGON_PNG,TIGER_PNG
        from tkinter import font as tkfont
        self.dragon_icon=tk.PhotoImage(master=app.root,data=DRAGON_PNG)
        self.tiger_icon=tk.PhotoImage(master=app.root,data=TIGER_PNG)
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
        # The dynamic top three stakes are already on the same line as
        # 加权平均负; avoid a redundant second row beneath that display.
        # Move hand count and hourly clock into More Functions. The entire
        # upper dashboard now ends at the last virtual P/L line.
        self.clock_holder=ttk.Frame(app.more_extra)
        self.clock_holder.grid(row=6,column=0,columnspan=3,sticky='ew')
        ttk.Button(app.more_extra,text='时薪及口数 ▾',command=self.toggle_clock).grid(row=5,column=0,columnspan=2,sticky='w',pady=1)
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
        self.details=None
        self.recovery_window=None
    def draw_banner(self,event=None):
        """Reference layout: deep crimson running-script plaque, animals OUTSIDE."""
        c=self.banner;c.delete('all')
        w=max(1,c.winfo_width());h=max(1,c.winfo_height());x=w/2
        tiny=h<43
        # Preserve a separate outer lane for both animals and scroll ends.
        # The previous 218px plaque at 340px width forced the dragon/tiger
        # into the gold frame; no image should cross that boundary.
        plaque_width=max(98,min(192,w-146))
        px1=x-plaque_width/2;px2=x+plaque_width/2
        top=max(16 if tiny else 21,round(h*(.46 if tiny else .48)))
        bottom=max(top+9,h-2)
        bottom=min(h-1,bottom)
        mid=(top+bottom)/2
        height=bottom-top
        arrow_width=4 if tiny else 5
        if self.discipline_open:
            c.create_polygon(x,1,x-arrow_width,7,x+arrow_width,7,
                             fill='#F4C24C',outline='#A56A16',tags=('centered','gold-arrow'))
        else:
            c.create_polygon(x-arrow_width,1,x+arrow_width,1,x,7,
                             fill='#F4C24C',outline='#A56A16',tags=('centered','gold-arrow'))
        heading_y=max(10 if tiny else 14,round(h*.27))
        heading_size=8 if tiny else min(12,max(9,round(h*.14)))
        heading=NAME.rsplit('-',1)[0]
        c.create_text(x,heading_y+1,text=heading,
                      font=('Microsoft YaHei',heading_size,'bold'),
                      fill='#603509',tags='heading-shadow')
        c.create_text(x,heading_y,text=heading,
                      font=('Microsoft YaHei',heading_size,'bold'),
                      fill='#E9AC24',tags=('centered','gold-heading'))
        def ornate_outline(left,upper,right,lower,flare=5):
            """Old-fashioned plaque: raised shoulders and outward curled ends."""
            cy=(upper+lower)/2
            hh=max(6,lower-upper)
            shoulder=min(17,(right-left)*.10)
            return [
                left+shoulder,upper,
                left+shoulder*.52,upper,
                left+shoulder*.35,upper+hh*.08,
                left+shoulder*.1,upper+hh*.22,
                left-flare*.75,upper+hh*.25,
                left-flare,cy,
                left-flare*.75,lower-hh*.25,
                left+shoulder*.1,lower-hh*.22,
                left+shoulder*.35,lower-hh*.08,
                left+shoulder*.52,lower,
                left+shoulder,lower,
                right-shoulder,lower,
                right-shoulder*.52,lower,
                right-shoulder*.35,lower-hh*.08,
                right-shoulder*.1,lower-hh*.22,
                right+flare*.75,lower-hh*.25,
                right+flare,cy,
                right+flare*.75,upper+hh*.25,
                right-shoulder*.1,upper+hh*.22,
                right-shoulder*.35,upper+hh*.08,
                right-shoulder*.52,upper,
                right-shoulder,upper
            ]
        # Approved mockup: REAL scalloped cloud ears, not two hooked arcs.
        # All left-hand control points are mirrored mathematically on the
        # right, so color, height, crest and curls stay exactly symmetric.
        ear_scale_x=min(1.05,max(.70,height/28.0))
        ear_scale_y=min(1.10,max(.62,height/25.0))
        cloud_border=[
            (1,-4),(-4,-4),(-7,-2),(-10,-4),(-13,-7),
            (-17,-6),(-19,-3),(-22,-5),(-26,-5),
            (-28,-2),(-32,-1),(-34,2),(-31,5),
            (-27,4),(-24,6),(-20,6),(-17,3),
            (-14,6),(-10,6),(-7,3),(-3,4),(1,3)
        ]
        # Compound curling strokes give the ear its recognisable 祥云 form.
        cloud_curls=[
            [(1,0),(-5,-3),(-10,-2),(-12,1),(-9,3),(-6,1),(-8,-1),(-10,0)],
            [(-12,-2),(-16,-5),(-21,-3),(-24,1),(-21,4),(-17,3),(-19,0),(-21,1)],
            [(-24,-1),(-28,-3),(-32,0),(-31,3),(-29,3)]
        ]
        for side in (-1,1):
            origin=px1 if side==-1 else px2
            tag='scroll-left' if side==-1 else 'scroll-right'
            def mirror(points):
                return [(origin+side*(-dx)*ear_scale_x,
                         mid+dy*ear_scale_y) for dx,dy in points]
            # The left coordinates extend to negative x; the right is an
            # exact reflection, not a separately approximated cloud.
            cloud_pts=mirror(cloud_border)
            c.create_polygon(cloud_pts,fill='#C68717',
                             outline='#75400C',width=1.1,smooth=True,
                             splinesteps=18,tags=('gold-scroll',tag,'cloud-ear'))
            inner=[(dx*.87,dy*.72) for dx,dy in cloud_border]
            c.create_line(mirror(inner),fill='#FFDE72',width=1.5,
                          smooth=True,splinesteps=18,
                          joinstyle='round',tags=('gold-scroll',tag,'cloud-highlight'))
            for stroke in cloud_curls:
                pts=mirror(stroke)
                c.create_line(pts,fill='#81500F',width=3,
                              smooth=True,splinesteps=18,
                              capstyle='round',joinstyle='round',
                              tags=('gold-scroll',tag,'cloud-curl-shadow'))
                c.create_line(pts,fill='#FFD15E',width=1.6,
                              smooth=True,splinesteps=18,
                              capstyle='round',joinstyle='round',
                              tags=('gold-scroll',tag,'cloud-curl'))
        # Layered raised gold rim around the distinctive scalloped silhouette.
        c.create_polygon(ornate_outline(px1,top,px2,bottom,5.2),
                         smooth=True,splinesteps=16,
                         fill='#C98A25',outline='#794006',width=2,
                         tags=('plaque-outline','gold-edge'))
        c.create_polygon(ornate_outline(px1+2,top+2,px2-2,bottom-2,3.5),
                         smooth=True,splinesteps=16,
                         fill='#F6CD64',outline='#F8DE89',width=1,
                         tags='gold-inset')
        # The dark ruby ends are the base, rather than the entire face.
        c.create_polygon(ornate_outline(px1+4,top+3,px2-4,bottom-3,2),
                         smooth=True,splinesteps=16,
                         fill='#890C13',outline='#5D090F',width=1.2,
                         tags=('plaque','goldred'))
        # A soft, non-striped gold-red spotlight directly behind 定盘令:
        # pixel gradient rises at the center and gently darkens towards
        # both ends and upper/lower borders. Pure Tk, no third-party images.
        if height>=15:
            gw=max(1,int(px2-px1-30))
            gh=max(1,int(height-8))
            img=self.app.tk.PhotoImage(master=self.app.root,width=gw,height=gh)
            rows=[]
            for j in range(gh):
                vertical=abs((j+.5)/gh*2-1)
                row=[]
                for i in range(gw):
                    distance=abs((i+.5)/gw*2-1)
                    intensity=max(0.,1-distance**1.6)**1.15
                    intensity*=max(.42,1-.40*vertical**2)
                    # Gold-red center, never pale yellow or muddy black.
                    r=round(139+107*intensity)
                    g=round(14+78*intensity)
                    bb=round(20-7*intensity)
                    row.append('#%02x%02x%02x'%(r,g,bb))
                rows.append('{'+ ' '.join(row) +'}')
            img.put(' '.join(rows))
            self._banner_glow=img
            c.create_image(x,mid,image=img,tags='lacquer-glow')
        else:
            self._banner_glow=None
        if height>=18:
            c.create_line(px1+16,top+4,px2-16,top+4,
                          fill='#D7662C',width=1,tags='lacquer-highlight')
            c.create_line(px1+15,bottom-3,px2-15,bottom-3,
                          fill='#5D0A11',width=1,tags='lacquer-shadow')
        c.create_line(ornate_outline(px1+5,top+4,px2-5,bottom-4,1),
                      smooth=True,splinesteps=16,fill='#E7AC41',
                      width=1,tags='gold-frame')
        word_size=min(25,max(10,round(height*.72)))
        c.create_text(x,mid+1,text='定盘令',
                      font=(self.plaque_font_family,word_size,'bold'),
                      fill='#74320B',tags='gold-text-shadow')
        c.create_text(x,mid,text='定盘令',
                      font=(self.plaque_font_family,word_size,'bold'),
                      fill='#FFE990',tags=('centered','gold-text'))
        # Keep approved dragon (left) and tiger (right) EXACTLY as before.
        if w>=270:
            dragon_half=self.dragon_icon.width()/2
            tiger_half=self.tiger_icon.width()/2
            dragon_x=max(dragon_half,px1-49)
            tiger_x=min(w-tiger_half,px2+49)
            c.create_image(dragon_x,mid,image=self.dragon_icon,tags='dragon')
            c.create_image(tiger_x,mid,image=self.tiger_icon,tags='tiger')
        # Canvas click toggles the discipline panel just once.
    def toggle_discipline(self):
        self.discipline_open=not self.discipline_open
        if self.discipline_open:self.discipline.pack(fill='x');self.discipline_controls.pack(fill='x')
        else:self.discipline.pack_forget();self.discipline_controls.pack_forget()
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
        a=self.app;a.suppress_live=True
        if a.root.focus_get() is not a.expected_profit_entry:self.goal.set(data['settings']['current.goal'])
        self.clock_rate.set(data['settings']['clock.rate'])
        if not self.discipline_open:
            self.discipline.delete('1.0','end');self.discipline.insert('1.0',data['settings'].get('discipline') or '\n'.join(t.format(side='庄' if DIRECTION=='B' else '闲') for t in DEFAULT_DISCIPLINE))
        for side in ('current','history'):
            a.sides[side]['average'].set(data[side]['average']);a.sides[side]['interval'].set(' / '.join(map(str,data[side]['dynamic'][:3])) or '—')
        a.suppress_live=False;self.live();self.clock_live()
        self.dynamic.set(' / '.join(map(str,data['current']['dynamic'][:3])) or '—')
        for widget in self.old_clock.winfo_children():widget.destroy()
        for row in data['clock'][1:]:
            self.app.ttk.Button(self.old_clock,text='第'+str(row['number'])+'回合 ▸',command=lambda r=row:self.app.messagebox.showinfo('本回合已结束',self.clock_label(r))).pack(anchor='w')
        self.all25.render(data)
        if self.details and self.details.winfo_exists():self.refresh_details()
        if self.recovery_window and self.recovery_window.winfo_exists():self.refresh_recovery()
    def live(self):
        if self.data is None:return
        try:
            # Preview goal changes immediately; committed records still keep actual cash.
            current=self.data['current'];goal=positive(self.goal.get());old=D(self.data['settings']['current.goal'])
            from core.modification_one import goal_nodes
            reached=set(current['reached'])
            old_nodes=dict(goal_nodes(old));new_nodes=dict(goal_nodes(goal))
            scaled_auto=D(current.get('auto_target',0))+sum(new_nodes[n]-old_nodes[n] for n in reached if n in old_nodes)
            manual=D(current.get('manual_target',0))
            real_for_average=D(current.get('real_for_average',current['real']))
            need_average=manual+scaled_auto-real_for_average
            avg=need_average/D(-current['diff']) if current['diff']<0 and need_average>0 else None
            from core.modification_one import integer
            self.app.sides['current']['average'].set(str(integer(avg)) if avg is not None else '—')
            text=' / '.join(str(integer(avg*D(i)/10)) for i in (13,14,15)) if avg is not None else '—'
            self.app.sides['current']['interval'].set(text);self.dynamic.set(text)
            from core.modification_one import net,integer
            stake=D(str(self.app.bet.get() or 0))
            for kind,win in [('win',True),('loss',False)]:
                change=net(DIRECTION,stake,DIRECTION) if win else -stake
                for side,totals,averages in [('current',self.app.preview_totals,self.app.preview_averages),('history',self.app.history_totals,self.app.history_averages)]:
                    r=self.data[side];diff=r['diff']+(1 if win else -1)
                    g=goal if side=='current' else D(self.data['settings']['history.goal'])
                    old_goal=D(self.data['settings'][side+'.goal'])
                    old_auto=dict(goal_nodes(old_goal));new_auto=dict(goal_nodes(g))
                    reached=set(r['reached'])
                    changed=sum(new_auto[n]-old_auto[n] for n in reached)
                    crossed=sum(a for n,a in new_auto.items() if -diff>=n and n not in reached)
                    # Virtual subtotal preview is independent from average-loss basis.
                    virtual_total=D(r['target'])+changed+crossed
                    total_real=D(r['real'])+change
                    totals[kind].set(str(total_real-virtual_total))
                    average_need=(D(r.get('manual_target',0))+D(r.get('auto_target',0))
                                  +changed+crossed-D(r.get('real_for_average',r['real']))-change)
                    averages[kind].set(str(integer(average_need/D(-diff))) if diff<0 and average_need>0 else '—')
        except (ValueError,ArithmeticError):pass
    def toggle_clock(self):
        self.clock_open=not self.clock_open
        if self.clock_open:self.clock_frame.pack(fill='x')
        else:self.clock_frame.pack_forget()
    def clock_label(self,row,rate=None):
        from core.modification_one import duration
        t=duration(row['count'],row['rate'] if rate is None else rate)
        time='请填写每小时口数' if t is None else str(t['hours'])+'小时'+format(D(t['minutes']),'.2f').rstrip('0').rstrip('.')+'分钟'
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
            return str((Decimal(number)/rate).quantize(Decimal('.01')))+'小时'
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
        def done(r):self.result.set(f"第{r['start']}—{r['end']}口｜{r['count']}口｜真实净输赢 {r['profit']}｜平均每口 {r['average'] or '—'}")
        a.submit(lambda:a.controller.modification.interval(start,end),done,'正在查询真实资金区间……')
    def refresh_details(self):
        import json
        if not self.data:return
        side=self.side.get();s=self.data[side]
        self.text.delete('1.0','end')
        sections=[('动态下注13档',s['dynamic']),('起注基准',str(D(self.data['settings'][side+'.goal'])*15/1000)),('预盈分布',s['distribution']),('本回合最大动用资产',s['max_assets']),('资金回合历史',s['money_rounds']),('庄闲回归（峰值倒序）',s['returns']),('进行中庄闲回归',s['return_current']),('时薪阶段',self.data['wages']),('综合时薪',self.data['wage_total'])]
        for title,value in sections:
            self.text.insert('end',title+'\n')
            if title=='动态下注13档':
                self.text.insert('end','　'.join('×'+str((13+i)/10)+'：'+str(v) for i,v in enumerate(value)))
            elif title=='预盈分布':
                for r in value:self.text.insert('end',f"下风{r['deficit']}口：本档新增 {r['addition']}，累计 {r['cumulative']}\n")
            elif title=='资金回合历史':
                for r in value:self.text.insert('end',f"第{r['number']}资金回合：最大动用资产 {r['max_assets']}\n")
            elif title=='庄闲回归（峰值倒序）':
                for r in value:self.text.insert('end',f"第{r['number']}回合｜{'庄' if r['side']=='B' else '闲'}领先{r['peak']}口｜到峰值{r['to_peak']}口｜峰值到归零{r['to_zero']}口｜共{r['total']}口\n")
            elif title=='进行中庄闲回归':self.text.insert('end',f"第{value['number']}回合｜最高领先{value['peak']}口｜累计{value['count']}口")
            elif title=='时薪阶段':
                for i,r in enumerate(value,1):self.text.insert('end',f"第{i}阶段｜每小时{r['rate']}口｜累计{r['count']}口｜真实净输赢{r['profit']}｜折算{r['hours']}小时"+(f"｜时薪{r['hourly']}" if r['hourly'] else '')+'\n')
            elif title=='综合时薪':self.text.insert('end',f"共{value['count']}口｜真实净输赢{value['profit']}｜折算{value['hours']}小时"+(f"｜综合时薪{value['hourly']}" if value['hourly'] else ''))
            else:self.text.insert('end',str(value))
            self.text.insert('end','\n\n')
        self.chart.delete('all');rows=s['money_rounds']+([{'number':s['money_number'],'max_assets':s['max_assets']}] if s['count'] else [])
        if self.chart_choice.get()=='时薪':rows=[{'number':i+1,'max_assets':w['hourly']} for i,w in enumerate(self.data['wages']) if w['hourly'] is not None]
        if not rows:return
        width=max(700,self.chart.winfo_width());maximum=max([D(r['max_assets']) for r in rows]+[D(1)])
        points=[]
        for i,r in enumerate(rows):
            x=35+i*(width-70)/max(1,len(rows)-1);y=145-float(D(r['max_assets'])/maximum)*110;points.extend((x,y));self.chart.create_text(x,y-12,text=r['max_assets']);self.chart.create_text(x,165,text=str(r['number']))
        if len(points)>2:self.chart.create_line(*points,fill='#b58b28',width=2)
