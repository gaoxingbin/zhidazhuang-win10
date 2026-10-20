"""Desktop development candidate. Native Windows visual acceptance pending."""
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from pathlib import Path
import argparse,json,sys,tempfile,time
sys.path.insert(0,str(Path(__file__).resolve().parent/'core'))
from app_controller import Controller,amount
from upgrade_core import Workspace
from health_check import check_database
from version_policy import APP_VERSION,RELEASE_RECORD_LIMIT,APP_NAME,EXCEL_STANDARD

def desktop_controller(directory):
    controller=Controller(directory)
    controller.desktop_preferences=dict(controller.ledger.store.db.execute("SELECT key,value FROM configuration WHERE key IN ('preview.amount','preview.direction')"))
    return controller

def boot(directory):
    workspace=Workspace(directory);workspace.upgrade_to_current()
    return desktop_controller(workspace.root)

def replace_history_controller(old,operation):
    error=None
    try:old.close(False);operation()
    except Exception as problem:error=str(problem)
    try:
        replacement=desktop_controller(old.workspace.root)
        return replacement,replacement.snapshot(),replacement.batch_rows(),error
    except Exception as problem:
        return None,None,None,(error+'；' if error else '')+'数据库未能重新打开：'+str(problem)

class Desktop:
    def __init__(self,root,directory=None):
        import tkinter as tk
        from tkinter import ttk,messagebox,filedialog
        self.tk=tk;self.ttk=ttk;self.messagebox=messagebox;self.filedialog=filedialog;self.root=root
        self.executor=ThreadPoolExecutor(max_workers=1);self.controller=None;self.busy=False;self.suppress_live=False
        self.action_widgets=[];self.edit_widgets=[]
        root.title(APP_NAME+' — '+APP_VERSION+' 开发验收版');root.geometry('1220x850')
        self.notice=tk.StringVar(value='正在自动检查和打开个人数据库……')
        ttk.Label(root,textvariable=self.notice,wraplength=1180,foreground='#994b00').pack(fill='x',padx=12,pady=8)
        ttk.Label(root,text='功能基准：'+EXCEL_STANDARD+'　每2500口自动分批，换批不结束做盘回合。').pack(fill='x',padx=12)
        self.sides={};self.tiers={}
        top=ttk.Frame(root);top.pack(fill='x',padx=12)
        fields=[('已开口数','count'),('庄 / 闲','bp'),('庄胜率','rate'),('庄闲差','diff'),('盈亏','profit'),('平均差口盈亏','average'),('注码区间','interval')]
        for column,(side,title) in enumerate([('current','当前回合'),('history','历史总统计')]):
            frame=ttk.LabelFrame(top,text=title,padding=10);frame.grid(row=0,column=column,sticky='nsew',padx=6);top.columnconfigure(column,weight=1)
            variables={}
            for row,(label,key) in enumerate(fields):
                ttk.Label(frame,text='做盘盈亏' if key=='profit' and side=='current' else label).grid(row=row,column=0,sticky='w')
                value=tk.StringVar(value='—');variables[key]=value
                if side=='current' and key=='profit':
                    self.profit_indicator=tk.Label(frame,textvariable=value,font=('Microsoft YaHei',14,'bold'),background='#fff2cc');self.profit_indicator.grid(row=row,column=1,columnspan=4,sticky='w')
                else:ttk.Label(frame,textvariable=value,font=('Microsoft YaHei',12)).grid(row=row,column=1,columnspan=4,sticky='w')
            entries=[]
            ttk.Label(frame,text='独立四档注码').grid(row=7,column=0,sticky='w')
            for index in range(4):
                value=tk.StringVar(value=('30','100','200','300')[index]);entries.append(value)
                entry=ttk.Entry(frame,textvariable=value,width=10);entry.grid(row=7,column=index+1,padx=3);self.edit_widgets.append((entry,'normal'))
            self.sides[side]=variables;self.tiers[side]=entries
        controls=ttk.Frame(root,padding=12);controls.pack(fill='x')
        save=ttk.Button(controls,text='保存设置',command=self.save_tiers);save.grid(row=0,column=0,padx=3);self.action_widgets.append(save)
        self.bet=tk.StringVar(value='30');self.manual=tk.BooleanVar(value=False);self.direction=tk.StringVar(value='庄')
        ttk.Label(controls,text='下注 / 预览金额').grid(row=0,column=1)
        entry=ttk.Entry(controls,textvariable=self.bet,width=15);entry.grid(row=0,column=2,padx=3);self.edit_widgets.append((entry,'normal'))
        combo=ttk.Combobox(controls,textvariable=self.direction,values=['庄','闲'],state='readonly',width=5);combo.grid(row=0,column=3);self.edit_widgets.append((combo,'readonly'))
        preview_button=ttk.Button(controls,text='下注前预览',command=self.preview);preview_button.grid(row=0,column=4,padx=3);self.action_widgets.append(preview_button)
        manual_button=ttk.Checkbutton(controls,text='下一口重开回合',variable=self.manual);manual_button.grid(row=0,column=5);self.edit_widgets.append((manual_button,'normal'))
        self.record_buttons=[]
        for column,(text,result,color) in enumerate([('记录庄 B','B','#c92336'),('记录闲 P','P','#1558bb')],6):
            button=tk.Button(controls,text=text,fg=color,font=('Microsoft YaHei',14,'bold'),command=lambda r=result:self.record(r))
            button.grid(row=0,column=column,padx=4);self.record_buttons.append(button)
        tie=ttk.Button(controls,text='和局（不计口）',command=lambda:self.record('T'));tie.grid(row=0,column=8,padx=3);self.action_widgets.append(tie)
        self.preview_text=tk.StringVar(value='预览不计入真实资金和真实盈亏')
        ttk.Label(root,textvariable=self.preview_text,wraplength=1180).pack(fill='x',padx=18)
        self.fund_text=tk.StringVar(value='资金：—')
        ttk.Label(root,textvariable=self.fund_text,font=('Microsoft YaHei',12,'bold')).pack(fill='x',padx=18,pady=8)
        virtual_bar=ttk.Frame(root,padding=4);virtual_bar.pack(fill='x')
        for text,command in [('逐笔追加虚拟利润',self.append_virtual),('重新做盘（仅虚拟）',self.reset_virtual),('查看虚拟追加历史',self.virtual_history)]:
            button=ttk.Button(virtual_bar,text=text,command=command);button.pack(side='left',padx=6);self.action_widgets.append(button)
        bar=ttk.Frame(root,padding=8);bar.pack(fill='x')
        for text,command in [('资金存取',self.cash),('初始资金',self.initial),('立即备份',self.backup),('恢复备份',self.restore_backup),('修改错口',self.correct_history),('重试备份',self.retry),('自动自检',self.check),('历史回合',self.rounds),('走势图',self.graph),('导出历史',self.export)]:
            button=ttk.Button(bar,text=text,command=command);button.pack(side='left',padx=3);self.action_widgets.append(button)
        self.batch=tk.StringVar(value='1')
        ttk.Label(bar,text='查看批次').pack(side='left',padx=6)
        entry=ttk.Entry(bar,textvariable=self.batch,width=7);entry.pack(side='left');self.edit_widgets.append((entry,'normal'))
        query=ttk.Button(bar,text='查询',command=self.query_batch);query.pack(side='left');self.action_widgets.append(query)
        table=ttk.Frame(root);table.pack(fill='both',expand=True,padx=12,pady=8)
        columns=['count','result','bet','profit','round','round_diff','round_profit','history_profit','funds','end']
        labels=['全局口数','庄闲','注额','本口盈亏','回合号','回合差','回合盈亏','累计盈亏','总资金','结算类型']
        self.tree=ttk.Treeview(table,columns=columns,show='headings',height=17)
        for key,label in zip(columns,labels):self.tree.heading(key,text=label);self.tree.column(key,width=105,anchor='center')
        self.tree.tag_configure('B',foreground='#c92336');self.tree.tag_configure('P',foreground='#1558bb')
        self.tree.pack(side='left',fill='both',expand=True)
        scroll=ttk.Scrollbar(table,orient='vertical',command=self.tree.yview);scroll.pack(side='right',fill='y');self.tree.configure(yscrollcommand=scroll.set)
        root.protocol('WM_DELETE_WINDOW',self.close)
        root.bind('<Control-s>',lambda _:self.save_tiers())
        for variable in [self.bet,self.direction]+self.tiers['current']+self.tiers['history']:variable.trace_add('write',lambda *_:self.live_calculation())
        self.submit(lambda:boot(directory),self.started,'正在检查数据库和升级备份……')

    def set_actions(self):
        if getattr(self,'ui_closed',False):return
        ready=not self.busy and self.controller is not None
        for widget in self.action_widgets:widget.configure(state='normal' if ready else 'disabled')
        for widget,normal in self.edit_widgets:widget.configure(state=normal if ready else 'disabled')
        blocked=not ready or (hasattr(self,'view') and (self.view['backup_blocked'] or self.view['state']['S']>=self.view['record_limit']))
        for widget in self.record_buttons:widget.configure(state='disabled' if blocked else 'normal')

    def submit(self,task,success,text):
        if self.busy:return False
        self.busy=True;self.notice.set(text)
        self.set_actions()
        future=self.executor.submit(task)
        def poll():
            if not future.done():self.root.after(80,poll);return
            self.busy=False
            try:result=future.result();success(result)
            except Exception as error:
                self.notice.set(str(error));self.messagebox.showerror('操作未完成',str(error))
            self.set_actions()
        self.root.after(80,poll)
        return True

    def started(self,controller):
        self.controller=controller
        self.load_preferences(controller)
        self.refresh()

    def load_preferences(self,controller):
        preferences=getattr(controller,'desktop_preferences',{})
        self.suppress_live=True
        self.bet.set(preferences.get('preview.amount','30'));self.direction.set(preferences.get('preview.direction','庄'))
        self.suppress_live=False

    def replaced(self,data):
        self.controller=data[0]
        if self.controller:
            self.load_preferences(self.controller);self.render(data[1]);self.render_rows(data[2])
        else:self.notice.set('录入已停止，数据库尚未能重新打开，原文件已保留。')
        if data[3]:self.messagebox.showerror('操作未完成，原历史已保留',data[3])

    def render(self,view):
        self.suppress_live=True;self.view=view;s=view['state'];self.notice.set(view.get('warning') or ('本口已保存，但本批归档/校验未成功；当前记录保留，已停止继续录入。请重试备份：'+view['backup'].get('error','') if view['backup_blocked'] else '记录已自动保存。开发验收版：Windows 10实机验收尚未完成。'))
        for side in ('current','history'):
            current=side=='current';count=s['G'] if current else s['S'];banker=s['H'] if current else s['J']
            values={'count':count,'bp':str(banker)+' / '+str(count-banker),'rate':format(Decimal(banker)/count*100,'.2f')+'%' if count else '—',
                    'diff':s['F'] if current else s['K'],'profit':view['virtual']['profit'] if current else s['L'],
                    'average':view['display'][side]['average'],'interval':view['display'][side]['text']}
            for key,value in values.items():self.sides[side][key].set(str(value))
            for variable,value in zip(self.tiers[side],view['tiers'][side]):variable.set(str(value))
        v=view['virtual']
        if hasattr(self,'profit_indicator'):self.profit_indicator.configure(foreground='#c92336' if Decimal(v['profit'])<0 else '#111111')
        self.fund_text.set('本回合账户资产（真实） '+view['funds']+'　初始账户资产 '+v['initial']+'　虚拟做盘资产 '+v['assets']+'\n本回合虚拟追加 '+v['target']+'　真实做盘期间盈亏 '+v['real_round_profit']+'　历史庄闲差 '+str(s['K'])+'　有效口数 '+str(s['S'])+' / '+str(view['record_limit']))
        self.batch.set(str(view['input_batch']))
        disabled=view['backup_blocked'] or s['S']>=view['record_limit']
        for button in self.record_buttons:button.configure(state='disabled' if disabled else 'normal')
        self.suppress_live=False;self.live_calculation()

    def live_calculation(self):
        if self.suppress_live or not hasattr(self,'view'):return
        from dynamic_controls import interval,preview
        try:
            state=self.view['strategy_state']
            for side in ('current','history'):
                values=[amount(value.get()) for value in self.tiers[side]]
                data=interval(state,values,side=='current')
                self.sides[side]['average'].set(str(data['average']));self.sides[side]['interval'].set(data['text'])
            p=preview(state,amount(self.bet.get() if self.bet.get().strip() else 0),self.direction.get())
            self.preview_text.set('预览不计入真实资金：假如赢后历史盈亏 '+str(p['I7'])+'，假如输后 '+str(p['K7'])+'；当前平均差口盈亏：赢 '+str(p['B5'])+'，输 '+str(p['B6']))
        except ValueError:pass

    def refresh(self):
        if not self.controller:return
        def task():return self.controller.snapshot(),self.controller.batch_rows()
        def done(result):self.render(result[0]);self.render_rows(result[1])
        self.submit(task,done,'正在读取已保存统计……')

    def render_rows(self,data):
        self.batch.set(str(data['batch']));self.tree.delete(*self.tree.get_children())
        for row in data['rows']:
            self.tree.insert('', 'end',values=[row[k] for k in ('count','result','bet','profit','round','round_diff','round_profit','history_profit','funds','end')],tags=(row['result'],))
        if data['rows']:self.tree.see(self.tree.get_children()[-1])

    def record(self,result):
        if not self.controller:return
        bet=self.bet.get();manual=self.manual.get()
        current=[v.get() for v in self.tiers['current']];history=[v.get() for v in self.tiers['history']]
        def task():
            self.controller.set_tiers(current,history)
            return self.controller.record(result,bet,manual),self.controller.batch_rows()
        def done(data):self.manual.set(False);self.render(data[0]);self.render_rows(data[1])
        self.submit(task,done,'正在保存该口，并检查批次备份……')

    def preview(self):
        if not self.controller:return
        value=self.bet.get();direction=self.direction.get()
        current=[v.get() for v in self.tiers['current']];history=[v.get() for v in self.tiers['history']]
        def done(view):
            self.render(view);p=view['display']['preview']
            self.preview_text.set('预览不计入真实资金：假如赢后历史盈亏 '+str(p['I7'])+'，假如输后 '+str(p['K7'])+'；当前平均差口盈亏：赢 '+str(p['B5'])+'，输 '+str(p['B6']))
        def task():self.controller.set_tiers(current,history);return self.controller.save_preview(value,direction)
        self.submit(task,done,'正在计算预览……')

    def save_tiers(self):
        if not self.controller or self.busy:return
        current=[v.get() for v in self.tiers['current']];history=[v.get() for v in self.tiers['history']]
        value=self.bet.get();direction=self.direction.get()
        def task():self.controller.set_tiers(current,history);return self.controller.save_preview(value,direction)
        self.submit(task,self.render,'正在保存设置并更新动态计算……')

    def cash(self):
        from tkinter.simpledialog import askstring
        value=askstring('资金存取','存入填正数，取出填负数：',parent=self.root)
        if value is not None:self.submit(lambda:self.controller.record(None,cash=value),self.render,'正在保存资金存取……')

    def initial(self):
        from tkinter.simpledialog import askstring
        value=askstring('初始账户资产','修改将等额调整真实账户资金，不改变历史下注盈亏；程序先备份：',parent=self.root)
        if value is not None:self.submit(lambda:self.controller.set_initial(value),self.render,'正在设置初始资金……')

    def append_virtual(self):
        from tkinter.simpledialog import askstring
        value=askstring('虚拟利润目标逐笔追加','本笔追加金额（不进入真实资金和盈亏）：',parent=self.root)
        if value is not None:self.submit(lambda:self.controller.append_virtual(value),self.render,'正在登记虚拟目标并更新动态计算……')

    def reset_virtual(self):
        if self.messagebox.askyesno('重新做盘','仅重开虚拟做盘，保留真实资金、庄闲差和全部历史。继续？'):
            self.submit(lambda:self.controller.reset_virtual(),self.render,'正在备份并重新做盘……')

    def virtual_history(self):
        def done(rows):
            window=self.tk.Toplevel(self.root);window.title('最近1000笔虚拟追加（不是真实资金）')
            text=self.tk.Text(window,width=90,height=25);text.pack(fill='both',expand=True)
            for row in rows:text.insert('end',str(row)+'\n')
            text.configure(state='disabled')
        self.submit(lambda:self.controller.virtual.rows(),done,'正在查询虚拟追加历史……')

    def backup(self):
        if self.controller:self.submit(lambda:self.controller.backup_now(),lambda r:self.notice.set('备份已恢复验证：'+r['path']),'正在备份并自动恢复核对，请稍候……')

    def retry(self):
        if not self.controller:return
        directory=self.filedialog.askdirectory(title='选择本机备份目录（已有备份不会覆盖）')
        self.submit(lambda:self.controller.retry_backup(directory or None),lambda _:self.refresh(),'正在重试备份……')

    def restore_backup(self):
        if not self.controller or self.busy:return
        archive=self.filedialog.askopenfilename(title='选择历史完整备份',filetypes=[('完整备份','*.zip')])
        if not archive:return
        if not self.messagebox.askyesno('恢复确认','恢复会另存到新数据库，并先完整备份当前历史。原数据库不会覆盖。是否继续？'):return
        old=self.controller
        self.submit(lambda:replace_history_controller(old,lambda:old.workspace.restore_backup(archive)),self.replaced,'正在先保护当前历史，再恢复并核对所选备份……')

    def check(self):
        if self.controller:self.submit(lambda:self.controller.self_check(True),lambda r:self.messagebox.showinfo('自动自检',json.dumps(r,ensure_ascii=False,indent=2)),'正在全库检查记录、资金和批次；可等待，无需手动录入测试……')

    def correct_history(self):
        if not self.controller or self.busy:return
        from tkinter.simpledialog import askinteger,askstring
        count=askinteger('修改错口','请输入要修改的全局口数：',minvalue=1,parent=self.root)
        if count is None:return
        result=askstring('修改错口','正确结果：B代表庄、P代表闲',parent=self.root)
        if result is None:return
        value=askstring('修改错口','正确注额（留空保留原注额）：',parent=self.root)
        if value is None:return
        try:stake=amount(value) if value.strip() else None
        except ValueError as error:self.messagebox.showerror('输入金额',str(error));return
        if not self.messagebox.askyesno('确认更正','将先保留完整原库和备份，在新副本重算后续资金和回合，通过检查后切换。是否继续？'):return
        old=self.controller
        self.submit(lambda:replace_history_controller(old,lambda:old.workspace.correct_event(count,result,stake,'界面手动更正')),self.replaced,'正在保护原历史并重算错口之后的全部记录……')

    def query_batch(self):
        if not self.controller:return
        try:batch=int(self.batch.get())
        except ValueError:self.messagebox.showerror('查询','请输入批次数字');return
        self.submit(lambda:self.controller.batch_rows(batch),self.render_rows,'正在查询历史批次……')

    def rounds(self):
        if not self.controller:return
        def done(rows):
            window=self.tk.Toplevel(self.root);window.title('最近100个已结束回合')
            text=self.tk.Text(window,width=110,height=28);text.pack(fill='both',expand=True)
            text.insert('end','回合号　盈亏　结束类型　历史口数　回合口数　结算资金\n')
            for row in rows:text.insert('end','　'.join(str(row[k]) for k in ('W','X','Y','Z','AB','AC'))+'\n')
            text.configure(state='disabled')
        self.submit(lambda:self.controller.round_rows(),done,'正在读取历史回合……')

    def export(self):
        if not self.controller:return
        path=self.filedialog.asksaveasfilename(title='导出全部庄闲历史',defaultextension='.csv',filetypes=[('CSV','*.csv')])
        if path:self.submit(lambda:self.controller.export(path),lambda n:self.notice.set('已导出 '+str(n)+' 条历史记录'),'正在导出历史，原始记录保持不变……')

    def graph(self):
        if not self.controller:return
        window=self.tk.Toplevel(self.root);window.title('已记录数据走势图');window.geometry('1050x650')
        choices={'当前回合庄闲差':'current_diff','历史庄闲差':'history_diff','回合真实盈亏':'round_profit','历史累计盈亏':'history_profit','总资金':'funds','手动区间庄闲差':'manual_diff','已结算回合盈亏':'settled_profit','已结算回合资金':'settled_funds'}
        selected=self.tk.StringVar(value='总资金');bar=self.ttk.Frame(window);bar.pack(fill='x',padx=10,pady=10)
        self.ttk.Combobox(bar,textvariable=selected,values=list(choices),state='readonly',width=24).pack(side='left')
        canvas=self.tk.Canvas(window,bg='white',width=1020,height=540);canvas.pack(fill='both',expand=True,padx=10)
        self.ttk.Label(window,text='使用实际全局口号。较多数据时保留各区间首尾与极值；空白和预览不作为真实记录。').pack()
        def draw(points,title):
            if not window.winfo_exists():return
            canvas.delete('all')
            if not points:canvas.create_text(400,200,text='暂无已记录数据');return
            width=max(canvas.winfo_width(),800);height=max(canvas.winfo_height(),450)
            xs=[p[0] for p in points];ys=[float(p[1]) for p in points];xmin,xmax=min(xs),max(xs);ymin,ymax=min(0,min(ys)),max(0,max(ys))
            if ymin==ymax:ymax=ymin+1
            coords=[]
            for x,y in zip(xs,ys):coords.extend([100+(x-xmin)/max(1,xmax-xmin)*(width-130),35+(ymax-y)/(ymax-ymin)*(height-90)])
            zero_y=35+ymax/(ymax-ymin)*(height-90);canvas.create_line(100,zero_y,width-30,zero_y,fill='#aaaaaa',dash=(4,3))
            if len(points)>1:canvas.create_line(*coords,fill='#1367b2',width=2)
            else:canvas.create_oval(coords[0]-3,coords[1]-3,coords[0]+3,coords[1]+3,fill='#1367b2')
            canvas.create_text(8,35,text=format(ymax,'.2f'),anchor='w');canvas.create_text(8,height-55,text=format(ymin,'.2f'),anchor='w')
            canvas.create_text(100,height-20,text=str(xmin));canvas.create_text(width-40,height-20,text=str(xmax));canvas.create_text(width//2,15,text=title)
        def load():
            title=selected.get();series=choices[title]
            self.submit(lambda:self.controller.chart(series),lambda points:draw(points,title),'正在读取真实曲线数据……')
        self.ttk.Button(bar,text='显示曲线',command=load).pack(side='left',padx=10);load()

    def close(self):
        if self.busy:self.notice.set('正在保存或核对，请等待当前操作完成后再退出。');return
        if not self.controller:self.ui_closed=True;self.executor.shutdown(wait=False);self.root.destroy();return
        def done(_):self.ui_closed=True;self.executor.shutdown(wait=False);self.root.destroy()
        current=[v.get() for v in self.tiers['current']];history=[v.get() for v in self.tiers['history']]
        value=self.bet.get();direction=self.direction.get()
        try:
            for side,values in [('当前回合',current),('历史统计',history)]:
                for index,item in enumerate(values,1):
                    try:amount(item)
                    except ValueError as error:raise ValueError(side+'第'+str(index)+'档金额：'+str(error))
            amount(value if value.strip() else 0)
        except ValueError as error:self.messagebox.showerror('设置尚未保存',str(error));return
        def task():
            self.controller.set_tiers(current,history);self.controller.save_preview(value,direction)
            self.controller.close(True)
        self.submit(task,done,'正在关闭前备份并核对，完成后自动退出……')

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--data-directory');parser.add_argument('--self-check',action='store_true');parser.add_argument('--full',action='store_true');parser.add_argument('--upgrade',action='store_true');parser.add_argument('--ui-smoke-test')
    parser.add_argument('--report');parser.add_argument('--application-check');parser.add_argument('--profile-check');parser.add_argument('--database-check');parser.add_argument('--database');parser.add_argument('--acceptance-root')
    args=parser.parse_args()
    if args.application_check or args.profile_check or args.database_check:
        from desktop_acceptance import application_check,profile_check,database_check,write_report
        output=args.application_check or args.profile_check or args.database_check
        try:
            if args.application_check:result=application_check(args.acceptance_root)
            elif args.profile_check:result=profile_check(args.data_directory)
            else:result=database_check(args.database)
        except Exception as error:result={'status':'failed','error':repr(error)}
        write_report(output,result);return 0 if result['status']=='passed' else 1
    if args.self_check or args.upgrade:
        workspace=Workspace(args.data_directory)
        result=workspace.upgrade_to_current() if args.upgrade else check_database(workspace.active_path(),args.full)
        if args.report:
            from desktop_acceptance import write_report
            write_report(args.report,result)
        elif sys.stdout:print(json.dumps(result,ensure_ascii=False,indent=2))
        return 0 if result['status'] in ('passed','completed','already_current') else 1
    import tkinter as tk
    try:root=tk.Tk()
    except tk.TclError as error:
        if args.ui_smoke_test:Path(args.ui_smoke_test).write_text(json.dumps({'status':'blocked','platform':sys.platform,'reason':str(error),'windows_verified':False},ensure_ascii=False,indent=2),encoding='utf-8')
        print('图形界面无法启动：'+str(error),file=sys.stderr);return 2
    if args.ui_smoke_test:
        output=Path(args.ui_smoke_test);data=tempfile.mkdtemp(prefix='zdb-native-ui-smoke-')
        app=Desktop(root,data);errors=[];stage=[0];exitcode=[1];deadline=time.monotonic()+300;finished=[False];backup_path=[None];original_destroy=root.destroy
        app.messagebox.showerror=lambda title,message:errors.append(str(message))
        def finish(status,reason=None):
            if finished[0]:return
            finished[0]=True
            output.write_text(json.dumps({'status':status,'reason':reason,'application_name':APP_NAME,'window_title':root.title(),'platform':sys.platform,'tk_version':str(root.tk.call('info','patchlevel')),'isolated_data_directory':data,'automatic_steps':['启动升级','点击B/P录入','注码独立修改','手动下一口重开','预览不记账','资金存取','完整备份','错口修改','恢复备份','曲线实际绘制','表格行数核对','正常关闭前验证备份'],'windows_verified':sys.platform=='win32' and status=='passed','scope':'原生Tk功能烟雾测试；不代替完整Windows10交付验收'},ensure_ascii=False,indent=2),encoding='utf-8')
            exitcode[0]=0 if status=='passed' else 1;app.ui_closed=True;app.executor.shutdown(wait=False);original_destroy()
        def drive():
            if errors:finish('failed','; '.join(errors));return
            if time.monotonic()>deadline:finish('failed','UI smoke deadline exceeded');return
            if app.busy or not app.controller or not hasattr(app,'view'):root.after(100,drive);return
            try:
                if stage[0]==0:
                    assert root.title().startswith(APP_NAME)
                    app.bet.set('100');app.record_buttons[0].invoke()
                elif stage[0]==1:
                    assert app.view['state']['S']==1;app.record_buttons[1].invoke()
                elif stage[0]==2:
                    assert app.view['state']['S']==2 and app.view['funds']=='1995.00'
                    app.tiers['current'][0].set('45');app.tiers['history'][0].set('77');app.manual.set(True);app.record_buttons[0].invoke()
                elif stage[0]==3:
                    assert app.view['state']['S']==3 and app.view['state']['R']==2 and app.view['funds']=='2090.00'
                    assert len(app.tree.get_children())==3 and app.tiers['current'][0].get()=='45' and app.tiers['history'][0].get()=='77'
                    app.bet.set('1000000');app.preview()
                elif stage[0]==4:
                    assert app.view['state']['S']==3 and app.view['funds']=='2090.00'
                    from unittest.mock import patch
                    with patch('tkinter.simpledialog.askstring',return_value='50'):app.cash()
                elif stage[0]==5:
                    assert app.view['funds']=='2140.00';app.backup()
                elif stage[0]==6:
                    prefix='备份已恢复验证：';assert app.notice.get().startswith(prefix);backup_path[0]=app.notice.get()[len(prefix):]
                    from unittest.mock import patch
                    with patch('tkinter.simpledialog.askinteger',return_value=1),patch('tkinter.simpledialog.askstring',side_effect=['P','50']),patch('tkinter.messagebox.askyesno',return_value=True):app.correct_history()
                elif stage[0]==7:
                    assert app.view['funds']=='1995.00'
                    from unittest.mock import patch
                    with patch('tkinter.filedialog.askopenfilename',return_value=backup_path[0]),patch('tkinter.messagebox.askyesno',return_value=True):app.restore_backup()
                elif stage[0]==8:
                    assert app.view['funds']=='2140.00' and len(app.tree.get_children())==3;app.graph()
                else:
                    canvases=[child for window in root.winfo_children() for child in window.winfo_children() if child.winfo_class()=='Canvas']
                    assert canvases and any(canvas.find_all() for canvas in canvases)
                    root.destroy=lambda:finish('passed');app.close();return
                stage[0]+=1;root.after(100,drive)
            except Exception as error:finish('failed',repr(error))
        root.after(100,drive);root.mainloop();return exitcode[0]
    Desktop(root,args.data_directory);root.mainloop();return 0

if __name__=='__main__':sys.exit(main())
