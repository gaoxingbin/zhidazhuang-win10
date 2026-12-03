"""Thread-confined desktop operations reusing the original accounting engine."""
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
import json,sqlite3,tempfile,uuid
from application_core import Ledger
from automatic_batches import AutomaticLedger
from backup_core import backup,restore,verify_archive
from dynamic_controls import Controls
from health_check import check_database
from history_export import export_history,export_cash_events,export_rounds
from ledger_engine import zero,funds
from upgrade_core import Workspace,atomic_json

FINANCE_ONLY_STAKE = Decimal('0.2')


def is_finance_only(event):
    return event.get('a') in ('B', 'P') and Decimal(str(event.get('b', 0) or 0)) == FINANCE_ONLY_STAKE


def amount(text,positive=False):
    try:value=Decimal(str(text).strip())
    except Exception:raise ValueError('请输入有效金额')
    if not value.is_finite() or abs(value)>Decimal('1000000000') or (positive and value<=0):raise ValueError('金额必须有效；下注金额须大于0，单次输入不超过十亿')
    if value!=value.quantize(Decimal('.01')):raise ValueError('金额最多保留两位小数')
    if value==value.to_integral_value():return int(value)
    result=float(value)
    if Decimal(str(result))!=value:raise ValueError('金额无法无损表示，请检查输入')
    return result

