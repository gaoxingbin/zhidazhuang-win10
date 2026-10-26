"""Thread-confined desktop operations reusing the original accounting engine."""
from decimal import Decimal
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
        setting=self.ledger.store.db.execute("SELECT value FROM configuration WHERE key='backup_directory'").fetchone()
        owner=self.ledger.store.db.execute("SELECT value FROM configuration WHERE key='backup_owner'").fetchone()
        directory=Path(setting[0]) if setting and owner and owner[0]==self.workspace.installation_id else self.workspace.root/'backups'
        self.auto=AutomaticLedger.attach(self.ledger,directory)
        self.blocked=False;self.closed=False;self.storage_error=False;self.warning='';self._goal_peak_cache=None
        # A committed boundary hand can survive a crash before archiving.
        self.blocked=self.auto.ensure_due_backup()['status']=='failed'

    def active_batch(self):
        count=self.ledger.store.status()['count']
        if self.blocked and count and count%2500==0:return count//2500
        return min(count//2500+1,(self.ledger.store.limit+2499)//2500)

    def snapshot(self,preview_amount=None,direction='庄'):
        status=self.ledger.store.status();state=status['state'] or zero()
        virtual=self.virtual.view()
        peak=self.target_peak(state,virtual)
        setting=self.ledger.store.db.execute("SELECT value FROM configuration WHERE key='target.goal'").fetchone()
        goal=setting[0] if setting else ''
        progression=None
        if goal:
            from target_progression import live_advice
            anchor_profit=Decimal(str(state['L']))-Decimal(virtual['real_round_profit'])
            effective_real=Decimal(virtual['real_round_profit'])+min(Decimal('0'),anchor_profit)
            progression=live_advice(state,goal,peak,virtual['target'],effective_real)
            virtual=dict(virtual,manual_target=virtual['target'],planned_target=str(progression['planned_target']),
                         target=str(progression['effective_target']))
            virtual['profit']=str(Decimal(virtual['real_round_profit'])-progression['effective_target'])
            virtual['assets']=str(Decimal(self.ledger.initial)+Decimal(virtual['profit']))
        strategy=dict(state,I=virtual['profit'])
        display=self.controls.view(strategy,preview_amount,direction)
        if progression:
            current=display['current']
            current.update(lower=progression['stake'],upper=progression['stake'],
                           text=progression['mode']+' '+str(progression['stake'])+'元')
            # Include carried historical REAL losses and both planned/manual
            # virtual targets in the visible weighted average. The preview
            # state and actual B/P ledger remain untouched.
            current['average']=-progression['net_average']
            if '无法达到' in progression['status']:current['text']=progression['status']
            progression={k:str(v) if isinstance(v,Decimal) else v for k,v in progression.items()}
        return {'status':status,'state':state,'funds':funds(state,self.ledger.initial),'display':display,
                'virtual':virtual,'strategy_state':strategy,
                'tiers':{side:self.controls.tiers(side) for side in ('current','history')},
                'target_goal':goal,'target_peak':peak,'target_progression':progression,
                'record_limit':self.ledger.store.limit,'input_batch':self.active_batch(),'backup':self.auto.last_backup,'backup_blocked':self.blocked,'warning':self.warning}

    def target_peak(self,state,virtual):
        # Derived, bounded cache; not a financial entry. Backups/corrections
        # reconstruct it from original events, so no progress is lost on reopen.
        last=self.virtual.latest_id();key=(virtual['session'],virtual['anchor_event'])
        old=self._goal_peak_cache
        after=old[1] if old and old[0]==key and old[1]<=last else virtual['anchor_event']
        peak=old[2] if old and old[0]==key and old[1]<=last else 0
        if state['F']<0 and peak<20:
            for raw, in self.ledger.store.db.execute('SELECT state FROM events WHERE id>? AND id<=? ORDER BY id',(after,last)):
                point=json.loads(raw);peak=max(peak,min(20,max(0,-int(point['F']))))
                if peak==20:break
        if state['F']>=0:peak=0
        self._goal_peak_cache=(key,last,peak)
        return peak

    def set_target_goal(self,value):
        text=str(value).strip()
        if text:
            from target_progression import build_plan
            text=str(build_plan(amount(text,positive=True))['target'])
        self.ledger.store._check_main_file()
        with self.ledger.store.db:
            self.ledger.store.db.execute("INSERT OR REPLACE INTO configuration VALUES('target.goal',?)",(text,))
        return self.snapshot()

    def record(self,result,bet=None,manual=False,cash=None,request_id=None):
        if self.blocked:raise ValueError('上一批备份未完成，请先点“重试备份”或选择其他备份目录')
        if result=='T':return self.snapshot()
        if result not in ('B','P',None):raise ValueError('结果只能为B或P')
        # Validate the entire input before creating a virtual session or
        # recording any real event. A negative stake must never silently turn
        # into a zero-dollar wager; zero itself remains valid for B/P tracking.
        stake=amount(bet if bet is not None and str(bet).strip() else 0) if result else None
        if stake is not None and stake<0:
            raise ValueError('下注金额不能为负数')
        event={'a':result,'b':stake,'c':1 if manual else 0,'_rules':'20261020'}
        if cash is not None:event['u']=amount(cash)
        # Only an omitted ID creates a new real event. An explicitly blank or
        # non-string retry ID must never silently become a new UUID: doing so
        # could double-book an actual B/P bet after a network/UI retry.
        if request_id is None:
            request_id=uuid.uuid4().hex
        elif not isinstance(request_id,str) or not request_id.strip():
            raise ValueError('真实下注提交编号无效')
        # A retry may arrive after the original hand closed its round.
        # Check the persisted request before opening a *new* virtual session:
        # otherwise a replay creates an empty next-round session even though
        # no real hand is added. Ledger.record still performs its own
        # idempotency check for the normal new-event path.
        existing=self.ledger.store.db.execute(
            'SELECT payload FROM events WHERE request_id=?',(request_id,)
        ).fetchone()
        if existing:
            if existing[0]!=json.dumps(event,ensure_ascii=False,sort_keys=True,allow_nan=False):
                raise ValueError('提交编号冲突')
            return self.snapshot()
        # Fail closed at the valid-hand capacity BEFORE opening a new virtual
        # session.  A rejected 3,000,001st B/P must not change virtual state.
        # Keep the persisted-ID retry check above this guard: an already saved
        # hand may be retried safely even after the limit has been reached.
        # Cash-only events do not consume a B/P hand and remain permitted.
        if result in ('B', 'P') and self.ledger.store.status()['count'] >= self.ledger.store.limit:
            raise ValueError('已达到当前版本300万口容量，历史数据保留，请等待经验证的升级版本')
        self.virtual.session()
        try:response=self.auto.record(request_id,event)
        except Exception as error:
            existing=self.ledger.store.db.execute('SELECT payload FROM events WHERE request_id=?',(request_id,)).fetchone()
            if existing and existing[0]==json.dumps(event,ensure_ascii=False,sort_keys=True,allow_nan=False):
                self.blocked=True;self.storage_error=True
                self.warning='该口已保存，但后续操作异常。已停止继续录入，重试备份完成前请勿重复记账：'+str(error)
                return self.snapshot()
            raise
        self.blocked=response['backup']['status']=='failed'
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
        current=self.snapshot()
        planned=Decimal(str(current['virtual'].get('planned_target','0')))
        prepared=False
        if target==0:
            if planned>0:self.backup_now();prepared=True
            self.set_target_goal('')
        elif Decimal(str(target))<planned:
            raise ValueError('总额低于计划虚拟目标；请先修改或清空预盈')
        else:target=amount(Decimal(str(target))-planned)
        if Decimal(str(self.virtual.view()['target']))==Decimal(str(target)):return self.snapshot()
        if not prepared:self.backup_now()
        self.virtual.set_total(target)
        return self.snapshot()

    def reset_virtual(self):
        if self.blocked:raise ValueError('请先完成备份恢复检查')
        self.backup_now();self.set_target_goal('');self.virtual.reset();self._goal_peak_cache=None;return self.snapshot()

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
        return {'batch':batch,'first_count':first,'last_count':last,'rows':data}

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
        end=self.ledger.store.status()['count'] if end is None else end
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
