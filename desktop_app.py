from statistics_display import capacity_text
"""Desktop development candidate. Native Windows visual acceptance pending."""
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from display_rounding import whole,ledger_amount
from pathlib import Path
import argparse,json,sys,tempfile,time
sys.path.insert(0,str(Path(__file__).resolve().parent/'core'))
from app_controller import Controller,amount
from upgrade_core import Workspace
from health_check import check_database
from version_policy import APP_VERSION,RELEASE_RECORD_LIMIT,APP_NAME,EXCEL_STANDARD

def quick_virtual_preview(virtual,added):
    """Read-only money summary for the asset-side shortcut; no bookkeeping mutation."""
    amount(added,positive=True)
    addition=Decimal(str(added).strip())
    manual=Decimal(str(virtual['manual_added']))
    automatic=Decimal(str(virtual['auto_added']))
    combined=Decimal(str(virtual['combined_added']))
    # Only the manual part changes; automatic stays exactly as already booked.
    return {'addition':addition,'manual':manual,'automatic':automatic,
            'combined':combined,'manual_after':manual+addition,
            'combined_after':combined+addition}


def desktop_controller(directory):
    controller=Controller(directory)
    from turnover_periods import initialize
    initialize(controller.ledger.store.db)
    from edition import DIRECTION
    existing=controller.modification.settings()['direction']
    if existing!=DIRECTION and controller.ledger.store.status()['count']:
        controller.close(False)
        raise ValueError('此账本属于另一投注方向，请使用对应软件打开；原数据保留')
    with controller.ledger.store.db:
        controller.ledger.store.db.execute("UPDATE modification_settings SET value=? WHERE key='direction'",(DIRECTION,))
    controller.desktop_preferences=dict(controller.ledger.store.db.execute("SELECT key,value FROM configuration WHERE key IN ('preview.amount','preview.direction')"))
    return controller

def boot(directory,auto_import=None):
    first_launch=not (Path(directory)/'active.json').exists()
    workspace=Workspace(directory);workspace.upgrade_to_current()
    controller=desktop_controller(workspace.root)
    if auto_import is None:auto_import=Path(directory).resolve()==default_edition_directory().resolve()
    if auto_import:
        from startup_transfer import automatically_continue
        controller=automatically_continue(controller,first_launch,desktop_controller)
    return controller

def startup_snapshot(controller):
    view = controller.snapshot()
    rows = controller.batch_rows()
    if not rows['rows'] and rows['batch'] > 1:
        rows = controller.batch_rows(rows['batch'] - 1)
    return view, rows


def boot_with_snapshot(directory):
    controller = boot(directory)
    try:
        return controller, *startup_snapshot(controller)
    except Exception:
        controller.close(False)
        raise


def replace_history_controller(old,operation):
    error=None
    try:old.close(False);operation()
    except Exception as problem:error=str(problem)
    try:
        replacement=desktop_controller(old.workspace.root)
        return replacement,replacement.snapshot(),replacement.batch_rows(),error
    except Exception as problem:
        return None,None,None,(error+'；' if error else '')+'数据库未能重新打开：'+str(problem)

def default_edition_directory():
    """43 uses an isolated real SQLite profile, separate by edition and version."""
    from edition import PROFILE
    from storage_policy import local_data_directory
    return local_data_directory().with_name(PROFILE)


def current_round_average_display(current_assets, real_profit):
    """Format the real funding-round result per net Banker/Player hand."""
    from core.asset_stats_148 import number
    if not current_assets:
        return '—','—','本回合平均负：—'
    net_hands=current_assets['banker']-current_assets['player']
    count=f'{net_hands:+d}' if net_hands else '0'
    average=real_profit/abs(net_hands) if net_hands else None
    detail_value=number(average) if average is not None else '—'
    detail=f'本回合真实净盈亏 {number(real_profit)} ÷ 盈亏口数绝对值 {abs(net_hands)} = {detail_value}'
    return whole(average),count,detail