class Controller:
    def __init__(self,root=None):
        self.workspace=Workspace(root)
        from virtual_accounts import enable,VirtualAccounts
        enable(self.workspace)
        self.ledger=self.workspace.open_ledger()
        self.virtual=VirtualAccounts(self.ledger)
        self.initial_origin=self.ledger.store.db.execute("SELECT value FROM virtual_metadata WHERE key='initial_origin'").fetchone()[0]
        self.controls=Controls(self.ledger)
        from modification_one import Rules
        self.modification=Rules(self)
        # Independent display-only asset peak, never a ledger or staking input.
        from real_asset_usage_112 import RealAssetUsage
        self.real_asset_usage=RealAssetUsage(self.workspace.root)
        from small_round_144 import SmallRound
        self.small_round=SmallRound(self.workspace.root)
        from asset_stats_148 import AssetStats
        self.asset_stats=AssetStats()
        from commission_stats_164 import CommissionStats
        self.commission_stats=CommissionStats()
        self._strength_cache = None
        self._strength_last_id = 0
        self._six_model_cache=None
        self._six_model_last_id=None
        setting=self.ledger.store.db.execute("SELECT value FROM configuration WHERE key='backup_directory'").fetchone()
        owner=self.ledger.store.db.execute("SELECT value FROM configuration WHERE key='backup_owner'").fetchone()
        directory=Path(setting[0]) if setting and owner and owner[0]==self.workspace.installation_id else self.workspace.root/'backups'
        self.auto=AutomaticLedger.attach(self.ledger,directory)
        self.blocked=False;self.closed=False;self.storage_error=False;self.warning=''
        # A committed boundary hand can survive a crash before archiving.
        self.blocked=self.auto.ensure_due_backup()['status']=='failed'

    def active_batch(self):
        count=self.ledger.store.status()['count']
        if self.blocked and count and count%2500==0:return count//2500
        return min(count//2500+1,(self.ledger.store.limit+2499)//2500)

    def kline_source_revision(self):
        """Stable history identity for refreshing a read-only K-line on edits.

        The backing database path changes after a safely staged correction or
        import; history.revision changes even if the count/last event ID do not.
        Betting amounts and the accounting ledger are never changed here.
        """
        row = self.ledger.store.db.execute(
            "SELECT value FROM configuration WHERE key='history.revision'").fetchone()
        return (str(self.ledger.path), row[0] if row else '')

    def snapshot(self,preview_amount=None,direction='庄'):
        status=self.ledger.store.status();state=status['state'] or zero()
        virtual=self.virtual.view();mod=self.modification.projection()
        current=mod['current']
        # B112: keep the greatest live real-capital usage observed since the
        # agreed screenshot (9156 for the existing 13000 account). Persist
        # across restarts; archive/reset only when a funding cycle closes.
        asset_usage=self.real_asset_usage.observe(
            round_number=current['money_number'],
            hands=current['money_hands'],
            balance=funds(state,self.ledger.initial),
            initial=self.ledger.initial,
            closed_rounds=current['money_rounds'],
            history_revision=self.kline_source_revision())
        current['max_assets']=asset_usage['max_assets']
        # Automatic goal stages are derived by replay from B/P history. Never
        # insert them into virtual_entries: doing so would double-charge on
        # subsequent reloads/corrections and would change the real ledger.
        automatic=Decimal(current['auto_target'])
        manual=Decimal(current['manual_target'])
        combined=automatic+manual
        real_for_average=Decimal(current['real_for_average'])
        virtual=dict(virtual,
                     target=current['target'],profit=current['profit'],
                     assets=str(Decimal(self.ledger.initial)+Decimal(current['profit'])),
                     auto_added=str(automatic),manual_added=str(manual),
                     combined_added=str(combined),
                     combined_profit=str(real_for_average-combined),
                     combined_assets=str(Decimal(self.ledger.initial)+real_for_average-combined),
                     auto_stage_rows=[dict(step,completed=step['deficit'] in current['reached']) for step in current['distribution']],
                     auto_goal=mod['settings']['current.goal'])
        strategy=dict(state,I=mod['current']['profit'],L=mod['history']['profit'])
        display=self.controls.view(strategy,preview_amount,direction)
        entry_state=self.six_model_snapshot()
        asset_statistics=self.asset_stats.view(self.ledger.store.db,status['count'],current['money_hands'],self.ledger.initial,funds(state,self.ledger.initial),self.kline_source_revision())
        try:
            commission=self.commission_stats.view(self.ledger.store.db,status['count'],self.kline_source_revision())
        except (OSError,ValueError,KeyError,TypeError,ArithmeticError,sqlite3.Error) as exc:
            commission={'error':str(exc)}
        return {'commission':commission,'modification':mod,'status':status,'state':state,'funds':funds(state,self.ledger.initial),'display':display,
                'virtual':virtual,'strategy_state':strategy,
                'tiers':{side:self.controls.tiers(side) for side in ('current','history')},
                'record_limit':self.ledger.store.limit,'input_batch':self.active_batch(),'backup':self.auto.last_backup,'backup_blocked':self.blocked,'warning':self.warning,
                'strength': self.strength_snapshot(status['count']),
                'six_model':entry_state,
                'pattern_entry':entry_state['graph_models'],
                'three_bead_road':self.three_bead_page(),
                'kline_revision':self.kline_source_revision(),
                'asset_usage_history':asset_usage,
                'asset_statistics':asset_statistics,
                'small_round':self.small_round.view(self.ledger.store.db,status['count'],funds(state,self.ledger.initial),self.kline_source_revision())}

    def restart_small_round(self):
        # Read existing funds and count; never touch any main-ledger setting.
        status=self.ledger.store.status();state=status['state'] or zero()
        return self.small_round.restart(self.ledger.store.db,status['count'],funds(state,self.ledger.initial),self.kline_source_revision())

    def clear_small_round_cumulative_profit(self):
        return self.small_round.clear_cumulative_profit()

    def current_round_curve(self):
        """B220 read-only: 本回合 (current 回合号) total-funds curve.

        Reuses the existing 'funds' chart series from the last hand of the
        previous 回合 (the round's starting funds) to now. Writes nothing.
        """
        status=self.ledger.store.status();state=status['state']
        if not state or not state['S']:
            points=self.chart('funds',0,status['count'])
            return {'round':1,'ended':False,'start':0,'base':points[0][1] if points else str(self.ledger.initial),'points':points}
        current=state['R']
        previous=self.ledger.store.db.execute(
            "SELECT global_count,state FROM events WHERE valid=1 AND json_extract(state,'$.R')!=? ORDER BY id DESC LIMIT 1",
            (current,)).fetchone()
        start=int(previous[0]) if previous else 0
        points=self.chart('funds',start,status['count'])
        if not previous and (not points or points[0][0]!=0):
            # First 回合: start from the funds before the first hand.
            points=[(0,str(funds(zero(),self.ledger.initial)))]+points
        base=points[0][1] if points else str(funds(state,self.ledger.initial))
        return {'round':current,'ended':state['F']==0,'start':start,'base':str(base),'points':points}

    def adjust_quick_result(self, won, value):
        stake=Decimal(str(amount(value)))
        if stake<0:raise ValueError('请输入非负金额')
        if won:
            factor=Decimal('.95') if self.modification.settings()['direction']=='B' else Decimal(1)
            delta=(stake*factor).quantize(Decimal('.01'),rounding=ROUND_HALF_UP)
        else:
            delta=-stake
        return self.record(None,cash=delta,quick_result=True)

    def record(self,result,bet=None,manual=False,cash=None,request_id=None,bet_source=None,*,quick_result=False,entry_rules_206=False):
        if self.blocked:raise ValueError('上一批备份未完成，请先点“重试备份”或选择其他备份目录')
        if result=='T':return self.snapshot()
        if result not in ('B','P',None):raise ValueError('结果只能为B或P')
        self.virtual.session()
        stake=max(0,amount(bet if bet is not None and str(bet).strip() else 0)) if result else None
        event={'a':result,'b':stake,'c':1 if manual else 0,'_rules':'20261020','_direction':self.modification.settings()['direction']}
        if result is not None and bet_source is not None:
            from eight_entry_133 import EIGHT_NAMES
            if bet_source and bet_source not in EIGHT_NAMES:
                raise ValueError('未知八式买点来源，拒绝写入')
            event['_seven_source']=bet_source
            if entry_rules_206:
                event['_entry_rules_206']=True
        if cash is not None:event['u']=amount(cash)
        if quick_result:event['_quick_result']=True
        # Timestamp metadata is ignored by the existing accounting engine.
        # Reuse the saved stamp for idempotent retry of the same request.
        request_id=request_id or uuid.uuid4().hex
        if result in ('B','P'):
            from commission_stats_164 import STAMP, now_local
            prior=self.ledger.store.db.execute('SELECT payload FROM events WHERE request_id=?',(request_id,)).fetchone()
            if prior:
                saved=json.loads(prior[0])
                if STAMP in saved:event[STAMP]=saved[STAMP]
            else:event[STAMP]=now_local().isoformat(timespec='microseconds')
        try:response=self.auto.record(request_id,event)
        except Exception as error:
            existing=self.ledger.store.db.execute('SELECT payload FROM events WHERE request_id=?',(request_id,)).fetchone()
            if existing and existing[0]==json.dumps(event,ensure_ascii=False,sort_keys=True,allow_nan=False):
                self.blocked=True;self.storage_error=True
                self.warning='该口已保存，但后续操作异常。已停止继续录入，重试备份完成前请勿重复记账：'+str(error)
                return dict(self.snapshot(), finance_only_record=is_finance_only(event))
            raise
        self.blocked=response['backup']['status']=='failed'
        return dict(self.snapshot(), finance_only_record=is_finance_only(event))


    def three_bead_page(self, first_group=None, page_groups=90):
        """Read a fixed three-per-column road directly from the same B/P events.

        History corrections, imports and deletes are already handled by the
        original ledger; there is no second record store or alternate sorting.
        Only this controller's worker thread may access SQLite.
        """
        from three_bead_road_63 import latest_first_group,road_view
        total = self.six_model_snapshot()['count']
        newest=latest_first_group(total,page_groups)
        if first_group is None:
            first_group=newest
        elif not isinstance(first_group,int) or first_group<0:
            raise ValueError('三珠路页码必须为非负整数')
        first_group=min(first_group,newest)
        start=first_group*3+1
        end=min(total,(first_group+page_groups)*3)
        # Ledger stakes have at most two decimal places. Page backward from
        # the requested end so the usual live page reads only its own rows.
        rows = self.ledger.store.db.execute(
            "SELECT payload FROM events WHERE valid=1 "
            "AND CAST(json_extract(payload,'$.b') AS REAL) IS NOT ? "
            "ORDER BY global_count DESC,id DESC LIMIT ? OFFSET ?",
            (float(FINANCE_ONLY_STAKE), end-start+1, total-end)).fetchall() if end>=start else []
        symbols=[]
        for (raw,) in reversed(rows):
            result=json.loads(raw).get("a")
            if result not in ("B","P"):
                raise ValueError('主账本存在不合法的庄闲有效口，三珠路暂停绘制')
            symbols.append(result)
        view=road_view(first_group,symbols,total,page_groups)
        view['latest_event_id']=self.ledger.store.db.execute(
            'SELECT MAX(id) FROM events WHERE valid=1').fetchone()[0] or 0
        return view

    def kline_read(self, start=0, expected_last_id=None):
        """Read-only B/P replay for the chart, with a cursor in ledger order.

        Hand corrections/undo/imports automatically trigger a full redraw if
        their prior anchor ID no longer matches. No money or ledger writes.
        """
        db = self.ledger.store.db
        total = self.ledger.store.status()["count"]
        if type(start) is not int or start < 0:
            raise ValueError("K线起始口数无效")
        if start > total:
            start = 0
        if start:
            anchor = db.execute(
                "SELECT id FROM events WHERE valid=1 AND global_count=?",
                (start,)).fetchone()
            if not anchor or anchor[0] != expected_last_id:
                start = 0
        symbols = []
        skipped = 0
        last_id = expected_last_id if start else 0
        for eid, payload in db.execute(
                "SELECT id,payload FROM events WHERE valid=1 AND global_count>? "
                "ORDER BY global_count,id", (start,)):
            record = json.loads(payload)
            symbol = record.get("a")
            if symbol not in ("B", "P"):
                raise ValueError("庄闲记录异常，K线不绘制；原账本未修改")
            last_id = eid
            if is_finance_only(record):
                skipped += 1
                continue
            symbols.append(symbol)
        if start + len(symbols) + skipped != total:
            raise ValueError("K线有效口数不一致，拒绝显示不完整数据")
        return {"start": start, "total": total, "last_id": last_id or 0,
                "symbols": "".join(symbols), "skipped": skipped,
                "kline_revision": self.kline_source_revision()}

    def six_model_stakes(self):
        """Read v60 advisory stake settings stored in the EXISTING ledger database."""
        from six_model_61 import DEFAULT_STAKES,validate_stakes
        row=self.ledger.store.db.execute(
            "SELECT value FROM configuration WHERE key='six_model_60.stakes'").fetchone()
        return validate_stakes(json.loads(row[0])) if row else DEFAULT_STAKES

    def strength_snapshot(self, count):
        from strength_tracker import StrengthTracker
        db = self.ledger.store.db
        newest = db.execute('SELECT MAX(id) FROM events WHERE valid=1').fetchone()[0] or 0
        revision = db.execute("SELECT value FROM configuration WHERE key='history.revision'").fetchone()
        tracker = self._strength_cache if revision == getattr(self, '_strength_revision', None) else None
        if tracker is not None and count == self._strength_ledger_count and newest == self._strength_last_id:
            return tracker.view()
        if tracker is not None and count == self._strength_ledger_count + 1 and newest > self._strength_last_id:
            rows = db.execute(
                'SELECT payload FROM events WHERE valid=1 AND global_count=? AND id=?',
                (count, newest)).fetchall()
            if len(rows) == 1:
                event = json.loads(rows[0][0])
                if not is_finance_only(event):
                    tracker.consume(event.get('a'))
                self._strength_ledger_count = count
                self._strength_last_id = newest
                return tracker.view()
        tracker = StrengthTracker()
        for (raw,) in db.execute(
                'SELECT payload FROM events WHERE valid=1 AND global_count>0 ORDER BY global_count,id'):
            event = json.loads(raw)
            if not is_finance_only(event):
                tracker.consume(event.get('a'))
        self._strength_ledger_count = count
        self._strength_cache = tracker
        self._strength_revision = revision
        self._strength_last_id = newest
        return tracker.view()

    def six_model_snapshot(self):
        """Incremental 59-ledger replay; corrections/imports force rebuilding.

        No other result source and no second cash accounting table are created.
        This method only runs in the controller's existing storage worker thread.
        """
        from four_entry_120 import FourEntryTracker
        db=self.ledger.store.db
        stakes=self.six_model_stakes()
        count=self.ledger.store.status()['count']
        newest=db.execute('SELECT MAX(id) FROM events WHERE valid=1').fetchone()[0] or 0
        revision=self.kline_source_revision()
        cache=self._six_model_cache if getattr(self,'_six_model_revision',None)==revision else None
        if (cache is not None and cache.stakes==stakes
                and count==self._six_model_ledger_count and newest==self._six_model_last_id):
            return cache.preview()
        if (cache is not None and cache.stakes==stakes and count==self._six_model_ledger_count+1
                and newest>int(self._six_model_last_id or 0)):
            rows=db.execute(
                'SELECT id,payload FROM events WHERE valid=1 AND global_count=? ORDER BY id',
                (count,)).fetchall()
            if len(rows)==1 and rows[0][0]==newest:
                event=json.loads(rows[0][1])
                if not is_finance_only(event):
                    cache.consume(event.get('a'), event.get('b'), event.get('_direction','B'), event.get('_seven_source'), entry_rules_206=event.get('_entry_rules_206', False))
                self._six_model_ledger_count = count
                self._six_model_last_id=newest
                return cache.preview()
        # Historical correction, deletion, import, or changed stakes: full replay.
        cache=FourEntryTracker(stakes)
        for (raw,) in db.execute(
                'SELECT payload FROM events WHERE valid=1 AND global_count>0 '
                'ORDER BY global_count,id'):
            event=json.loads(raw)
            if not is_finance_only(event):
                cache.consume(event.get('a'), event.get('b'), event.get('_direction','B'), event.get('_seven_source'), entry_rules_206=event.get('_entry_rules_206', False))
        self._six_model_ledger_count = count
        self._six_model_cache=cache
        self._six_model_revision=revision
        self._six_model_last_id=newest
        return cache.preview()

    def pattern_entry_snapshot(self):
        # Refresh even when called alone, using the same seven-mode snapshot.
        return self.six_model_snapshot()['graph_models']

    def set_six_model_stakes(self,values):
        from six_model_61 import validate_stakes
        values=validate_stakes(values)
        if self.blocked:raise ValueError('备份未完成，请先恢复再保存新注码')
        self.ledger.store._check_main_file()
        with self.ledger.store.db:
            self.ledger.store.db.execute(
                "INSERT OR REPLACE INTO configuration(key,value) VALUES(?,?)",
                ('six_model_60.stakes',json.dumps(list(values),ensure_ascii=False)))
        self._six_model_cache=None
        return self.snapshot()

    def set_initial(self,value):
        value=amount(value)
        self.backup_now()
        self.ledger.store._check_main_file()
        with self.ledger.store.db:self.ledger.store.db.execute("UPDATE configuration SET value=? WHERE key='initial'",(str(value),))
        self.ledger.initial=str(value)
        return self.snapshot()

    def append_virtual(self,value,request_id=None):
        if self.blocked:raise ValueError('请先完成备份恢复检查')
        self.virtual.append(value,request_id);return self.snapshot()

    def revise_virtual(self,request_id,value=None):
        if self.blocked:raise ValueError('请先完成备份恢复检查')
        self.backup_now()
        self.virtual.revise(request_id,value)
        return self.snapshot()

    def remove_virtual_entries(self,request_ids):
        if self.blocked:raise ValueError('请先完成备份恢复检查')
        ids=list(dict.fromkeys(request_ids))
        if not ids:raise ValueError('请选择要删除的追加记录')
        self.backup_now()
        self.virtual._edit_rows([(rid,None) for rid in ids])
        return self.snapshot()

    def set_virtual_total(self,value):
        if self.blocked:raise ValueError('请先完成备份恢复检查')
        target=amount(value)
        if target<0:raise ValueError('本回合虚拟追加不得小于0')
        if Decimal(str(self.virtual.view()['target']))==Decimal(str(target)):return self.snapshot()
        self.backup_now()
        self.virtual.set_total(target)
        return self.snapshot()

    def set_auto_virtual_total(self, value):
        if self.blocked:
            raise ValueError('请先完成备份恢复检查')
        amount(value)
        target = Decimal(str(value).strip())
        if target < 0:
            raise ValueError('自动虚拟追加不得小于0')
        current = self.modification.projection()['current']
        if target != Decimal(current['auto_target']):
            self.backup_now()
            self.modification.set_auto_target(target)
        return self.snapshot()

    def set_auto_virtual_enabled(self, enabled):
        # 238: switch automatic virtual-profit additions on/off from the latest hand on.
        if self.blocked:
            raise ValueError('请先完成备份恢复检查')
        if bool(enabled) != self.modification.auto_virtual_enabled():
            self.backup_now()
            self.modification.set_auto_virtual_enabled(bool(enabled))
        return self.snapshot()

    def reset_virtual(self):
        if self.blocked:raise ValueError('请先完成备份恢复检查')
        self.backup_now();self.virtual.reset();return self.snapshot()

    def finish_money_round(self):
        """Manual capital boundary: audit before mutation, preserve real ledger and B/P counts."""
        if self.blocked:raise ValueError('备份核对未完成，暂不能结束资金回合')
        current=self.modification.projection()['current']
        if current['money_hands']<=0:raise ValueError('本资金回合没有新增有效口数')
        # Store the current maximum before the original audited funding close;
        # after closing, snapshot archives it and starts the next maximum at 0.
        self.snapshot()
        self.backup_now()
        self.modification.finish_money_round()
        return self.snapshot()

    def save_preview(self,value,direction):
        value=amount(value if str(value).strip() else 0)
        if value<0:raise ValueError('预览金额不能为负数')
        if direction not in ('庄','闲'):raise ValueError('预览方向无效')
        with self.ledger.store.db:self.ledger.store.db.executemany('INSERT OR REPLACE INTO configuration VALUES(?,?)',[('preview.amount',str(value)),('preview.direction',direction)])
        return self.snapshot(value,direction)

    def set_tiers(self,current,history):
        if len(current)!=4 or len(history)!=4:raise ValueError('左右各需要四档注码')
        prepared=[(str(amount(value)),side+'.tier'+str(i)) for side,values in [('current',current),('history',history)] for i,value in enumerate(values,1)]
        with self.ledger.store.db:self.ledger.store.db.executemany('UPDATE configuration SET value=? WHERE key=?',prepared)
        self.modification.save_money_tiers(current,history)
        self.workspace.audit.record('personal_tiers_saved',self.ledger.path)
        return self.snapshot()

    def batch_rows(self,batch=None):
        count=self.ledger.store.status()['count']
        if batch is None:batch=self.active_batch()
        allowed=self.active_batch()
        if isinstance(batch,bool) or not isinstance(batch,int) or batch<1 or batch>allowed:raise ValueError('批次不存在')
        first=(batch-1)*2500+1;last=batch*2500
        data=[]
        for eid,payload,state in self.ledger.store.db.execute('SELECT id,payload,state FROM events WHERE global_count BETWEEN ? AND ? AND valid=1 ORDER BY global_count,id',(first,last)):
            p,s=json.loads(payload),json.loads(state)
            data.append({'id':eid,'count':s['S'],'result':s['E'],'bet':p.get('b'),'profit':s['D'],'round':s['R'],'round_diff':s['F'],'round_profit':s['I'],'history_profit':s['L'],'funds':funds(s,self.ledger.initial),'end':s['Y']})
        history = [
            {'id': eid, 'count': hand, 'profit': profit}
            for eid, hand, profit in self.ledger.store.db.execute(
                "SELECT id,global_count,json_extract(state,'$.D') FROM events "
                "WHERE valid=1 ORDER BY global_count,id")
        ]
        return {'batch':batch,'first_count':first,'last_count':last,'rows':data,
                'organizer_history':history}

    def round_rows(self,limit=100,offset=0):
        if not 1<=limit<=2500 or type(offset)!=int or offset<0:raise ValueError('查询数量无效')
        rows=self.ledger.store.db.execute("SELECT state FROM events WHERE json_extract(state,'$.W')!='' ORDER BY id DESC LIMIT ? OFFSET ?",(limit,offset))
        output=[]
        for raw, in rows:
            state=json.loads(raw);row={k:state[k] for k in 'W X Y Z AB AC AD'.split()}
            row['AC']=self.settled_funds(state);output.append(row)
        return output

    def overview(self):
        state=self.ledger.store.status()['state'] or zero()
        last=self.ledger.store.db.execute("SELECT state FROM events WHERE json_extract(state,'$.W')!='' ORDER BY id DESC LIMIT 1").fetchone() if state['S'] and (state['R']>1 or state['F']==0) else None
        last=json.loads(last[0]) if last else None
        return overview_data(state,self.ledger.initial,last,self.settled_funds(last) if last else None)

    def settled_funds(self,state):
        if state['AC']=='':return ''
        return str(Decimal(state['AC'])+Decimal(self.ledger.initial)-Decimal(state.get('_initial',self.initial_origin)))

    def chart(self,series,start=None,end=None,buckets=500):
        mappings={'current_diff':'F','history_diff':'K','round_profit':'T','history_profit':'L','manual_diff':'N','settled_profit':'X','settled_funds':'AC','funds':None,'current_rate':'H','history_rate':'J','original_round_profit':'I','recent_settled_profit':'X','recent_settled_total':'AD'}
        if series not in mappings:raise ValueError('走势图查询无效')
        if series.startswith('recent_settled_'):
            state=self.ledger.store.status()['state'] or zero()
            if not state['S'] or (state['R']==1 and state['F']!=0):return []
            rows=self.ledger.store.db.execute("SELECT state FROM events WHERE json_extract(state,'$.W')!='' ORDER BY id DESC LIMIT 30").fetchall()
            return [(s['W'],str(s[mappings[series]])) for s in reversed([json.loads(r[0]) for r in rows])]

        if start is None:start=0 if series=='funds' else 1
        if start<(0 if series=='funds' else 1) or not 1<=buckets<=2000:raise ValueError('走势图查询无效')
        status=self.ledger.store.status()
        end=status['count'] if end is None else end
        if end<start:return []
        width=max(1,(end-start+1+buckets-1)//buckets)
        output=[];bucket=None;selected=[]
        def finish():
            if not selected:return
            candidates=[selected[0],min(selected,key=lambda x:x[1]),max(selected,key=lambda x:x[1]),selected[-1]]
            output.extend((point[0],point[1]) for point in sorted(set(candidates),key=lambda point:point[2]))
        included="(valid=1 OR (json_type(payload,'$.u') IN ('integer','real') AND json_extract(payload,'$.u')!=0))" if series=='funds' else 'valid=1'
        query='SELECT id,global_count,state FROM events WHERE '+included+' AND global_count BETWEEN ? AND ? ORDER BY global_count,id'
        for event_id,count,raw in self.ledger.store.db.execute(query,(start,end)):
            state=json.loads(raw);value=funds(state,self.ledger.initial) if series=='funds' else self.settled_funds(state) if series=='settled_funds' else state[mappings[series]]
            if series in ('current_rate','history_rate'):
                denominator=state['G'] if series=='current_rate' else state['S']
                if not denominator:continue
                value=Decimal(value)*100/denominator
            if value=='':continue
            number=Decimal(str(value));group=(count-start)//width
            if bucket!=group:
                finish();selected=[];bucket=group
            # Keep bounded memory even for millions of rows in a single bucket.
            point=(count,number,event_id)
            if not selected:selected=[point]
            else:
                first=selected[0];minimum=min(selected+[point],key=lambda x:x[1]);maximum=max(selected+[point],key=lambda x:x[1]);selected=[first,minimum,maximum,point]
        finish()
        if series == 'funds' and end == status['count']:
            live = (end, Decimal(str(funds(status['state'] or zero(), self.ledger.initial))))
            if not output or output[-1] != live:
                output.append(live)
        return [(x,str(y)) for x,y in output]

    def backup_now(self,directory=None):
        directory=Path(directory or self.auto.directory);directory.mkdir(parents=True,exist_ok=True)
        destination=directory/('manual-'+self.auto.identity+'-'+uuid.uuid4().hex+'.zip')
        manifest=backup(self.ledger.path,destination,audit=self.workspace.audit)
        checked=verify_archive(destination,lambda restored:check_database(restored,full=True),audit=self.workspace.audit)
        return {'path':str(destination),'manifest':manifest,'verification':checked['verification'],'restore_verification_seconds':checked['seconds']}

    def retry_backup(self,directory=None):
        if directory:
            directory=Path(directory).resolve();directory.mkdir(parents=True,exist_ok=True)
            with self.ledger.store.db:self.ledger.store.db.execute('INSERT OR REPLACE INTO configuration VALUES(?,?)',('backup_directory',str(directory)))
            with self.ledger.store.db:self.ledger.store.db.execute('INSERT OR REPLACE INTO configuration VALUES(?,?)',('backup_owner',self.workspace.installation_id))
            self.auto.directory=directory
        self.workspace.audit.record('backup_retry_requested',self.ledger.path)
        if self.storage_error:
            self.backup_now();self.storage_error=False;self.warning=''
        result=self.auto.ensure_due_backup();self.blocked=result['status']=='failed';return result

    def export(self,destination,kind='history'):
        functions={'history':export_history,'rounds':export_rounds,'cash':export_cash_events}
        if kind not in functions:raise ValueError('导出类别无效')
        if kind=='history':
            return export_history(self.ledger.path,destination,
                symbol_direction=self.modification.settings()['direction'])
        return functions[kind](self.ledger.path,destination)

    def self_check(self,full=True):return check_database(self.ledger.path,full)

    def close(self,make_backup=True):
        if self.closed:return
        if make_backup:self.backup_now()
        self.ledger.close();self.closed=True


def overview_data(s,initial,last=None,last_funds=None):
    count=s['S'];banker=s['J'];real=Decimal(str(s['T'])) if count and s['F']!=0 else Decimal(0)
    balance=Decimal(funds(s,initial))
    return {'history_count':count,'banker':banker,'player':count-banker,
            'banker_rate':str(Decimal(banker)/count if count else Decimal(0)),
            'player_rate':str(Decimal(count-banker)/count if count else Decimal(0)),
            'history_diff':s['K'],'history_profit':s['L'],'initial':str(initial),'funds':str(balance),
            'zero_returns':s['M'],'manual_diff':s['N'],'round_count':s['G'],'round_profit':str(real),
            'next_round':1 if not count else s['R']+int(s['F']==0),
            'round_capital':str(balance-real),'settled_rounds':last['W'] if last else 0,
            'last_profit':str(last['X']) if last else '0','last_funds':str(last_funds) if last else str(initial),
            'cash_total':s['V'],'lead':'庄领先' if s['K']>0 else '闲领先' if s['K']<0 else '相等','lead_count':abs(s['K'])}
