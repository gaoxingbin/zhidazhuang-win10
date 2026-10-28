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
    from turnover_periods import initialize
    initialize(controller.ledger.store.db)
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
        from desktop_layout import build
        build(self,root,directory)

    def set_actions(self):
        if getattr(self,'ui_closed',False):return
        ready=not self.busy and self.controller is not None and not getattr(self.controller,'closed',False) and not getattr(self,'history_pending',False)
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
        self.bet.set(preferences.get('preview.amount','15'));self.direction.set(preferences.get('preview.direction','庄'))
        self.suppress_live=False

    def replaced(self,data):
        self.controller=data[0]
        if self.controller:
            self.load_preferences(self.controller);self.render(data[1]);self.render_rows(data[2])
        else:self.notice.set('录入已停止，数据库尚未能重新打开，原文件已保留。')
        if data[3]:self.messagebox.showerror('操作未完成，原历史已保留',data[3])

    def render(self,view):
        self.suppress_live=True;self.view=view;s=view['state'];
        if hasattr(self,'expected_profit'):self.expected_profit.set(str(view.get('profit_goal','1000')))
        self.notice.set(view.get('warning') or ('本口已保存，但本批归档/校验未成功；当前记录保留，已停止继续录入。请重试备份：'+view['backup'].get('error','') if view['backup_blocked'] else '记录已自动保存。开发验收版：Windows 10实机验收尚未完成。'))
        for side in ('current','history'):
            current=side=='current';count=s['G'] if current else s['S'];banker=s['H'] if current else s['J']
            values={'count':count,'bp':str(banker)+' / '+str(count-banker),'rate':format(Decimal(banker)/count*100,'.2f')+'%' if count else '—',
                    'diff':s['F'] if current else s['K'],'profit':view['virtual']['profit'] if current else s['L'],
                    'average':view['display'][side]['average'],'interval':view['display'][side]['text']}
            for key,value in values.items():self.sides[side][key].set(str(value))
            for variable,value in zip(self.tiers[side],view['tiers'][side]):variable.set(str(value))
        v=view['virtual']
        if hasattr(self,'profit_indicator'):self.profit_indicator.configure(foreground='#c92336' if Decimal(v['profit'])<0 else '#111111')
        self.fund_text.set('本回合账户资产：'+view['funds']+'\n初始账户资产：'+v['initial']+'\n虚拟做盘资产：'+v['assets']+'\n本回合虚拟追加：'+v['target']+'\n账户回合实盈亏：'+str(s['I'])+'\n做盘虚拟盈亏：'+v['profit']+'\n有效口数：'+str(s['S'])+' / '+str(view['record_limit']))
        self.batch.set(str(view['input_batch']))
        disabled=view['backup_blocked'] or s['S']>=view['record_limit']
        for button in self.record_buttons:button.configure(state='disabled' if disabled else 'normal')
        self.suppress_live=False;self.live_calculation()
        if hasattr(self,'schedule_turnover_refresh'):self.schedule_turnover_refresh()
        for window,load in list(getattr(self,'summary_windows',[])):
            if window.winfo_exists():self.root.after(150,load)
        self.summary_windows=[(w,fn) for w,fn in getattr(self,'summary_windows',[]) if w.winfo_exists()]
        if getattr(self,'chart_windows',None):
            for window,load in list(self.chart_windows):
                if window.winfo_exists():self.root.after(150,load)
            self.chart_windows=[(w,fn) for w,fn in self.chart_windows if w.winfo_exists()]

    def live_calculation(self):
        if self.suppress_live or not hasattr(self,'view'):return
        from dynamic_controls import interval,preview
        try:
            from profit_plan import strategy as profit_strategy
            state=profit_strategy(dict(self.view['state'],I=self.view['virtual']['profit']),self.expected_profit.get() or self.view.get('profit_goal','1000'))
            for side in ('current','history'):
                values=[amount(value.get()) for value in self.tiers[side]]
                data=interval(state,values,side=='current')
                self.sides[side]['average'].set(str(data['average']));self.sides[side]['interval'].set(data['text'])
                if hasattr(self,'tier_text'):self.tier_text[side].set('－'.join(str(v) for v in values[:3])+' // '+str(values[3]))
            p=preview(state,amount(self.bet.get() if self.bet.get().strip() else 0),self.direction.get())
            self.preview_text.set('预览不计入真实资金：假如赢后历史盈亏 '+str(p['I7'])+'，假如输后 '+str(p['K7'])+'；当前平均差口盈亏：赢 '+str(p['B5'])+'，输 '+str(p['B6']))
            if hasattr(self,'win_preview'):
                net=p['B9'];stake=amount(self.bet.get() if self.bet.get().strip() else 0)
                if net!='':
                    # The left column is explicitly the current round and the
                    # right column is explicitly historical. Avoid calling
                    # both actual and virtual balances the same "做盘" value.
                    # Keep the hypothetical *round total* and its average;
                    # remove only the redundant label "做盘". These are
                    # previews, not ledger entries or actual cash balances.
                    win_round=Decimal(state['I'])+Decimal(str(net))
                    loss_round=Decimal(state['I'])-Decimal(str(stake))
                    self.win_preview.set('假如赢：'+format(win_round,'.2f')+'　平均：'+str(p['B5']))
                    self.loss_preview.set('假如输：'+format(loss_round,'.2f')+'　平均：'+str(p['B6']))
                    # Keep historical what-if profit and average on the right
                    # in rows aligned with the two left current-round outcomes.
                    self.win_history_preview.set('历史盈亏：'+str(p['I7'])+'　历史平均：'+str(p['I9']))
                    self.loss_history_preview.set('历史盈亏：'+str(p['K7'])+'　历史平均：'+str(p['K9']))
                    for kind,total,avg,htotal,havg in (
                        ('win',format(win_round,'.2f'),str(p['B5']),str(p['I7']),str(p['I9'])),
                        ('loss',format(loss_round,'.2f'),str(p['B6']),str(p['K7']),str(p['K9']))
                    ):
                        self.preview_totals[kind].set(total)
                        self.preview_averages[kind].set(avg)
                        self.history_totals[kind].set(htotal)
                        self.history_averages[kind].set(havg)
                else:
                    self.win_preview.set('假如赢：请输入正数预览金额')
                    self.loss_preview.set('假如输：请输入正数预览金额')
                    self.win_history_preview.set('假如赢：—')
                    self.loss_history_preview.set('假如输：—')
                    for kind in ('win','loss'):
                        for group in (self.preview_totals,self.preview_averages,self.history_totals,self.history_averages):
                            group[kind].set('—')
        except ValueError:
            if hasattr(self,'win_preview'):
                self.win_preview.set('假如赢：输入金额或注码无效')
                self.loss_preview.set('假如输：请检查输入，尚未记账')
                self.win_history_preview.set('假如赢：—')
                self.loss_history_preview.set('假如输：—')
                for kind in ('win','loss'):
                    for group in (self.preview_totals,self.preview_averages,self.history_totals,self.history_averages):
                        group[kind].set('—')

    def profit_goal_changed(self,*_):
        if self.suppress_live or not hasattr(self,'view'):return
        from profit_plan import plan
        try:data=plan(self.expected_profit.get())
        except (ValueError,ArithmeticError):return
        self.suppress_live=True
        if self.view['state']['F']==0:self.bet.set(str(data['start']))
        for side in ('current','history'):
            for var,value in zip(self.tiers[side],data['tiers']):var.set(str(value))
        self.suppress_live=False
        self.live_calculation()
        if hasattr(self,'profit_save_timer'):self.root.after_cancel(self.profit_save_timer)
        self.profit_save_timer=self.root.after(500,self.save_profit_goal)

    def save_profit_goal(self):
        if not self.controller:return
        if self.busy:
            self.profit_save_timer=self.root.after(150,self.save_profit_goal);return
        value=self.expected_profit.get()
        self.submit(lambda:self.controller.set_profit_goal(value),self.render,'正在保存预盈联动设置……')

    def profit_distribution(self):
        from profit_plan import plan
        data=plan(self.expected_profit.get())
        window=getattr(self,'profit_window',None)
        if window is not None and window.winfo_exists():
            window.event_generate('<<ProfitClose>>');return
        from tkinter import Toplevel
        from tkinter import ttk
        window=Toplevel(self.root);self.profit_window=window
        window.title('预盈分布');window.transient(self.root)
        def update(*_):
            try:data=plan(self.expected_profit.get())
            except (ValueError,ArithmeticError):return
            for widgets,row in zip(cells,data['rows']):
                for widget,key in zip(widgets,('count','extra','total')):widget.configure(text=str(row[key]))
        for col,title in enumerate(('下分口数','本档新增','累计虚增')):
            ttk.Label(window,text=title).grid(row=0,column=col,padx=14,pady=6)
        cells=[]
        for index,row in enumerate(data['rows'],1):
            widgets=[]
            for col,key in enumerate(('count','extra','total')):
                w=ttk.Label(window,text=str(row[key]));w.grid(row=index,column=col,padx=14,pady=6);widgets.append(w)
            cells.append(widgets)
        token=self.expected_profit.trace_add('write',update)
        def close():
            self.expected_profit.trace_remove('write',token);window.destroy()
        window.protocol('WM_DELETE_WINDOW',close)
        window.bind('<<ProfitClose>>',lambda e:close())
        window.bind('<Destroy>',lambda e:self.expected_profit.trace_remove('write',token) if e.widget is window and token in [t[1] for t in self.expected_profit.trace_info()] else None)
        ttk.Button(window,text='收起',command=close).grid(row=5,column=0,columnspan=3,pady=8)

    def refresh(self):
        if not self.controller:return
        def task():return self.controller.snapshot(),self.controller.batch_rows()
        def done(result):self.render(result[0]);self.render_rows(result[1])
        self.submit(task,done,'正在读取已保存统计……')

    def render_rows(self,data):
        # Preserve the first visible row instead of automatically jumping
        # to the last recorded B/P hand after every save or refresh.
        old_ids=self.tree.get_children()
        # yview includes visual scroll-padding even though get_children does not.
        old_total=len(self.tree.physical_children()) if hasattr(self.tree,'physical_children') else len(old_ids)
        old_fraction=self.tree.yview()[0] if old_ids else 0.0
        old_top=min(old_total-1,max(0,round(old_fraction*old_total))) if old_ids else 0
        old_selected=set(self.tree.selection()) if old_ids else set()
        self.row_by_id={str(row['id']):row for row in data['rows']}
        self.batch.set(str(data['batch']));self.tree.delete(*old_ids)
        for row in data['rows']:
            values=[row[k] for k in ('count','result','bet','profit','round','round_diff','round_profit','history_profit','funds','end')]
            for index in (2,3,6,7,8):
                if values[index] is not None and values[index]!='':values[index]=format(Decimal(str(values[index])),'.2f')
            self.tree.insert('', 'end',iid=str(row['id']),values=values,tags=(row['result'],))
        if hasattr(self.tree,'update_scroll_padding'):self.tree.update_scroll_padding()
        new_ids=self.tree.get_children()
        if new_ids:
            # Never auto-jump to the latest result, even with only one entry.
            total=len(self.tree.physical_children()) if hasattr(self.tree,'physical_children') else len(new_ids)
            self.tree.yview_moveto(min(old_top,total-1)/total)
            keep=[iid for iid in new_ids if iid in old_selected]
            if keep:self.tree.selection_set(keep)

    def record(self,result):
        if not self.controller:return
        bet=self.bet.get();manual=self.manual.get();goal=self.expected_profit.get()
        current=[v.get() for v in self.tiers['current']];history=[v.get() for v in self.tiers['history']]
        def task():
            if str(self.controller.profit_goal())!=str(goal):self.controller.set_profit_goal(goal)
            self.controller.set_tiers(current,history)
            return self.controller.record(result,bet,manual),self.controller.batch_rows()
        def done(data):
            if result in ('B','P'):self.manual.set(False)
            self.render(data[0]);self.render_rows(data[1])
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

    def edit_virtual_total(self):
        if not self.controller or self.busy:return
        from tkinter.simpledialog import askstring
        value=self.view['virtual']['target'] if hasattr(self,'view') else '0'
        new=askstring('修改本回合虚拟追加','修改当前有效追加总额（不是另追加）。旧总额 '+str(value)+' 元。填0可清零；更改前将完整备份。',initialvalue=str(value),parent=self.root)
        if new is None:return
        try:
            requested=amount(new)
            if requested<0:raise ValueError('虚拟追加总额不能小于0')
        except ValueError as error:self.messagebox.showerror('请检查金额',str(error));return
        if not self.messagebox.askyesno('确认修改虚拟追加','将本回合当前合计从 '+str(value)+' 元改成 '+str(requested)+' 元，原来多笔追加可能按最新顺序调整。真实下注和账户余额不变。确认后先备份并重新计算全部参考？',parent=self.root):return
        self.submit(lambda:self.controller.set_virtual_total(requested),self.render,'正在备份并更正本回合虚拟追加……')

    def zero_virtual_total(self):
        if not self.controller or self.busy:return
        target=self.view['virtual']['target'] if hasattr(self,'view') else '0'
        if Decimal(str(target))==0:self.messagebox.showinfo('虚拟追加','本回合追加已经是0元');return
        if not self.messagebox.askyesno('清零本回合虚拟追加','确认把本回合有效虚拟追加总额 '+str(target)+' 元改成0吗？这是撤销本回合全部有效虚拟利润，真实下注不变；操作前会备份。',parent=self.root):return
        self.submit(lambda:self.controller.set_virtual_total(0),self.render,'正在备份并清零本回合虚拟追加……')

    def reset_virtual(self):
        if self.messagebox.askyesno('重新做盘','仅重开虚拟做盘，保留真实资金、庄闲差和全部历史。继续？'):
            self.submit(lambda:self.controller.reset_virtual(),self.render,'正在备份并重新做盘……')

    def virtual_history(self):
        from desktop_history_ui import detail_history
        detail_history(self,'virtual')

    def backup(self):
        if self.controller and not self.busy:
            directory=self.filedialog.askdirectory(title='完整备份：可选择U盘；取消则保存到默认备份目录')
            self.submit(lambda:self.controller.backup_now(directory or None),lambda r:self.notice.set('备份已恢复验证：'+r['path']),'正在完整备份并解压核对全部历史、设置和虚拟追加……')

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

    def import_complete(self,choose=False):
        if not self.controller or self.busy:return
        from complete_transfer import legacy_source,import_complete
        selected=None if choose else legacy_source()
        if selected is None:
            selected=self.filedialog.askopenfilename(title='完整导入：选择旧版备份或数据文件',filetypes=[('完整数据','*.zip *.sqlite *.db *.json'),('所有文件','*.*')])
        if not selected:return
        if not self.messagebox.askyesno('完整导入确认','来源：'+str(selected)+'\n请先保存并关闭来源版本。\n将以所选旧版数据整体接续，不合并、不重复追加。\n先自动备份本版当前数据，再核对所有记录、资金、虚拟追加和设置；失败保留原数据。\n是否继续？'):return
        old=self.controller
        outcome={}
        def operation():outcome.update(import_complete(old.workspace,selected))
        def finished(data):
            self.replaced(data)
            if not data[3]:
                text='数据已一致，无需重复导入。' if outcome.get('status')=='already_current' else '完整导入核对通过，可以接着记录。'
                self.notice.set(text)
                self.messagebox.showinfo('完整导入',text)
        self.submit(lambda:replace_history_controller(old,operation),finished,'正在完整导入：自动备份、核对全部数据，请等待……')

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
        def lookup():
            row=self.controller.ledger.store.db.execute('SELECT id FROM events WHERE global_count=? AND valid=1',(count,)).fetchone()
            if not row:raise ValueError('没有找到该口，请核对当前历史编号')
            return row[0]
        def found(eid):
            from desktop_history_ui import begin
            patch={'a':result}
            if stake is not None:patch['b']=stake
            begin(self,{eid:patch},reason='按口号更正（与选中口使用同一安全流程）')
        self.submit(lookup,found,'正在定位历史记录……')

    def query_batch(self):
        if not self.controller:return
        try:batch=int(self.batch.get())
        except ValueError:self.messagebox.showerror('查询','请输入批次数字');return
        self.submit(lambda:self.controller.batch_rows(batch),self.render_rows,'正在查询历史批次……')

    def turnover(self):
        from turnover_periods import show
        show(self)

    def toggle_turnover(self):
        window=getattr(self,'turnover_window',None)
        if window is not None and window.winfo_exists() and window.state()!='withdrawn':
            self.turnover_hide()
        else:self.turnover()

    def overview(self):
        from desktop_history_ui import summary_window
        summary_window(self)

    def rounds(self):
        from desktop_history_ui import detail_history
        detail_history(self,'rounds')

    def export(self):
        if not self.controller:return
        path=self.filedialog.asksaveasfilename(title='导出全部庄闲历史',defaultextension='.csv',filetypes=[('CSV','*.csv')])
        if path:self.submit(lambda:self.controller.export(path),lambda n:self.notice.set('已导出 '+str(n)+' 条历史记录'),'正在导出历史，原始记录保持不变……')

    def select_all(self):
        if hasattr(self.tree,'selection_set'):self.tree.selection_set(self.tree.get_children())
        return 'break'

    def edit_selected(self):
        from desktop_history_ui import edit_selected
        edit_selected(self)

    def delete_selected(self):
        from desktop_history_ui import delete_selected
        delete_selected(self)

    def undo_recent(self):
        from desktop_history_ui import undo_recent
        undo_recent(self)

    def graph(self):
        if not self.controller:return
        window=self.tk.Toplevel(self.root);window.title('已记录数据走势图');window.geometry('1050x650')
        choices={'当前回合庄闲差':'current_diff','历史庄闲差':'history_diff','回合真实盈亏':'round_profit','历史累计盈亏':'history_profit','总资金':'funds','手动区间庄闲差':'manual_diff','已结算回合盈亏':'settled_profit','已结算回合资金':'settled_funds','回合庄胜率回归（%）':'current_rate','历史庄胜率回归（%）':'history_rate','原版当前回合盈亏（归零为0）':'original_round_profit','最近30局·各局结算盈亏':'recent_settled_profit','最近30局·历史累计盈亏（双线）':'recent_settled_history'}
        selected=self.tk.StringVar(value='总资金');bar=self.ttk.Frame(window);bar.pack(fill='x',padx=10,pady=10)
        self.ttk.Combobox(bar,textvariable=selected,values=list(choices),state='readonly',width=24).pack(side='left')
        canvas=self.tk.Canvas(window,bg='white',width=1020,height=540);canvas.pack(fill='both',expand=True,padx=10)
        self.ttk.Label(window,text='使用实际口号；资金存取在同一口号处显示资金跳变，不增加庄闲口数。较多数据保留区间首尾与极值；空白和预览不入账。',wraplength=1000).pack()
        def draw(data,title):
            points,comparison=data if isinstance(data,tuple) else (data,None)
            if not window.winfo_exists():return
            from chart_render import draw as render_chart
            render_chart(canvas,points,title,self.view['virtual']['initial'] if choices[title] in ('funds','settled_funds') else None,choices[title] in ('current_rate','history_rate'),comparison)
            window.last_points=data;window.last_title=title
        def load():
            if not window.winfo_exists():return
            if self.busy:self.root.after(150,load);return
            title=selected.get();series=choices[title]
            self.submit(lambda:(self.controller.chart('recent_settled_profit'),self.controller.chart('recent_settled_total')) if series=='recent_settled_history' else self.controller.chart(series),lambda points:draw(points,title),'正在读取真实曲线数据……')
        self.chart_windows=getattr(self,'chart_windows',[])+[(window,load)]
        canvas.bind('<Configure>',lambda e:draw(window.last_points,window.last_title) if hasattr(window,'last_points') else None)
        self.ttk.Button(bar,text='显示曲线',command=load).pack(side='left',padx=10);load()

    def close(self):
        if self.busy or getattr(self,'history_pending',False):self.notice.set('正在保存或核对，请等待当前操作完成后再退出。');return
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
                    assert app.view['funds']=='2140.00'
                    from unittest.mock import patch
                    with patch('tkinter.filedialog.askdirectory',return_value=str(Path(data)/'portable-backups')):app.backup()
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
                elif stage[0]==9:
                    canvases=[child for window in root.winfo_children() for child in window.winfo_children() if child.winfo_class()=='Canvas']
                    assert canvases and any(canvas.find_all() for canvas in canvases)
                    app.turnover()
                elif stage[0]==10:
                    assert app.turnover_window.state()=='normal' and len(app.turnover_tree.get_children())==3
                    app.toggle_turnover()
                elif stage[0]==11:
                    assert app.turnover_window.state()=='withdrawn'
                    app.turnover()
                else:
                    assert app.turnover_window.state()=='normal' and len(app.turnover_tree.get_children())==3
                    app.turnover_hide()
                    root.destroy=lambda:finish('passed');app.close();return
                stage[0]+=1;root.after(100,drive)
            except Exception as error:finish('failed',repr(error))
        root.after(100,drive);root.mainloop();return exitcode[0]
    # The v0.5.2 derivative MUST NOT open or modify v0.5.1's live records.
    # Only the startup data directory differs; all financial algorithms are unchanged.
    import os
    isolated=args.data_directory or str(Path(os.environ.get('LOCALAPPDATA',str(Path.home()/'AppData'/'Local')))/'ZhiDaZhuang16-ProfitOther-20261027')
    Desktop(root,isolated);root.mainloop();return 0

if __name__=='__main__':sys.exit(main())