class Desktop:
    def __init__(self,root,directory=None):
        from desktop_layout import build
        build(self,root,directory if directory is not None else default_edition_directory())

    def set_actions(self):
        if getattr(self,'ui_closed',False):return
        ready=not self.busy and self.controller is not None and not getattr(self.controller,'closed',False) and not getattr(self,'history_pending',False)
        # Popup controls may have been destroyed by closing an auxiliary window.
        # Skip stale Tk widgets instead of aborting the next save/record.
        self.action_widgets=[widget for widget in self.action_widgets if widget.winfo_exists()]
        self.edit_widgets=[(widget,normal) for widget,normal in self.edit_widgets if widget.winfo_exists()]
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

    def started(self,data):
        controller, view, rows = data
        self.controller=controller
        self.load_preferences(controller)
        self.render(view)
        self.render_rows(rows, startup=True)
        self.show_startup_import()

    def load_preferences(self,controller):
        preferences=getattr(controller,'desktop_preferences',{})
        self.suppress_live=True
        self.bet.set(preferences.get('preview.amount','15'));self.direction.set(preferences.get('preview.direction','庄'))
        self.suppress_live=False

    def refresh_idle_asset(self):
        """Refresh only the separately persisted, display-only two-hour copy."""
        if not hasattr(self,'view') or not hasattr(self,'idle_asset_snapshot'):return
        try:
            retained=self.idle_asset_snapshot.observe(self.view['funds'])
            self.idle_asset_text.set(whole(retained) if retained is not None else '—')
            self.idle_asset_status.set('未存盘' if self.idle_asset_snapshot.last_error else '')
        except (ValueError,TypeError,ArithmeticError):
            # Never block account updates because of an optional status box.
            self.idle_asset_status.set('读取失败')

    def refresh_commission(self):
        if not hasattr(self,'view'):return
        if hasattr(self,'small_round_ui'):
            self.small_round_ui.render_commission(self.view.get('commission'))
        if hasattr(self,'daily_close_ui'):
            self.daily_close_ui.observe_commission()

    def replaced(self,data):
        self.controller=data[0]
        if self.controller:
            self.load_preferences(self.controller);self.render(data[1]);self.render_rows(data[2])
        else:self.notice.set('录入已停止，数据库尚未能重新打开，原文件已保留。')
        if data[3]:self.messagebox.showerror('操作未完成，原历史已保留',data[3])

    def render(self,view):
        finance_only = view.get('finance_only_record', False)
        self.suppress_live=True;self.view=view;s=view['state']
        if not finance_only:
            self.six_model_ui.update(view.get('six_model'),view['modification']['current'],view.get('three_bead_road'))
        self.notice.set(view.get('warning') or ('本口已保存，但本批归档/校验未成功；当前记录保留，已停止继续录入。请重试备份：'+view['backup'].get('error','') if view['backup_blocked'] else '记录已自动保存。开发验收版：Windows 10实机验收尚未完成。'))
        if not finance_only:
            self.pattern_entry_ui.update(self.six_model_ui.visible_graph_models(view.get('six_model'), view.get('pattern_entry', ())))
            # 210: one sound per new hand that shows a buy point (display only).
            from entry_sound_210 import EntryChime, ring
            chime=getattr(self,'entry_chime',None)
            if chime is None:chime=self.entry_chime=EntryChime()
            panel=getattr(self,'strength_panel',None)
            enabled=getattr(panel,'entry_sound_enabled',None)
            if chime.should_ring(s.get('S'),self.six_model_ui.compact_bank_caption.get(),
                                 self.six_model_ui.compact_player_caption.get()) and (enabled is None or enabled.get()):
                ring(self.root)
        # 213: a 0.2 entry is excluded from buy-point signals only. It still
        # changes real money, so every money-linked panel and chart redraws
        # at once (previously they waited for the next normal hand).
        if hasattr(self,'small_round_ui'):self.small_round_ui.render(view.get('small_round'))
        self.refresh_commission()
        if hasattr(self, 'daily_capital_curves'):
            self.daily_capital_curves.refresh_open_windows()
        stats=view.get('asset_statistics',{})
        current_assets=stats.get('current') or {}
        self.current_code_hole.render(stats.get('current'))
        if hasattr(self,'real_average_loss_text'):
            real_profit=Decimal(view['modification']['current']['money_profit'])
            average, net_hands, detail=current_round_average_display(current_assets,real_profit)
            self.real_average_loss_text.set(average)
            self.real_round_net_hands_text.set(net_hands)
            self.real_average_loss_detail.set(detail)
        if hasattr(self,'history_asset_stats'):self.history_asset_stats.render(stats.get('history'))
        from edition import DIRECTION
        for side in ('current','history'):
            current=side=='current';count=s['G'] if current else s['S'];banker=s['H'] if current else s['J']
            wins=count-banker if DIRECTION=='P' else banker
            values={'count':count,'bp':str(wins)+' / '+str(count-wins),'rate':whole(Decimal(wins)/count*100)+'%' if count else '—',
                    'diff':(-int(s['F'] if current else s['K'])) if DIRECTION=='P' else (s['F'] if current else s['K']),'profit':view['virtual']['combined_profit'] if current else s['L'],
                    'average':view['display'][side]['average'],'interval':view['display'][side]['text']}
            for key,value in values.items():self.sides[side][key].set(whole(value) if key in ('profit','average') else str(value))
            for variable,value in zip(self.tiers[side],view['tiers'][side]):variable.set(str(value))
        v=view['virtual']
        # Read-only top-bar display; uses the original combined virtual amount.
        if hasattr(self,'virtual_added_text'):
            self.virtual_added_text.set(whole(v['combined_added']))
        if hasattr(self,'virtual_asset_reference'):
            self.virtual_asset_reference.set('虚拟资产（仅参考）：'+whole(v['combined_assets']))
        # Only the auto/manual breakdown appears in the compact grey
        # dashboard. The existing asset lines below show the combined total.
        # These are projections of the same recorded amounts, not extra entries.
        # The same two projections are also available for the accounting
        # details and native tests. They are NOT new ledger entries.
        if hasattr(self,'auto_goal_total'):
            self.auto_goal_total.set('自动累计追加：'+whole(v['auto_added'])+'元')
            self.auto_goal_manual.set('手动追加：'+whole(v['manual_added'])+'元')
        # The main asset lines show the integrated virtual reference. The
        # "运营自动追加" box above explains the same amount in its four
        # stages: it is a breakdown, never an extra addition.
        # Keep original session-only virtual values available in the controller
        # and existing virtual session history/restart behavior.
        if hasattr(self,'profit_indicator'):self.profit_indicator.configure(
            foreground='#c92336' if Decimal(v['combined_profit'])<0 else '#111111')
        self.fund_text.set('本回合账户资产：'+whole(view['funds'])+
                           '\n初始账户资产：'+whole(v['initial'])+
                           '\n本回合最大动用资产：'+whole(view['modification']['current']['max_assets'])+
                           '\n本回合虚拟追加：'+whole(v['combined_added'])+
                           '\n自动／手动追加：'+whole(v['auto_added'])+' / '+whole(v['manual_added'])+
                           '\n手动虚拟增加：'+
                           '\n账户回合实盈亏：'+whole(s['I'])+
                           '\n做盘虚拟盈亏：'+whole(v['combined_profit']))
        # Observing real funds never writes to the ledger and never changes any calculation.
        if hasattr(self,'idle_asset_snapshot'):self.refresh_idle_asset()
        # Display-only additions in the two folding views; all original money math stays intact.
        money_stats=view['modification']['current']
        if hasattr(self,'downwind_peak_text'):
            peak=money_stats['money_max_downwind']
            if peak<0:side='闲' if DIRECTION=='B' else '庄'
            elif peak>0:side='庄' if DIRECTION=='B' else '闲'
            else:side=''
            self.downwind_peak_text.set('本回合最大下风：'+(side+'多'+str(abs(peak))+'口' if peak else '0口'))
            self.upwind_peak_text.set('本回合最大上风：'+('庄' if DIRECTION=='B' else '闲')+'多'+str(money_stats['money_max_upwind'])+'口')
            self.downwind_hands_text.set('本回合已打口数：'+str(money_stats['money_hands'])+'口')
        if hasattr(self,'max_available_text'):
            maximum=money_stats['money_max_capacity']
            self.max_available_text.set(capacity_text(maximum,money_stats['money_max_capacity_details'],money_stats['money_capacity_partial']))
        self.effective_count_text.set('有效口数：'+str(s['S'])+' / '+str(view['record_limit']))
        self.batch.set(str(view['input_batch']))
        disabled=view['backup_blocked'] or s['S']>=view['record_limit']
        for button in self.record_buttons:button.configure(state='disabled' if disabled else 'normal')
        self.suppress_live=False;self.live_calculation()
        if hasattr(self,'modification_ui'):self.modification_ui.render(view['modification'])
        if not finance_only:
            self.strength_panel.render(view['strength'])
            self.region_stats_panel.render(view['strength']['short_banker_region'])
        stock_chart = getattr(self, "stock_kline_window", None)
        if stock_chart is not None and stock_chart.alive():
            stock_chart.on_main_refresh(view)
        if hasattr(self,'feature_hubs'):self.feature_hubs.refresh()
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
            state=self.view['strategy_state']
            for side in ('current','history'):
                values=[amount(value.get()) for value in self.tiers[side]]
                data=interval(state,values,side=='current')
                self.sides[side]['average'].set(whole(data['average']));self.sides[side]['interval'].set(data['text'])
                if hasattr(self,'tier_text'):self.tier_text[side].set('－'.join(str(v) for v in values[:3])+' // '+str(values[3]))
            p=preview(state,amount(self.bet.get() if self.bet.get().strip() else 0),self.direction.get())
            self.preview_text.set('预览不计入真实资金：假如赢后历史盈亏 '+whole(p['I7'])+'，假如输后 '+whole(p['K7'])+'；当前加权平均负口盈亏：赢 '+whole(p['B5'])+'，输 '+whole(p['B6']))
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
                    self.win_preview.set('假如赢：'+whole(win_round)+'　平均：'+whole(p['B5']))
                    self.loss_preview.set('假如输：'+whole(loss_round)+'　平均：'+whole(p['B6']))
                    # Keep historical what-if profit and average on the right
                    # in rows aligned with the two left current-round outcomes.
                    self.win_history_preview.set('历史盈亏：'+whole(p['I7'])+'　历史平均：'+whole(p['I9']))
                    self.loss_history_preview.set('历史盈亏：'+whole(p['K7'])+'　历史平均：'+whole(p['K9']))
                    for kind,total,avg,htotal,havg in (
                        ('win',whole(win_round),whole(p['B5']),whole(p['I7']),whole(p['I9'])),
                        ('loss',whole(loss_round),whole(p['B6']),whole(p['K7']),whole(p['K9']))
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
            if hasattr(self,'modification_ui'):self.modification_ui.live()
        except ValueError:
            if hasattr(self,'win_preview'):
                self.win_preview.set('假如赢：输入金额或注码无效')
                self.loss_preview.set('假如输：请检查输入，尚未记账')
                self.win_history_preview.set('假如赢：—')
                self.loss_history_preview.set('假如输：—')
                for kind in ('win','loss'):
                    for group in (self.preview_totals,self.preview_averages,self.history_totals,self.history_averages):
                        group[kind].set('—')

    def refresh(self):
        if not self.controller:return
        def task():return self.controller.snapshot(),self.controller.batch_rows()
        def done(result):
            self.render(result[0]);self.render_rows(result[1])
            self.show_startup_import()
        self.submit(task,done,'正在读取已保存统计……')

    def show_startup_import(self):
        info=getattr(self.controller,'startup_import_result',None)
        if info and not getattr(self,'startup_import_shown',False):
            self.notice.set('已自动接续旧版账本：'+info['source']+'；有效口数 '+str(info['count']))
            self.startup_import_shown=True

    def render_rows(self,data,*,startup=False):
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
        from edition import DIRECTION
        from result_symbols import result_symbol
        if hasattr(self,'pnl_organizer'):self.pnl_organizer.prepare(data['rows'], data.get('organizer_history'))
        for row in data['rows']:
            values=[row[k] for k in ('count','result','bet','profit','round','round_diff','round_profit','history_profit','funds','end')]
            values[1]=result_symbol(values[1],DIRECTION)
            for index in (2,3,6,7,8):
                if values[index] is not None and values[index]!='':values[index]=(ledger_amount if index in (2,3) else whole)(values[index])
            # UI-only column: insert it AFTER the original 10 ledger values have been formatted.
            values.insert(4,self.pnl_organizer.formatted_for(row['id']) if hasattr(self,'pnl_organizer') else '')
            self.tree.insert('', 'end',iid=str(row['id']),values=values,tags=(values[1],))
        if hasattr(self.tree,'update_scroll_padding'):self.tree.update_scroll_padding()
        new_ids=self.tree.get_children()
        if new_ids:
            total=len(self.tree.physical_children()) if hasattr(self.tree,'physical_children') else len(new_ids)
            if startup:
                self.tree.yview_moveto(0)
                first, last = self.tree.yview()
                visible = max(1, round((last - first) * total))
                self.tree.yview_moveto(max(0, len(new_ids) - visible) / total)
                self.tree.see(new_ids[-1])
            else:
                self.tree.yview_moveto(min(old_top,total-1)/total)
            keep=[iid for iid in new_ids if iid in old_selected]
            if keep:self.tree.selection_set(keep)

        if hasattr(self,'pnl_organizer'):
            self.pnl_organizer.schedule_draw()

    def adjust_quick_result(self, won, value):
        if not self.controller:return
        def done(view):
            self.render(view)
            for field in self.quick_result_fields:
                field.set('')
        return self.submit(lambda:self.controller.adjust_quick_result(won,value),
                           done,'正在保存盈亏调整……')

    def record(self,result):
        if not self.controller:return
        bet=self.bet.get()
        manual=self.manual.get();goal=self.expected_profit.get()
        bet_source=self.six_model_ui.selected_source
        entry_rules_206=self.six_model_ui.rules_206
        current=[v.get() for v in self.tiers['current']];history=[v.get() for v in self.tiers['history']]
        from edition import DIRECTION
        from result_symbols import actual_result
        actual=actual_result(result,DIRECTION)
        def task():
            self.controller.set_tiers(current,history)
            self.controller.modification.set('current.goal',goal)
            return self.controller.record(actual,bet,manual,bet_source=bet_source,
                                          entry_rules_206=entry_rules_206),self.controller.batch_rows()
        def done(data):
            if result in ('B','P'):self.manual.set(False)
            self.render(data[0]);self.render_rows(data[1])
        return self.submit(task,done,'正在保存该口，并检查批次备份……')

    def preview(self):
        if not self.controller:return
        value=self.bet.get();direction=self.direction.get()
        current=[v.get() for v in self.tiers['current']];history=[v.get() for v in self.tiers['history']]
        def done(view):
            self.render(view);p=view['display']['preview']
            self.preview_text.set('预览不计入真实资金：假如赢后历史盈亏 '+whole(p['I7'])+'，假如输后 '+whole(p['K7'])+'；当前加权平均负口盈亏：赢 '+whole(p['B5'])+'，输 '+whole(p['B6']))
        def task():self.controller.set_tiers(current,history);return self.controller.save_preview(value,direction)
        self.submit(task,done,'正在计算预览……')

    def save_tiers(self):
        if not self.controller or self.busy:return
        current=[v.get() for v in self.tiers['current']];history=[v.get() for v in self.tiers['history']]
        value=self.bet.get();direction=self.direction.get()
        def task():self.controller.set_tiers(current,history);return self.controller.save_preview(value,direction)
        self.submit(task,self.render,'正在保存设置并更新动态计算……')

    def show_asset_source(self):
        if not hasattr(self,'view'):return
        view=self.view;s=view['state']
        self.messagebox.showinfo('本回合账户资产｜计算来源',
            '初始账户资产：'+whole(view['virtual']['initial'])+
            '\n全部历史真实盈亏：'+whole(s['L'])+
            '\n累计存取款净额：'+whole(s['V'])+
            '\n当前账户资产：'+whole(view['funds'])+
            '\n\n账户资产＝初始资金＋全部历史真实盈亏＋累计存取款净额。'+
            '\n本回合盈亏只是历史盈亏的一部分；虚拟追加和“已借”备忘不计入账户资产。',parent=self.root)

    def cash(self):
        from tkinter.simpledialog import askstring
        value=askstring('资金存取','存入填正数，取出填负数：',parent=self.root)
        if value is not None:self.submit(lambda:self.controller.record(None,cash=value),self.render,'正在保存资金存取……')

    def initial(self):
        from tkinter.simpledialog import askstring
        value=askstring('初始账户资产','修改将等额调整真实账户资金，不改变历史下注盈亏；程序先备份：',parent=self.root)
        if value is not None:self.submit(lambda:self.controller.set_initial(value),self.render,'正在设置初始资金……')

    def quick_add_virtual(self):
        """Open one compact right-panel popup for a NEW manual virtual addition."""
        if self.busy or not self.controller or not hasattr(self,'view'):return
        if self.view.get('backup_blocked'):
            self.messagebox.showerror('暂不能追加','请先完成备份恢复核对，原账本未修改。',parent=self.root)
            return
        existing=getattr(self,'quick_virtual_dialog',None)
        if existing and existing.winfo_exists():
            existing.lift();existing.focus_force();return
        v=dict(self.view['virtual'])
        dialog=self.tk.Toplevel(self.root)
        self.quick_virtual_dialog=dialog
        dialog.title('手动虚拟追加')
        dialog.transient(self.root)
        dialog.resizable(False,False)
        dialog.geometry('355x255')
        frame=self.ttk.Frame(dialog,padding=14)
        frame.pack(fill='both',expand=True)
        self.ttk.Label(frame,text='手动虚拟追加',font=('Microsoft YaHei',12,'bold')).pack(anchor='w')
        self.ttk.Label(frame,text='当前手动累计：'+str(v['manual_added'])+' 元').pack(anchor='w',pady=(7,0))
        self.ttk.Label(frame,text='自动累计：'+str(v['auto_added'])+' 元（不变）').pack(anchor='w')
        row=self.ttk.Frame(frame);row.pack(fill='x',pady=(9,0))
        self.ttk.Label(row,text='本次增加金额（元）：').pack(side='left')
        entered=self.tk.StringVar(value='100')
        self.quick_virtual_amount=entered
        entry=self.ttk.Entry(row,textvariable=entered,width=14,justify='right')
        entry.pack(side='left',fill='x',expand=True)
        preview=self.tk.StringVar()
        self.quick_virtual_preview_text=preview
        self.ttk.Label(frame,textvariable=preview,justify='left',wraplength=320).pack(anchor='w',pady=(9,0))
        self.ttk.Label(frame,text='仅增加虚拟做盘目标，不改变真实账户余额。',foreground='#676767',wraplength=320).pack(anchor='w',pady=(5,0))
        actions=self.ttk.Frame(frame);actions.pack(side='bottom',fill='x',pady=(7,0))
        def close(event=None):
            if dialog.winfo_exists():dialog.destroy()
        self.ttk.Button(actions,text='取消',command=close).pack(side='right',padx=(6,0))
        def confirm(event=None):
            try:projected=quick_virtual_preview(v,entered.get())
            except ValueError as error:
                self.messagebox.showerror('请检查金额',str(error),parent=dialog);return
            close()
            self.submit(lambda:self.controller.append_virtual(str(projected['addition'])),
                        self.render,'正在保存手动虚拟追加并更新动态计算……')
        save=self.ttk.Button(actions,text='确认追加',command=confirm)
        save.pack(side='right')
        def update_preview(*_):
            try:
                projected=quick_virtual_preview(v,entered.get())
                preview.set('追加后手动累计：'+whole(projected['manual_after'])+
                            ' 元\n追加后虚拟总额：'+whole(projected['combined_after'])+' 元')
                save.configure(state='normal')
            except (ValueError,KeyError):
                preview.set('请输入大于0且最多两位小数的金额。')
                save.configure(state='disabled')
        entered.trace_add('write',update_preview);update_preview()
        dialog.bind('<Return>',lambda e:confirm() if str(save.cget('state'))=='normal' else 'break')
        dialog.bind('<Escape>',close)
        entry.focus_set();entry.selection_range(0,'end')
        dialog.grab_set()

    def append_virtual(self):
        from tkinter.simpledialog import askstring
        value=askstring('手动虚拟利润逐笔追加','本笔手动追加金额（预盈自动分档不在这里重复输入；不进入真实资金）：',parent=self.root)
        if value is not None:self.submit(lambda:self.controller.append_virtual(value),self.render,'正在登记虚拟目标并更新动态计算……')

    def choose_virtual_total(self, event=None):
        if not self.controller or self.busy:return
        menu = self.dashboard_virtual_menu
        menu.tk_popup(event.x_root, event.y_root)
        menu.grab_release()

    def edit_auto_virtual_total(self):
        self._set_auto_virtual_total()

    def zero_auto_virtual_total(self):
        self._set_auto_virtual_total(zero=True)

    def _set_auto_virtual_total(self, zero=False):
        if not self.controller or self.busy:return
        from tkinter.simpledialog import askstring
        current = self.view['virtual']['auto_added']
        value = '0' if zero else askstring(
            '修改自动虚拟追加', '输入本回合自动追加金额。填 0 清零。',
            initialvalue=current, parent=self.root,
        )
        if value is None:return
        try:
            requested = amount(value)
            if requested < 0:raise ValueError('自动虚拟追加不得小于0')
        except ValueError as error:
            self.messagebox.showerror('请检查金额', str(error), parent=self.root)
            return
        if Decimal(str(requested)) == Decimal(current):return
        if self.messagebox.askyesno('确认修改自动虚拟追加',
                f'将本回合自动追加由 {current} 元改为 {requested} 元？保存前会备份。', parent=self.root):
            self.submit(lambda:self.controller.set_auto_virtual_total(requested),
                        self.render, '正在备份并更新自动虚拟追加……')

    def edit_virtual_total(self):
        if not self.controller or self.busy:return
        from tkinter.simpledialog import askstring
        value=self.view['virtual']['manual_added'] if hasattr(self,'view') else '0'
        new=askstring('修改手动虚拟追加','仅修改手动追加累计（不包括运营自动追加）。手动旧额 '+str(value)+' 元。填0仅清零手动部分；更改前完整备份。',initialvalue=str(value),parent=self.root)
        if new is None:return
        try:
            requested=amount(new)
            if requested<0:raise ValueError('手动虚拟追加不得小于0')
        except ValueError as error:self.messagebox.showerror('请检查金额',str(error));return
        if not self.messagebox.askyesno('确认修改手动追加','将本回合手动追加从 '+str(value)+' 元改成 '+str(requested)+' 元。运营自动追加按下风档次保留、不重新计入手动账。真实账户不变。确认先备份并联动重算？',parent=self.root):return
        self.submit(lambda:self.controller.set_virtual_total(requested),self.render,'正在备份并更正本回合虚拟追加……')

    def zero_virtual_total(self):
        if not self.controller or self.busy:return
        target=self.view['virtual']['manual_added'] if hasattr(self,'view') else '0'
        if Decimal(str(target))==0:self.messagebox.showinfo('手动虚拟追加','本回合手动追加已经是0元；运营自动追加不受影响');return
        if not self.messagebox.askyesno('手动追加归零','确认把本回合手动虚拟追加 '+str(target)+' 元清零吗？运营自动分档追加保持不变；真实下注不变。执行前备份。',parent=self.root):return
        self.submit(lambda:self.controller.set_virtual_total(0),self.render,'正在备份并清零本回合虚拟追加……')

    def reset_virtual(self):
        if self.messagebox.askyesno('重新做盘','仅重开虚拟做盘，保留真实资金、庄闲差和全部历史。继续？'):
            self.submit(lambda:self.controller.reset_virtual(),self.render,'正在备份并重新做盘……')

    def show_asset_usage_statistics(self):
        """Read-only, persisted maximum usage history by funding cycle."""
        if not hasattr(self,'view'):return
        data=self.view.get('asset_usage_history') or {}
        window=self.tk.Toplevel(self.root)
        window.title('最大动用资产｜资金回合统计')
        window.geometry('660x400')
        window.transient(self.root)
        frame=self.ttk.Frame(window,padding=10)
        frame.pack(fill='both',expand=True)
        peak=whole(data.get('max_assets','0'))
        self.ttk.Label(frame,
            text='当前第'+str(data.get('current_round','—'))+'资金回合：最大动用资产 '+peak,
            font=('Microsoft YaHei',12,'bold')).pack(anchor='w',pady=(1,6))
        self.ttk.Label(frame,
            text='按本回合实际资产计算，最大值只增不减；点击旁边「结束回合」后归档并从0重新开始。',
            wraplength=610).pack(anchor='w',pady=(0,8))
        cols=('number','max_assets','hands','ending_balance','reason','ended_at')
        titles=('回合号','最大动用资产','已打口数','结束时余额','结束类型','结束日期')
        table=self.ttk.Treeview(frame,columns=cols,show='headings',height=11)
        for c,title in zip(cols,titles):
            table.heading(c,text=title)
            table.column(c,width=112 if c in ('max_assets','ended_at') else 86,anchor='center')
        scroll=self.ttk.Scrollbar(frame,orient='vertical',command=table.yview)
        table.configure(yscrollcommand=scroll.set)
        table.pack(side='left',fill='both',expand=True)
        scroll.pack(side='right',fill='y')
        for row in reversed(data.get('closed',[])):
            end=str(row.get('ended_at','')).replace('T',' ')[:19]
            values=(row.get('number',''),whole(row.get('max_assets',0)),
                    row.get('hands',0),whole(row.get('ending_balance',0)),
                    '手动结束' if row.get('reason')=='manual' else '自动结束',
                    end)
            table.insert('', 'end',values=values)

    def manual_finish_money_round(self):
        """Close the financing cycle without touching real money or the B/P round."""
        if self.busy or not self.controller or not hasattr(self,'view'):return
        stats=self.view['modification']['current']
        if stats.get('money_hands',0)<=0:
            self.messagebox.showinfo('手动结束资金回合','当前资金回合没有新的有效口数，不能重复结束。',parent=self.root)
            return
        from decimal import Decimal as D
        actual=D(stats['money_profit']);target=D(stats['money_goal'])
        remaining=max(D(0),target-actual)
        title='手动结束资金回合'
        text=(f"当前资金回合：第{stats['money_number']}回合\\n"
              f"已记录：{stats['money_hands']}口\\n"
              f"最大真实动用资产：{whole(stats['max_assets'])}\\n"
              f"本回合真实净盈亏：{whole(actual)}\\n"
              f"资金回合目标：{whole(target)}\\n"
              f"尚未追回的目标：{whole(remaining)}\\n\\n"
              "确认提前结束并归入历史吗？\\n"
              "下一资金回合的最大动用资产、资金净盈亏与资金目标将从零计算。\\n"
              "不会删除B/P记录、不会修改真实账户余额，也不会把未实现目标记为盈利。")
        if not self.messagebox.askyesno(title,text,parent=self.root):return
        self.submit(lambda:self.controller.finish_money_round(),self.render,'正在备份并手动结算当前资金回合……')

    def build_selected_context_menu(self,event):
        """Right-click selected real B/P hands for stats, safe edit and delete.

        Existing history correction controls handle backup, review and
        re-calculation; the context menu never edits ledger values directly.
        """
        from interval_selection import summarize,report
        if self.busy or not self.controller:return None
        known=getattr(self,'row_by_id',{})
        hit=str(self.tree.identify_row(event.y) or '')
        if hit not in known:
            # Synthetic scrolling padding is not an editable hand.
            return None
        selected_ids=[str(i) for i in self.tree.selection() if str(i) in known]
        if hit not in selected_ids:
            self.tree.selection_set((hit,))
            selected_ids=[hit]
        if not selected_ids:return None
        data=summarize([known[i] for i in selected_ids])
        content=report(data)
        menu=self.tk.Menu(self.root,tearoff=0)
        menu.add_command(label='区间统计（选中'+str(len(selected_ids))+'口）',state='disabled')
        for line in content.splitlines():menu.add_command(label=line,state='disabled')
        menu.add_separator()
        menu.add_command(label='复制区间统计',command=lambda:self.copy_interval_summary(content))
        menu.add_separator()
        menu.add_command(label='修改所选记录（单口）',
                         state='normal' if len(selected_ids)==1 else 'disabled',
                         command=self.edit_selected)
        menu.add_command(label='删除所选记录（'+str(len(selected_ids))+'口）',
                         command=self.delete_selected)
        self.last_context_menu=menu
        return menu

    def show_selected_interval(self,event):
        # Tk's Windows native context menu blocks for a mouse choice.
        # Keep the menu construction separately testable without popping it.
        menu=self.build_selected_context_menu(event)
        if menu is not None:
            try:menu.tk_popup(event.x_root,event.y_root)
            finally:menu.grab_release()
        return 'break'

    def copy_interval_summary(self,content):
        self.root.clipboard_clear()
        self.root.clipboard_append(content)
        self.notice.set('B/P选中区间统计已复制')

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
        from edition import DIRECTION
        from result_symbols import actual_result
        result=askstring('修改错口','正确结果：'+('B代表闲赢、P代表庄输' if DIRECTION=='P' else 'B代表庄、P代表闲'),parent=self.root)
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
            visible=result.strip().upper()
            if visible not in ('B','P'):
                self.messagebox.showerror('输入错误','结果只能是B或P');return
            patch={'a':actual_result(visible,DIRECTION)}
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

    def open_kline(self):
        """Open the independent read-only Baccarat stock chart."""
        if not self.controller or self.busy:
            return
        existing = getattr(self, "stock_kline_window", None)
        if existing is not None and existing.alive():
            existing.window.deiconify()
            existing.window.lift()
            existing.refresh()
            return
        from stock_kline_ui import StockKLineWindow
        self.stock_kline_window = StockKLineWindow(self)

    def graph(self):
        if not self.controller:return
        window=self.tk.Toplevel(self.root);window.title('已记录数据走势图');window.geometry('1050x650')
        choices={'当前回合庄闲差':'current_diff','历史庄闲差':'history_diff','回合真实盈亏':'round_profit','历史累计盈亏':'history_profit','总资金':'funds','手动区间庄闲差':'manual_diff','已结算回合盈亏':'settled_profit','已结算回合资金':'settled_funds','回合庄胜率回归（%）':'current_rate','历史庄胜率回归（%）':'history_rate','原版当前回合盈亏（归零为0）':'original_round_profit','最近30局·各局结算盈亏':'recent_settled_profit','最近30局·历史累计盈亏（双线）':'recent_settled_history'}
        selected=self.tk.StringVar(value='总资金');bar=self.ttk.Frame(window);bar.pack(fill='x',padx=10,pady=10)
        self.ttk.Combobox(bar,textvariable=selected,values=list(choices),state='readonly',width=24).pack(side='left')
        canvas=self.tk.Canvas(window,bg='white',width=1020,height=540);canvas.pack(fill='both',expand=True,padx=10)
        self.ttk.Label(window,text='使用实际口号；资金存取在同一口号处显示资金跳变，不增加庄闲口数。较多数据保留区间首尾与极值；空白和预览不入账。',wraplength=1000).pack()
        live_funds=self.tk.StringVar(window)
        self.ttk.Label(bar,textvariable=live_funds).pack(side='left',padx=8)
        def draw(data,title):
            series=choices[title]
            live_funds.set('当前账户资产：' + format(Decimal(str(self.view['funds'])), ',.2f')
                           if series in ('funds','settled_funds') else '')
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
        self.ttk.Button(bar,text='显示曲线',command=load).pack(side='left',padx=10)
        if hasattr(self,'modification_ui'):
            self.ttk.Button(bar,text='庄闲回归明细',command=self.modification_ui.open_details).pack(side='left')
        load()

    def close(self):
        if hasattr(self,'save_borrowed_note'):self.save_borrowed_note()
        if hasattr(self,'save_grey_manual_notes'):self.save_grey_manual_notes()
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
        workspace=Workspace(args.data_directory if args.data_directory is not None else default_edition_directory())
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
        # Verify original edition-59 monetary fixtures without v60 auto-fill;
        # separate Windows v60 smoke test covers the live six-model workflow.
        app.six_model_ui.disable_autofill_for_legacy_smoke=True
        app.messagebox.showerror=lambda title,message:errors.append(str(message))
        def finish(status,reason=None):
            if finished[0]:return
            finished[0]=True
            output.write_text(json.dumps({'status':status,'reason':reason,'application_name':APP_NAME,'window_title':root.title(),'platform':sys.platform,'tk_version':str(root.tk.call('info','patchlevel')),'isolated_data_directory':data,'automatic_steps':['启动升级','点击B/P录入','注码独立修改','手动下一口重开','预览不记账','资金存取','完整备份','错口修改','恢复备份','曲线实际绘制','表格行数核对','正常关闭前验证备份'],'windows_verified':sys.platform=='win32' and status=='passed','scope':'原生Tk功能烟雾测试；不代替完整Windows10交付验收'},ensure_ascii=False,indent=2),encoding='utf-8')
            exitcode[0]=0 if status=='passed' else 1;app.ui_closed=True;app.executor.shutdown(wait=False);original_destroy()
        def dashboard_geometry():
            root.update_idletasks()
            widgets=(*app.summary_cells.values(),*app.analysis_cells.values(),
                     app.bet_controls,app.records_divider,app.tree)
            bounds=tuple((widget.winfo_x(),widget.winfo_y(),widget.winfo_width(),widget.winfo_height())
                         for widget in widgets)
            return (bounds,app.panes.sashpos(0),app.dashboard_font_generation,
                    app.dashboard_value_size,app.top_scroll.yview())
        quick_baseline=[]
        fixed_layout=[]
        def drive():
            if errors:finish('failed','; '.join(errors));return
            if time.monotonic()>deadline:finish('failed','UI smoke deadline exceeded');return
            if app.busy or not app.controller or not hasattr(app,'view'):root.after(100,drive);return
            try:
                if stage[0]==0:
                    # Edition-specific name is shown in the Windows title bar.
                    assert root.title().startswith(__import__('edition').NAME.rsplit('-',1)[0])
                    if __import__('edition').NAME.endswith(('-520','-521','-522','-523','-524')):
                        root.update_idletasks()
                        height=app.panes.winfo_height()
                        sash=app.panes.sashpos(0)
                        assert .30<=sash/height<=.35+1/height, ('dashboard height',sash,height)
                        assert app.summary_panels.grid_info()['row']<app.analysis_bar.grid_info()['row']
                        if __import__('edition').NAME.endswith(('-521','-522','-523','-524')):
                            if __import__('edition').NAME.endswith(('-522','-523','-524')):
                                assert current_round_average_display(
                                    {'banker':1107,'player':1221},Decimal('-10760.21'))[:2]==('-94','-114')
                                assert current_round_average_display(
                                    {'banker':10,'player':0},Decimal('100'))[:2]==('10','+10')
                                assert current_round_average_display(
                                    {'banker':10,'player':10},Decimal('-1'))[:2]==('—','0')
                            assert len(app.summary_panels.grid_slaves())==3
                            original_geometry=root.geometry()
                            root.geometry('480x680')
                            root.update()
                            assert app.summary_panels.winfo_ismapped()
                            columns=sorted(app.summary_panels.grid_slaves(),key=lambda item:item.grid_info()['column'])
                            widths=[column.winfo_width() for column in columns]
                            assert max(widths)-min(widths)<=1, ('dashboard column widths',widths)
                            for cell in app.summary_cells.values():
                                title,value=cell.grid_slaves(column=0)[0],cell.grid_slaves(column=1)[0]
                                assert title.grid_info()['row']==value.grid_info()['row']==0
                            row=app.dashboard_action_row
                            viewport=app.top_scroll
                            assert row.winfo_rooty()+row.winfo_height()<=viewport.winfo_rooty()+viewport.winfo_height(), (
                                'startup action row clipped',row.winfo_rooty(),row.winfo_height(),
                                viewport.winfo_rooty(),viewport.winfo_height())
                            root.geometry(original_geometry)
                            root.update()
                    panel=app.region_stats_panel
                    # UI-105: four columns share exactly ONE mapped analysis row.
                    assert not panel.winfo_ismapped() and not hasattr(panel, 'signal')
                    assert len(app.analysis_cells)==12
                    for row in range(3):
                        assert set(app.analysis_bar.grid_slaves(row=row))=={app.analysis_cells[row,col] for col in range(4)}
                    assert app.records_divider.winfo_ismapped()
                    assert app.records_divider.winfo_rooty()<app.tree.winfo_rooty()
                    assert app.three_bead_button.grid_info()['row']==0
                    assert app.three_bead_button.master.grid_info()['column']==0
                    assert app.pattern_entry_ui.master is app.analysis_bar
                    assert not app.pattern_entry_ui.winfo_ismapped()
                    assert app.three_bead_button.cget('text')=='买点 ▾'
                    assert app.small_round_ui.window is app.current_assets_window
                    assert app.small_round_ui.stats.frame.winfo_toplevel() is app.current_assets_window
                    assert str(app.asset_separator.cget('orient')) == 'vertical'
                    assert len(app.asset_rows)==8
                    assert not hasattr(app,'current_asset_stats')
                    assert {int(w.grid_info()['row']) for w in app.current_asset_panel.grid_slaves()}=={0,1,2,3,4,5}
                    assert app.current_code_hole.base.get()=='150'
                    from upgrade_ui_181 import current_code_hole_previews
                    preview_stats = dict(net='0', banker=0, player=0, hands=0)
                    assert tuple(text for text, _ in current_code_hole_previews(preview_stats, '150', '100')) == ('95', '-50')
                    assert preview_stats == dict(net='0', banker=0, player=0, hands=0)
                    app.current_code_hole.render(preview_stats)
                    small = app.small_round_ui
                    small.code_hole_base.set('150')
                    small._code_hole_view = dict(preview_stats, active=True, net='20')
                    small._render_code_hole()
                    app.direction.set('庄')
                    app.bet.set('130')
                    assert [label.cget('text') for label in app.current_code_hole.preview.labels] == ['123.5', '-20']
                    assert [label.cget('text') for label in small.code_hole_preview.labels] == ['143.5', '-40']
                    app.direction.set('闲')
                    assert app.current_code_hole.preview.labels[1].cget('text') == '胜溢出'
                    app.direction.set('庄')
                    app.bet.set('')
                    for preview in (app.current_code_hole.preview, small.code_hole_preview):
                        assert all(label.cget('text') == '—' for label in preview.labels)
                    app.small_round_ui.toggle()
                    root.update()
                    assert app.current_assets_window.state()!='withdrawn'
                    assert app.small_asset_panel.winfo_ismapped()
                    assert not app.current_asset_panel.winfo_ismapped()
                    assert not app.asset_separator.winfo_ismapped()
                    assert app.current_asset_toggle.winfo_rooty() < app.small_asset_panel.winfo_rooty()
                    collapsed_width = app.current_assets_window.winfo_width()
                    app.current_asset_toggle.invoke()
                    root.update()
                    assert app.current_asset_panel.winfo_ismapped()
                    assert app.asset_separator.winfo_ismapped()
                    assert app.current_asset_panel.winfo_rooty() == app.small_asset_panel.winfo_rooty()
                    assert app.current_asset_panel.winfo_rootx() + app.current_asset_panel.winfo_width() <= app.asset_separator.winfo_rootx()
                    assert app.asset_separator.winfo_rootx() < app.small_asset_panel.winfo_rootx()
                    assert app.current_assets_window.winfo_width() > collapsed_width
                    app.current_asset_toggle.invoke()
                    root.update()
                    assert not app.current_asset_panel.winfo_ismapped()
                    assert app.current_assets_window.winfo_width() == collapsed_width
                    assert app.current_code_hole.base.get() == '150'
                    app.current_asset_toggle.invoke()
                    app.small_round_ui.toggle()
                    assert app.current_assets_window.state()=='withdrawn'
                    app.small_round_ui.toggle()
                    root.update()
                    assert not app.current_asset_panel.winfo_ismapped()
                    app.small_round_ui.toggle()
                    assert app.strength_panel.grid_info()['column']==0
                    assert app.strength_panel.chop_mark.master is app.analysis_cells[0,1]
                    assert app.kline_button.master is app.analysis_cells[0,3]
                    assert app.grey_manual_notes.master is app.analysis_cells[1,0]
                    assert app.grey_manual_notes.clear_button.master is app.analysis_cells[1,1]
                    assert app.quick_result_panel.master is app.analysis_cells[1,2]
                    assert app.entry_sound_toggle.master is app.analysis_cells[2,3]
                    assert not app.analysis_bar.grid_slaves(row=3)
                    assert not app.analysis_bar.grid_slaves(row=4)
                    assert app.pattern_entry_ui.text.get()==''
                    assert not app.pattern_entry_ui.label.winfo_ismapped()
                    old_bet=app.bet.get()
                    app.pattern_entry_ui.update(('拍拍连',))
                    assert app.pattern_entry_ui.text.get()=='拍拍连' and app.bet.get()==old_bet
                    app.pattern_entry_ui.update(())
                    assert app.strength_panel.signal_box.winfo_ismapped()
                    assert app.strength_panel.chop_mark.winfo_ismapped()
                    flip = app.strength_panel.flip_mark
                    assert flip.winfo_ismapped()
                    assert flip.master is app.analysis_cells[0,2]
                    assert app.strength_panel.lsi_mark.master is not app.chop_cell
                    assert app.strength_panel.lsi_mark.winfo_rootx() < flip.winfo_rootx()
                    # B159: verify the actual native dashboard, not just mapping.
                    chop = app.strength_panel.chop_mark
                    original_chop = chop.cget('text')
                    original_geometry = root.geometry()
                    for test_width in (340, 480, 640):
                        root.geometry(f'{test_width}x{root.winfo_height()}')
                        for sample in ('30','45','100','19/20'):
                            chop.configure(text=sample)
                            root.update_idletasks()
                            assert chop.winfo_width() >= chop.winfo_reqwidth(), ('CHOP clipped', test_width, sample)
                            assert chop.winfo_rootx()+chop.winfo_width() <= app.analysis_bar.winfo_rootx()+app.analysis_bar.winfo_width(), ('CHOP outside grey row', test_width, sample)
                            assert chop.winfo_rootx()+chop.winfo_width() <= root.winfo_rootx()+root.winfo_width(), ('CHOP outside window', test_width, sample)
                    chop.configure(text=original_chop)
                    root.geometry(original_geometry)
                    root.update_idletasks()
                    assert app.three_bead_amount.winfo_ismapped()
                    # B177: one aligned, horizontally scrollable native line.
                    strip=app.entry_strip
                    assert strip.frame.winfo_ismapped()
                    assert strip.frame.master is app.analysis_cells[2,2]
                    assert not hasattr(app,'entry_details')
                    assert int(strip.text.cget('height'))==1
                    assert strip.text.cget('wrap')=='none'
                    assert app.six_model_ui.compact_source.get() == ''
                    original_height=strip.frame.winfo_height()
                    app.six_model_ui.compact_bank_caption.set('庄闲冲突｜买庄 二加一 200｜庄信号：打不同 / 全盘三珠路')
                    app.six_model_ui.compact_player_caption.set('闲图形1 买闲 80 / 两庄打闲 买闲 60')
                    root.update_idletasks()
                    content=strip.text.get('1.0','end-1c')
                    assert '二加一' in content and '打不同' in content and '两庄打闲' in content
                    assert '\\n' not in content
                    assert strip.frame.winfo_height()==original_height
                    assert strip.text.tag_ranges('bank') and strip.text.tag_ranges('player')
                    assert root.grab_current() is None
                    assert strip.frame.winfo_rootx() >= app.three_bead_amount.winfo_rootx()+app.three_bead_amount.winfo_width()

                    app.six_model_ui.compact_bank_caption.set('')
                    app.six_model_ui.compact_player_caption.set('')
                    root.update_idletasks()
                    assert 'CHOP' not in str(app.strength_panel.chop_mark.cget('text'))
                    assert app.six_model_ui.compact_amount.get() == ''
                    assert str(app.three_bead_amount.cget('textvariable')) == str(app.bet)
                    strengths = dict(app.view['strength'])
                    strengths['double_signal'] = 1
                    app.strength_panel.render(strengths)
                    assert app.strength_panel.signal_box.cget('text') == '庄强'
                    strengths['double_signal'] = -1
                    app.strength_panel.render(strengths)
                    assert app.strength_panel.signal_box.cget('text') == '闲强'
                    strengths['double_signal'] = 0
                    app.strength_panel.render(strengths)
                    assert app.strength_panel.signal_box.cget('text') == ''
                    app.strength_panel.render(app.view['strength'])
                    panel.show_manual(panel.manual_counts((4, 2)))
                    assert panel.manual_text.get()=='赢4口 输2口' and panel.manual_counts()==(4, 2)
                    if __import__('edition').NAME.endswith(('-523','-524')):
                        for expanded in (False,True):
                            if expanded!=app.dashboard_expanded:
                                app.toggle_dashboard_size()
                            before=dashboard_geometry()
                            for amount,average,count,flip in (
                                ('1','-1','-1','翻牌率：等待'),
                                ('1000000','-123456','+9999','翻牌率：100%｜极端集中'),
                                ('100','—','0','翻牌率：55%｜混合'),
                            ):
                                app.bet.set(amount)
                                app.real_average_loss_text.set(average)
                                app.real_round_net_hands_text.set(count)
                                app.strength_panel.flip_mark.configure(text=flip)
                                root.update()
                                assert dashboard_geometry()==before, ('dashboard moved',expanded,amount)
                        app.toggle_dashboard_size()
                        app.render(app.view)
                        fixed_layout[:]=[dashboard_geometry()]
                    app.bet.set('100')
                    app.record_buttons[0].invoke()
                elif stage[0]==1:
                    assert app.view['state']['S']==1
                    if fixed_layout:
                        assert dashboard_geometry()==fixed_layout[0], 'dashboard moved after recording B'
                        app.toggle_dashboard_size()
                        fixed_layout[0]=dashboard_geometry()
                    app.record_buttons[1].invoke()
                elif stage[0]==2:
                    if fixed_layout:
                        assert dashboard_geometry()==fixed_layout[0], 'dashboard moved after recording P'
                        app.toggle_dashboard_size()
                    assert app.view['state']['S']==2 and app.view['funds']==('1995.00' if __import__('edition').DIRECTION=='B' else '2000.00')
                    regional=app.view['strength']['short_banker_region']
                    assert (regional['banker'],regional['player'])==(1,1)
                    assert not hasattr(app.region_stats_panel, 'signal')
                    app.tiers['current'][0].set('45');app.tiers['history'][0].set('77');app.manual.set(True);app.record_buttons[0].invoke()
                elif stage[0]==3:
                    assert app.view['state']['S']==3 and app.view['state']['R']==2 and app.view['funds']==('2090.00' if __import__('edition').DIRECTION=='B' else '2100.00')
                    assert len(app.tree.get_children())==3 and app.tiers['current'][0].get()=='45' and app.tiers['history'][0].get()=='77'
                    app.bet.set('1000000');app.preview()
                elif stage[0]==4:
                    assert app.view['state']['S']==3 and app.view['funds']==('2090.00' if __import__('edition').DIRECTION=='B' else '2100.00')
                    from unittest.mock import patch
                    with patch('tkinter.simpledialog.askstring',return_value='50'):app.cash()
                elif stage[0]==5:
                    assert app.view['funds']==('2140.00' if __import__('edition').DIRECTION=='B' else '2150.00')
                    from unittest.mock import patch
                    with patch('tkinter.filedialog.askdirectory',return_value=str(Path(data)/'portable-backups')):app.backup()
                elif stage[0]==6:
                    prefix='备份已恢复验证：';assert app.notice.get().startswith(prefix);backup_path[0]=app.notice.get()[len(prefix):]
                    from unittest.mock import patch
                    with patch('tkinter.simpledialog.askinteger',return_value=1),patch('tkinter.simpledialog.askstring',side_effect=['P','50']),patch('tkinter.messagebox.askyesno',return_value=True):app.correct_history()
                elif stage[0]==7:
                    assert app.view['funds']==('1995.00' if __import__('edition').DIRECTION=='B' else '2000.00')
                    from unittest.mock import patch
                    with patch('tkinter.filedialog.askopenfilename',return_value=backup_path[0]),patch('tkinter.messagebox.askyesno',return_value=True):app.restore_backup()
                elif stage[0]==8:
                    assert app.view['funds']==('2140.00' if __import__('edition').DIRECTION=='B' else '2150.00') and len(app.tree.get_children())==3
                    app.daily_close_ui.record_now()
                    assert app.daily_close_ui.store.history()[-1]['balance'] in ('2140','2150')
                    assert app.view['state']['S']==3
                    app.open_kline()
                    chart = app.stock_kline_window
                    root.update()
                    assert chart.manual_stake_board.winfo_ismapped()
                    assert not chart.tools_panel.winfo_ismapped()
                    assert not chart.stats_panel.winfo_ismapped()
                    full_width = chart.canvas.winfo_width()
                    full_height = chart.canvas.winfo_height()
                    chart.stats_toggle.invoke()
                    root.update()
                    assert chart.stats_panel.winfo_ismapped()
                    assert chart.canvas.winfo_height() < full_height
                    chart.stats_toggle.invoke()
                    chart.tools_toggle.invoke()
                    root.update()
                    assert chart.tools_panel.winfo_ismapped()
                    assert chart.canvas.winfo_width() < full_width
                    chart.tools_toggle.invoke()
                    root.update()
                    assert chart.canvas.winfo_width() == full_width
                    assert chart.canvas.winfo_height() == full_height
                    chart.close()
                    app.graph()
                else:
                    canvases=[child for window in root.winfo_children() for child in window.winfo_children() if child.winfo_class()=='Canvas']
                    if not any(canvas.find_all() for canvas in canvases):
                        root.after(100,drive)
                        return
                    if stage[0]==9:
                        assert app.controller
                        app.submit(app.controller.restart_small_round,
                                   lambda view:app.small_round_ui.render(view),'')
                    elif stage[0]==10:
                        quick_before=(app.view['funds'], tuple(app.tree.get_children()),
                                      app.view['modification']['current']['money_profit'])
                        quick_baseline[:] = quick_before
                        app.quick_result_fields[1].set('100')
                        app.record_buttons[2].invoke()
                    else:
                        funds_before, rows_before, profit_before=quick_baseline
                        assert Decimal(app.view['funds'])==Decimal(funds_before)-100
                        assert tuple(app.tree.get_children())==rows_before and app.view['state']['S']==3
                        assert Decimal(app.view['modification']['current']['money_profit'])==Decimal(profit_before)-100
                        assert Decimal(app.view['small_round']['net'])==-100
                        root.destroy=lambda:finish('passed');app.close();return
                    stage[0]+=1;root.after(100,drive);return
                stage[0]+=1;root.after(100,drive)
            except Exception:
                from traceback import format_exc
                finish('failed', f'Smoke stage {stage[0]}\n'+format_exc())
        root.after(100,drive);root.mainloop();return exitcode[0]
    # The v0.5.2 derivative MUST NOT open or modify v0.5.1's live records.
    # Only the startup data directory differs; all financial algorithms are unchanged.
    import os
    isolated=args.data_directory or str(Path(os.environ.get('LOCALAPPDATA',str(Path.home()/'AppData'/'Local')))/__import__('edition').PROFILE)
    Desktop(root,isolated);root.mainloop();return 0

if __name__=='__main__':sys.exit(main())
