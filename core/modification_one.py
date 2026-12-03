"""Modification one projections. Decimal money; raw B/P results never swapped.
Manual time, money recovery and B/P return boundaries are independent.
"""
from decimal import Decimal, ROUND_HALF_UP
from dataclasses import dataclass, field
from downwind_recovery import Downwind,rate_value
import json
import time
from count_dynamic import advance as advance_counts, quotes as count_quotes, selected_view
from available_stakes import available_stakes,budget_value
from b9_plan import addition as b9_addition, target as b9_target, dynamic as dynamic_values, nodes as b9_nodes
D=Decimal
NODES=((5,D(10)),(10,D(20)),(15,D(70)),(20,D(1000)))

def goal_nodes(goal):
    """Keep early stage amounts proportional; allocate the remaining budget at hand 20.

    Existing 1,000 => 1,100 remains unchanged. For 2,000 the stages are
    20, 40, 140 and 1,900, totaling 2,100 rather than 2,200.
    """
    goal=positive(goal)
    if goal==D(1000):
        # Retain both the original amounts and their numeric representation.
        return NODES
    total=(goal*D('1.05')).quantize(D('0.01'),rounding=ROUND_HALF_UP)
    left=total;result=[]
    for threshold,amount in NODES[:3]:
        # Keep the original proportional scaling of the first three stages.
        allocated=min(left,(amount*goal/D(1000)).quantize(D('0.01'),rounding=ROUND_HALF_UP))
        result.append((threshold,allocated))
        left-=allocated
    result.append((20,left))
    return tuple(result)

DEFAULT_DISCIPLINE=['利润来自于下风中的码洞、胜率的回归，以及胜进金额与加权平均负之间的码差。','做好应对下风六百口、历时三百小时的思想与资金准备。','以上两点是只打{side}操盘的核心理论，请务必悟透并执行。','胜进只在一倍注码内，超一倍即为负追。','加注看码洞与加权平均。']
DISCIPLINE_ADDED_217=DEFAULT_DISCIPLINE[3:]
def integer(x):return int(D(str(x)).quantize(D(1),rounding=ROUND_HALF_UP))
def positive(value):
    try:v=D(str(value))
    except Exception:raise ValueError('请输入有效正数')
    if not v.is_finite() or v<=0:raise ValueError('请输入有效正数')
    return v

def net(result,stake,direction='B'):
    stake=D(str(stake))
    return (stake*(D('.95') if direction=='B' else D(1))).quantize(D('.01'),rounding=ROUND_HALF_UP) if result==direction else -stake

def duration(count,rate):
    if rate in ('',None):return None
    rate=positive(rate)
    # Keep fractional minutes rather than inventing a rounding rule.
    minutes=D(count)*60/rate;hours=int(minutes//60)
    return {'hours':hours,'minutes':str(minutes-D(hours)*60),'hours_decimal':str(D(count)/rate)}

@dataclass
class Summary:
    direction:str='B'
    goal:D=D(1000)
    count:int=0
    diff:int=0
    real:D=D(0)
    # Real P/B net for the entire current round, unaffected by a virtual-only reset.
    real_for_average:D=D(0)
    target:D=D(0)
    manual_target:D=D(0)
    auto_target:D=D(0)
    target_auto:D=D(0)
    reached:set=field(default_factory=set)
    reserve_budget:object=None
    money_diff:int=0
    money_number:int=1
    money_real:D=D(0)
    money_target:D=D(0)
    # Funding-cycle-only audit counters. Never used for betting or settlement.
    money_manual_added:D=D(0)
    money_stage_added:D=D(0)
    money_b9_added:D=D(0)
    money_other_auto_added:D=D(0)
    money_virtual_resets:int=0
    money_ordinary_returns:int=0
    money_peak:D=D(0)
    money_active:bool=False
    money_start:int=0
    # Display-only observations: never participate in staking, settlement or virtual funds.
    money_max_downwind:int=0
    money_max_capacity:object=None
    money_max_upwind:int=0
    dynamic_choice:object=None
    dynamic_stake_limit:object=None
    money_capacity_partial:bool=False
    money_max_capacity_details:object=None
    money_rounds:list=field(default_factory=list)
    money_max_average:int=0
    money_tiers:list=field(default_factory=list)
    return_number:int=1
    return_diff:int=0
    return_start:int=0
    return_peak:int=0
    return_positions:list=field(default_factory=list)
    return_side:str=''
    returns:list=field(default_factory=list)
    b9_enabled:bool=False
    b9_stake:D=D(15)
    b9_baseline:object=None
    b9_max_deficit:int=0
    b9_rows:list=field(default_factory=list)
    # 238: automatic virtual-profit additions (预盈分档 / B9) can be switched off;
    # manual virtual additions are never affected.
    auto_enabled:bool=True
    count_boundaries:dict=field(default_factory=dict)
    def reset_b9(self):
        self.count_boundaries.clear()
        self.b9_baseline=None;self.b9_max_deficit=0
    def b9_preview(self,diff,need):
        deficit=max(0,-diff)
        if not self.b9_enabled or self.b9_baseline is None or deficit<=self.b9_max_deficit:return D(0)
        return b9_addition(deficit,self.b9_baseline,need,deficit,self.b9_stake)
    def close_money(self,reason='automatic',event_id=None):
        """Close ONLY this capital cycle. B/P streaks, past cash and history do not reset."""
        if self.count<=self.money_start:
            raise ValueError('当前资金回合没有新增有效口数，不能重复结束')
        self.observe_capacity()
        reserve=available_stakes(self.reserve_budget,self.money_real,self.money_diff)
        remaining=max(D(0),self.money_target-self.money_real)
        self.money_rounds.append({
            'number':self.money_number,'max_assets':str(self.money_peak),
            'max_average':self.money_max_average,'tiers':list(self.money_tiers),
            'end':self.count,'end_event':event_id,'type':reason,
            'hands':self.count-self.money_start,'real_profit':str(self.money_real),
            'virtual_goal':str(self.money_target),'unrecovered_goal':str(remaining),
            'direction':self.direction,'max_downwind':-self.money_max_downwind,
            'max_upwind':self.money_max_upwind,'end_diff':self.money_diff,
            'max_capacity':self.money_max_capacity,
            'capacity_partial':self.money_capacity_partial,
            'max_capacity_details':dict(self.money_max_capacity_details) if self.money_max_capacity_details else None
        })
        if reserve['remaining'] is not None:self.reserve_budget=D(reserve['remaining'])
        self.money_diff=0
        self.money_number+=1
        self.money_start=self.count
        self.money_max_downwind=0;self.money_max_upwind=0;self.money_max_capacity=None
        self.money_capacity_partial=False;self.money_max_capacity_details=None
        self.money_real=D(0);self.money_target=D(0)
        self.money_manual_added=D(0);self.money_stage_added=D(0)
        self.money_b9_added=D(0);self.money_other_auto_added=D(0)
        self.money_virtual_resets=0;self.money_ordinary_returns=0
        self.money_peak=D(0);self.money_active=False;self.money_max_average=0

    def adjust_real(self, profit):
        self.real+=profit
        self.real_for_average+=profit
        self.money_real+=profit
        self.money_peak=max(self.money_peak,-self.money_real)

    def observe_capacity(self):
        """Observe real-asset capacity using the unrounded real-loss average.

        Virtual targets and the selected dynamic tier cannot change this metric.
        Unknown historical budgets remain excluded.
        """
        if self.count<=self.money_start:return
        if self.reserve_budget is None:
            self.money_capacity_partial=True
            return
        reserve=available_stakes(self.reserve_budget,self.money_real,self.money_diff)
        capacity=reserve['capacity']
        if capacity is not None and (self.money_max_capacity is None or capacity>self.money_max_capacity):
            self.money_max_capacity=capacity
            exact_average=D(reserve['real_loss'])/D(reserve['deficit'])
            self.money_max_capacity_details={'basis':'real_average','choice':self.dynamic_choice,
                'stake':str(exact_average),'real_loss':reserve['real_loss'],'deficit':reserve['deficit'],
                'remaining':reserve['remaining'],'count':self.count}

    def weighted_average(self):
        """240: 平均负 = real casino loss only ÷ downwind hands (no virtual additions).

        Used by the visible average and the funding peak. Manual/automatic
        virtual additions are now separate per-hand items of the 注码组合.
        """
        need=-self.real_for_average
        return need/D(-self.diff) if self.diff<0 and need>0 else None
    def per_hand(self,amount):
        """240: an addition spread over the current downwind hands (unrounded)."""
        return D(amount)/D(-self.diff) if self.diff<0 and D(amount)>0 else None

    def observe_average(self):
        # The new funding cycle cannot record a peak before its first hand.
        if self.count<=self.money_start:return
        average=self.weighted_average()
        if average is not None:
            # The display and historical peak both use ROUND_HALF_UP.
            self.money_max_average=max(self.money_max_average,integer(average))

    def virtual(self,amount,source='manual',kind=None):
        amount=D(str(amount));self.target+=amount;self.money_target+=amount
        if source=='automatic':
            self.auto_target+=amount
            self.target_auto+=amount
            if kind=='stage':self.money_stage_added+=amount
            elif kind=='b9':self.money_b9_added+=amount
            else:self.money_other_auto_added+=amount
        else:
            self.manual_target+=amount
            self.money_manual_added+=amount
        if self.money_target-self.money_real>0:self.money_active=True
        self.observe_average()
    def record(self,result,profit,extra_virtual=D(0),auto_stages=True):
        self.count+=1;self.diff+=1 if result==self.direction else -1
        self.money_diff+=1 if result==self.direction else -1
        # Adverse and favorable peaks are independent within the funding cycle.
        self.money_max_downwind=min(self.money_max_downwind,self.money_diff)
        self.money_max_upwind=max(self.money_max_upwind,self.money_diff)
        advance_counts(self.count_boundaries,max(0,-self.diff),result!=self.direction)
        profit=D(str(profit));self.real+=profit;self.real_for_average+=profit;self.money_real+=profit
        deficit=max(0,-self.diff)
        if deficit>=5 and len(self.reached)<len(NODES):
            for threshold,addition in (b9_nodes(self.b9_stake) if self.b9_enabled else goal_nodes(self.goal)):
                if deficit>=threshold and threshold not in self.reached:
                    self.reached.add(threshold)
                    if auto_stages and self.auto_enabled:self.virtual(addition,'automatic',kind='stage')
        if deficit>=20 and self.b9_baseline is None:
            self.b9_baseline=max(D(0),self.manual_target+self.auto_target-self.real_for_average)/D(deficit)
        if self.b9_enabled and self.b9_baseline is not None and deficit>self.b9_max_deficit and deficit>=30 and deficit%10==0:
            need=self.manual_target+self.auto_target-self.real_for_average
            extra=self.b9_preview(self.diff,need)
            goal=b9_target(deficit,self.b9_baseline,self.b9_stake)
            self.b9_rows.append({'count':self.count,'node':deficit,'denominator':deficit,'baseline':str(self.b9_baseline),'stake':str(self.b9_stake),'before':str(need/D(deficit)),'target':str(goal) if goal is not None else None,'addition':str(extra)})
            if extra and self.auto_enabled:self.virtual(extra,'automatic',kind='b9')
        if extra_virtual and self.auto_enabled:self.virtual(extra_virtual,'automatic',kind='b9')
        self.b9_max_deficit=max(self.b9_max_deficit,deficit)
        self.observe_average()
        self.money_peak=max(self.money_peak,-self.money_real)
        # Observe only after all automatic additions have settled for this hand.
        self.observe_capacity()
        outstanding=self.money_target-self.money_real
        if outstanding>0:self.money_active=True
        if self.money_active and outstanding<=0:
            self.close_money('automatic')
        self.return_diff+=1 if result=='B' else -1
        peak=abs(self.return_diff)
        if peak>self.return_peak:
            self.return_peak=peak;self.return_positions=[self.count];self.return_side=result
        elif peak and peak==self.return_peak:self.return_positions.append(self.count)
        if self.return_diff==0 and self.return_peak:
            for pos in self.return_positions:
                self.returns.append({'number':self.return_number,'side':self.return_side,'peak':self.return_peak,'to_peak':pos-self.return_start,'to_zero':self.count-pos,'total':self.count-self.return_start})
            self.return_number+=1;self.return_start=self.count;self.return_peak=0;self.return_positions=[]
    def view(self):
        need=self.target-self.real
        # Each source is counted exactly once, even after a virtual-only reset:
        # physical losses + manual virtual entries + automatically accrued stages.
        need_average=self.manual_target+self.auto_target-self.real_for_average
        deficit=max(0,-self.diff)
        avg=self.weighted_average()
        total=D(0);distribution=[]
        for threshold,addition in (b9_nodes(self.b9_stake) if self.b9_enabled else goal_nodes(self.goal)):
            total+=addition
            distribution.append({'deficit':threshold,'addition':str(addition),'cumulative':str(total)})
        manual_avg=self.per_hand(self.manual_target);auto_avg=self.per_hand(self.auto_target)
        return {'auto_enabled':self.auto_enabled,'manual_average':str(manual_avg) if manual_avg is not None else None,'auto_average':str(auto_avg) if auto_avg is not None else None,'count_dynamic':count_quotes(deficit,need_average,self.count_boundaries,self.direction),'reserve':available_stakes(self.reserve_budget,self.money_real,self.money_diff),'count':self.count,'diff':self.diff,'real':str(self.real),'real_for_average':str(self.real_for_average),'target':str(self.target),'manual_target':str(self.manual_target),'auto_target':str(self.auto_target),'average_need':str(need_average),'profit':str(-need),'average':str(integer(avg)) if avg is not None else '—','average_exact':str(avg) if avg is not None else None,'dynamic':dynamic_values(avg,self.b9_stake if self.b9_enabled else None),'b9':{'enabled':self.b9_enabled,'stake':str(self.b9_stake),'baseline':str(self.b9_baseline) if self.b9_baseline is not None else None,'max_deficit':self.b9_max_deficit,'rows':list(self.b9_rows)},'max_assets':str(self.money_peak),'money_rounds':self.money_rounds,'max_average':self.money_max_average,'money_tiers':list(self.money_tiers),'money_number':self.money_number,'money_hands':self.count-self.money_start,'money_max_downwind':self.money_max_downwind,'money_max_capacity':self.money_max_capacity,'money_max_upwind':self.money_max_upwind,'money_capacity_partial':self.money_capacity_partial,'money_max_capacity_details':self.money_max_capacity_details,'money_profit':str(self.money_real),'money_goal':str(self.money_target),
            'money_manual_added':str(self.money_manual_added),'money_stage_added':str(self.money_stage_added),
            'money_b9_added':str(self.money_b9_added),'money_other_auto_added':str(self.money_other_auto_added),
            'money_virtual_resets':self.money_virtual_resets,'money_ordinary_returns':self.money_ordinary_returns,
            'money_target_audit_ok':self.money_target==(self.money_manual_added+self.money_stage_added+self.money_b9_added+self.money_other_auto_added),
            'money_pending':str(max(D(0),self.money_target-self.money_real)),
            'money_real_loss':str(max(D(0),-self.money_real)),'returns':sorted(self.returns,key=lambda x:-x['peak']),'return_current':{'number':self.return_number,'side':self.return_side,'peak':self.return_peak,'positions':self.return_positions,'count':self.count-self.return_start},'reached':sorted(self.reached),'distribution':distribution}

class Rules:
    """Projections are rebuilt from corrected valid events, never from stale totals."""
    def __init__(self,controller):
        self.controller=controller;self.db=controller.ledger.store.db
        with self.db:
            self.db.execute('CREATE TABLE IF NOT EXISTS modification_settings(key TEXT PRIMARY KEY,value TEXT NOT NULL)')
            for k,v in [('direction','B'),('current.goal','1000'),('history.goal','1000'),('clock.rate',''),('recovery.rate','100'),('clock.boundaries','[]'),('wage.segments','[]')]:self.db.execute('INSERT OR IGNORE INTO modification_settings VALUES(?,?)',(k,v))
            # 217: append the two new discipline lines once to a user-saved text; keep the original lines untouched.
            saved=self.db.execute("SELECT value FROM modification_settings WHERE key='discipline'").fetchone()
            if saved and not self.db.execute("SELECT 1 FROM modification_settings WHERE key='discipline.added.217'").fetchone():
                text=saved[0];missing=[t for t in DISCIPLINE_ADDED_217 if t not in text]
                if missing:self.db.execute("UPDATE modification_settings SET value=? WHERE key='discipline'",(text.rstrip('\n')+'\n'+'\n'.join(missing),))
            self.db.execute("INSERT OR IGNORE INTO modification_settings VALUES('discipline.added.217','1')")
        with self.db:
            self.db.execute('CREATE TABLE IF NOT EXISTS money_manual_closures(anchor_event INTEGER PRIMARY KEY, created_ns INTEGER NOT NULL, end_count INTEGER NOT NULL)')
        with self.db:
            self.db.execute('CREATE TABLE IF NOT EXISTS money_tier_changes(id INTEGER PRIMARY KEY,anchor_event INTEGER NOT NULL,created_ns INTEGER NOT NULL,tiers TEXT NOT NULL)')
            if not self.db.execute('SELECT 1 FROM money_tier_changes LIMIT 1').fetchone():
                self.db.execute('INSERT INTO money_tier_changes(anchor_event,created_ns,tiers) VALUES(?,?,?)',
                    (self.latest_id(),time.time_ns(),json.dumps({side:[str(v) for v in controller.controls.tiers(side)] for side in ('current','history')})))
        with self.db:
            self.db.execute('CREATE TABLE IF NOT EXISTS money_average_observed(side TEXT NOT NULL,start_count INTEGER NOT NULL,peak INTEGER NOT NULL,closed INTEGER NOT NULL,tiers TEXT NOT NULL,PRIMARY KEY(side,start_count))')
        with self.db:
            self.db.execute('CREATE TABLE IF NOT EXISTS b9_changes(id INTEGER PRIMARY KEY,anchor_event INTEGER NOT NULL,created_ns INTEGER NOT NULL,value TEXT NOT NULL)')
            if not self.db.execute('SELECT 1 FROM b9_changes LIMIT 1').fetchone():
                # Upgrade activates only AFTER the existing ledger; never rewrite old events.
                self.db.execute('INSERT INTO b9_changes(anchor_event,created_ns,value) VALUES(?,?,?)',
                    (self.latest_id(),time.time_ns(),json.dumps({'enabled':True,'stake':str((D(self.settings()['current.goal'])*15/1000).quantize(D('.01'),rounding=ROUND_HALF_UP))})))
        with self.db:self.db.execute('CREATE TABLE IF NOT EXISTS reserve_budget_changes(id INTEGER PRIMARY KEY,anchor_event INTEGER NOT NULL,created_ns INTEGER NOT NULL,amount TEXT NOT NULL)')
        with self.db:
            self.db.execute('CREATE TABLE IF NOT EXISTS dynamic_choice_changes(id INTEGER PRIMARY KEY,anchor_event INTEGER NOT NULL,created_ns INTEGER NOT NULL,value TEXT NOT NULL)')
            if not self.db.execute('SELECT 1 FROM dynamic_choice_changes LIMIT 1').fetchone():
                self.db.execute('INSERT INTO dynamic_choice_changes(anchor_event,created_ns,value) VALUES(?,?,?)',
                    (self.latest_id(),time.time_ns(),self.settings().get('dynamic.choice','count:80:0')))
        with self.db:
            self.db.execute('CREATE TABLE IF NOT EXISTS virtual_auto_overrides(id INTEGER PRIMARY KEY,anchor_event INTEGER NOT NULL,created_ns INTEGER NOT NULL,amount TEXT NOT NULL)')
        with self.db:
            # 238: automatic virtual-profit additions default OFF from the upgrade on.
            # Anchored after the existing ledger, so every earlier hand keeps its
            # original additions; the user can switch them back on at any time.
            self.db.execute('CREATE TABLE IF NOT EXISTS auto_virtual_switch_changes(id INTEGER PRIMARY KEY,anchor_event INTEGER NOT NULL,created_ns INTEGER NOT NULL,enabled INTEGER NOT NULL)')
            # 240: remember where 平均负 became real-only, so earlier funding-cycle
            # peaks keep their original (weighted) label in the history.
            if not self.db.execute("SELECT 1 FROM modification_settings WHERE key='average.real.since'").fetchone():
                last=self.db.execute('SELECT state FROM events WHERE valid=1 ORDER BY id DESC LIMIT 1').fetchone()
                self.db.execute("INSERT INTO modification_settings VALUES('average.real.since',?)",(str(json.loads(last[0])['S'] if last else 0),))
            if not self.db.execute('SELECT 1 FROM auto_virtual_switch_changes LIMIT 1').fetchone():
                self.db.execute('INSERT INTO auto_virtual_switch_changes(anchor_event,created_ns,enabled) VALUES(?,?,0)',
                    (self.latest_id(),time.time_ns()))
        self.cache=None;self.replay=None

    def set_auto_target(self, target):
        self.controller.ledger.store._check_main_file()
        with self.db:
            self.db.execute(
                'INSERT INTO virtual_auto_overrides(anchor_event,created_ns,amount) VALUES(?,?,?)',
                (self.latest_id(), time.time_ns(), str(target)),
            )
        self.cache = self.replay = None

    def auto_virtual_enabled(self):
        row=self.db.execute('SELECT enabled FROM auto_virtual_switch_changes ORDER BY id DESC LIMIT 1').fetchone()
        return bool(row[0]) if row else True
    def set_auto_virtual_enabled(self,enabled):
        if self.controller.blocked:raise ValueError('备份核对未完成，暂不可修改')
        if bool(enabled)==self.auto_virtual_enabled():return
        self.controller.ledger.store._check_main_file()
        with self.db:self.db.execute('INSERT INTO auto_virtual_switch_changes(anchor_event,created_ns,enabled) VALUES(?,?,?)',
            (self.latest_id(),time.time_ns(),1 if enabled else 0))
        self.cache=None;self.replay=None
    def set_reserve_budget(self,value):
        if self.controller.blocked:raise ValueError('备份核对未完成，暂不可修改总资产')
        value=budget_value(value);self.controller.ledger.store._check_main_file()
        with self.db:self.db.execute('INSERT INTO reserve_budget_changes(anchor_event,created_ns,amount) VALUES(?,?,?)',(self.latest_id(),time.time_ns(),str(value)))
        self.cache=None;self.replay=None
    def set_b9(self,enabled,stake):
        if self.controller.blocked:raise ValueError('备份核对未完成，暂不可修改')
        stake=positive(stake)
        if stake!=stake.quantize(D('.01')) or stake>D(1000000000):raise ValueError('起始注最多两位小数，且不超过十亿')
        self.controller.ledger.store._check_main_file()
        with self.db:self.db.execute('INSERT INTO b9_changes(anchor_event,created_ns,value) VALUES(?,?,?)',
            (self.latest_id(),time.time_ns(),json.dumps({'enabled':bool(enabled),'stake':str(stake)})))
        self.cache=None;self.replay=None
    def save_money_tiers(self,current,history):
        tiers={'current':list(map(str,current)),'history':list(map(str,history))}
        last=self.db.execute('SELECT tiers FROM money_tier_changes ORDER BY id DESC LIMIT 1').fetchone()
        if last and json.loads(last[0])==tiers:return
        with self.db:
            self.db.execute('INSERT INTO money_tier_changes(anchor_event,created_ns,tiers) VALUES(?,?,?)',
                            (self.latest_id(),time.time_ns(),json.dumps(tiers)))
        self.cache=None;self.replay=None
    def finish_money_round(self):
        """Explicit manual funding-cycle boundary; never mark unrealized virtual profit as cash."""
        if self.controller.blocked:raise ValueError('备份核对未完成，暂不可结束资金回合')
        current=self.projection()['current']
        if current['money_hands']<=0:raise ValueError('这一资金回合尚无新增有效口数，无法重复结束')
        last=self.db.execute('SELECT id,state FROM events WHERE valid=1 ORDER BY id DESC LIMIT 1').fetchone()
        if last is None:raise ValueError('没有可结束的资金回合')
        anchor=last[0]
        if self.db.execute('SELECT 1 FROM money_manual_closures WHERE anchor_event=?',(anchor,)).fetchone():
            raise ValueError('当前口数的资金回合已经手动结束，请先记录下一口')
        count=json.loads(last[1])['S']
        self.controller.ledger.store._check_main_file()
        with self.db:
            self.db.execute('INSERT INTO money_manual_closures(anchor_event,created_ns,end_count) VALUES(?,?,?)',
                            (anchor,time.time_ns(),count))
        self.cache=None;self.replay=None
        return self.projection()['current']
    def settings(self):return dict(self.db.execute('SELECT key,value FROM modification_settings'))
    def set(self,key,value):
        if key not in ('current.goal','history.goal','clock.rate','recovery.rate','discipline','wage.rate','dynamic.choice'):raise ValueError('设置项无效')
        if key=='dynamic.choice':
            parts=str(value).split(':')
            if len(parts)!=3 or parts[0] not in ('count','amount') or parts[1] not in ('90','80','70','60','50','40') or parts[2] not in tuple(map(str,range(13))):raise ValueError('动态档位无效')
        if key.endswith('.goal'):value=str(positive(value))
        if key=='clock.rate' and value!='':value=str(positive(value))
        if key=='recovery.rate':value=rate_value(value)
        if key=='discipline':
            if not isinstance(value,str) or len(value)>10000:raise ValueError('文案过长')
        if key=='wage.rate':
            value=str(positive(value));settings=self.settings();segments=json.loads(settings['wage.segments'])
            anchor=self.latest_id()
            if not segments:segments=[{'after':0,'rate':value}]
            elif segments[-1]['rate']!=value:segments.append({'after':anchor,'rate':value})
            key='wage.segments';value=json.dumps(segments)
        if self.settings().get(key)==str(value):return
        self.controller.ledger.store._check_main_file()
        with self.db:
            self.db.execute('INSERT OR REPLACE INTO modification_settings VALUES(?,?)',(key,str(value)))
            if key=='dynamic.choice':
                self.db.execute('INSERT INTO dynamic_choice_changes(anchor_event,created_ns,value) VALUES(?,?,?)',
                    (self.latest_id(),time.time_ns(),str(value)))
        self.cache=None
    def latest_id(self):return self.db.execute('SELECT COALESCE(MAX(id),0) FROM events').fetchone()[0]
    def finish_clock(self):
        settings=self.settings();bounds=json.loads(settings['clock.boundaries']);last=bounds[-1]['end'] if bounds else 0;end=self.latest_id()
        if not self.db.execute('SELECT 1 FROM events WHERE id>? AND id<=? AND valid=1',(last,end)).fetchone():raise ValueError('当前回合没有有效口数')
        positive(settings['clock.rate'])
        bounds.append({'end':end,'rate':settings['clock.rate']})
        with self.db:self.db.execute("UPDATE modification_settings SET value=? WHERE key='clock.boundaries'",(json.dumps(bounds),))
        self.cache=None
    def projection(self):
        settings=self.settings();latest=self.latest_id();signature=(tuple(sorted(settings.items())),tuple(self.db.execute("SELECT key,value FROM configuration WHERE key IN ('virtual.revision','history.revision')")));stamp=(latest,signature)
        if self.cache and self.cache[0]==stamp:return self.cache[1]
        direction=settings['direction'];after=0
        if self.replay and self.replay['signature']==signature and latest>=self.replay['last']:
            old=self.db.execute('SELECT state FROM events WHERE id=?',(self.replay['last'],)).fetchone()
            if old and old[0]==self.replay['last_state']:after=self.replay['last']
        summaries=self.replay['summaries'] if after else {side:Summary(direction,D(settings[side+'.goal'])) for side in ('current','history')}
        recovery=self.replay['recovery'] if after else Downwind()
        # Anchor manual additions to event IDs, so corrections retain attribution.
        additions={};timeline={}
        for anchor,amount,stamp_ns in self.db.execute('SELECT a.event_id,v.amount,v.created_ns FROM virtual_entries v JOIN virtual_entry_anchors a USING(request_id)'):
            timeline.setdefault(anchor,[]).append((stamp_ns,'addition',D(amount)))
        for anchor,stamp_ns in self.db.execute("SELECT s.anchor_event,s.created_ns FROM virtual_sessions s JOIN virtual_provenance p ON p.session_id=s.id WHERE p.kind='manual'"):
            timeline.setdefault(anchor,[]).append((stamp_ns,'reset',D(0)))
        for anchor,stamp_ns in self.db.execute('SELECT anchor_event,created_ns FROM money_manual_closures'):
            timeline.setdefault(anchor,[]).append((stamp_ns,'money_close',D(0)))
        for anchor,stamp_ns,tiers in self.db.execute('SELECT anchor_event,created_ns,tiers FROM money_tier_changes'):
            timeline.setdefault(anchor,[]).append((stamp_ns,'tiers',json.loads(tiers)))
        for anchor,stamp_ns,value in self.db.execute('SELECT anchor_event,created_ns,value FROM b9_changes ORDER BY id'):
            timeline.setdefault(anchor,[]).append((stamp_ns,'b9',json.loads(value)))
        for anchor,stamp_ns,value in self.db.execute('SELECT anchor_event,created_ns,amount FROM reserve_budget_changes ORDER BY id'):
            timeline.setdefault(anchor,[]).append((stamp_ns,'reserve_budget',D(value)))
        for anchor,stamp_ns,value in self.db.execute('SELECT anchor_event,created_ns,value FROM dynamic_choice_changes ORDER BY id'):
            timeline.setdefault(anchor,[]).append((stamp_ns,'dynamic_choice',value))
        for anchor,stamp_ns,value in self.db.execute('SELECT anchor_event,created_ns,amount FROM virtual_auto_overrides ORDER BY id'):
            timeline.setdefault(anchor,[]).append((stamp_ns,'auto_target',D(value)))
        for anchor,stamp_ns,value in self.db.execute('SELECT anchor_event,created_ns,enabled FROM auto_virtual_switch_changes ORDER BY id'):
            timeline.setdefault(anchor,[]).append((stamp_ns,'auto_switch',bool(value)))
        def anchored(eid):
            # Windows' clock can assign an identical timestamp to a manual
            # reset and the entry created immediately after it.  The session
            # reset is the logical boundary and must win that tie.
            for _,kind,value in sorted(timeline.get(eid,[]),key=lambda x:(x[0],0 if x[1]=='reset' else 1)):
                if kind=='dynamic_choice':
                    for summary in summaries.values():summary.dynamic_choice=value
                elif kind=='auto_switch':
                    for summary in summaries.values():summary.auto_enabled=value
                elif kind=='auto_target':
                    current = summaries['current']
                    # Change only the effective virtual target. Keep earned
                    # stage markers and the historical funding-cycle audit.
                    current.target += value - current.target_auto
                    current.target_auto = value
                    current.auto_target = value
                    current.observe_average()
                elif kind=='reserve_budget':
                    for summary in summaries.values():summary.reserve_budget=value
                elif kind=='b9':
                    cur=summaries['current'];cur.b9_enabled=value['enabled'];cur.b9_stake=D(value['stake'])
                    summaries['history'].dynamic_stake_limit=cur.b9_stake if cur.b9_enabled else None
                elif kind=='tiers':
                    for side,summary in summaries.items():summary.money_tiers=list(value[side])
                elif kind=='money_close':
                    for summary in summaries.values():
                        if summary.count>summary.money_start:
                            summary.close_money('manual',eid)
                elif kind=='reset':
                    # A virtual-only restart deliberately clears the virtual
                    # profit/subtotal while keeping actual B/P loss as the
                    # average's separate real_for_average input.
                    # Never re-charge an automatic 5/10-hand milestone.
                    cur=summaries['current']
                    cur.real=D(0)
                    cur.target=D(0)
                    cur.target_auto=D(0)
                    cur.manual_target=D(0)
                    # Already attained automatic 5/10/15/20 stages are not
                    # discarded from the average or charged a second time.
                    # Only the virtual-account subtotal is reset.
                    cur.money_virtual_resets+=1
                else:
                    for summary in summaries.values():summary.virtual(value)
            # Settings/manual changes are observations at their original event anchor.
            for summary in summaries.values():summary.observe_capacity()

        def count_at(eid):
            row=self.db.execute('SELECT state FROM events WHERE id<=? ORDER BY id DESC LIMIT 1',(eid,)).fetchone()
            return json.loads(row[0])['S'] if row else 0
        boundaries=json.loads(settings['clock.boundaries']);clock=[];clock_start=0
        for i,b in enumerate(boundaries):
            count=count_at(b['end'])-count_at(clock_start)
            clock.append({'number':i+1,'count':count,'rate':b['rate'],'time':duration(count,b['rate']),'ended':True});clock_start=b['end']
        count=count_at(latest)-count_at(clock_start)
        clock.append({'number':len(clock)+1,'count':count,'rate':settings['clock.rate'],'time':duration(count,settings['clock.rate']),'ended':False})
        current_round=self.replay['current_round'] if after else None;segments=json.loads(settings['wage.segments']);wages=self.replay['wages'] if after else [dict(s,count=0,profit=D(0)) for s in segments]
        if not after:anchored(0)
        for eid,payload,state,valid in self.db.execute('SELECT id,payload,state,valid FROM events WHERE id>? ORDER BY id',(after,)):
            p=json.loads(payload);s=json.loads(state)
            if valid:
                if s['R']!=current_round:
                    if current_round is not None:
                        cur=summaries['current'];cur.diff=0;cur.real=D(0);cur.real_for_average=D(0);cur.target=D(0);cur.target_auto=D(0);cur.manual_target=D(0);cur.auto_target=D(0);cur.reached=set();cur.reset_b9()
                    current_round=s['R']
                profit=D(s['D'])
                cur=summaries['current'];auto_before=cur.auto_target
                cur.record(s['E'],profit)
                history=summaries['history']
                # New B9 supplements are virtual targets in both current and total views.
                extra=cur.auto_target-auto_before if cur.b9_enabled else D(0)
                history.record(s['E'],profit,extra,auto_stages=not cur.b9_enabled)
                recovery.record(s['E'],direction)
                # A natural zero return closes the original program's current
                # cycle on this hand.  The following hand must start with no
                # carried current target/profit, just like VirtualAccounts.
                # Apply the reset before anchored additions so an addition
                # made immediately after the boundary still belongs to the
                # newly opened cycle.
                if s['F']==0:
                    cur=summaries['current'];cur.diff=0;cur.real=D(0);cur.real_for_average=D(0);cur.target=D(0);cur.target_auto=D(0);cur.manual_target=D(0);cur.auto_target=D(0);cur.reached=set();cur.reset_b9()
                    cur.money_ordinary_returns+=1
                if wages:
                    index=max((i for i,w in enumerate(wages) if eid>w['after']),default=None)
                    if index is not None:wages[index]['count']+=1;wages[index]['profit']+=profit
            elif p.get('_quick_result'):
                for summary in summaries.values():
                    summary.adjust_real(D(str(p['u'])))
            anchored(eid)
        self.replay={'signature':signature,'last':latest,'last_state':self.db.execute('SELECT state FROM events WHERE id=?',(latest,)).fetchone()[0] if latest else None,'summaries':summaries,'recovery':recovery,'current_round':current_round,'wages':wages}
        wages=[dict(w) for w in wages]
        wage_hours=D(0);wage_profit=D(0);wage_count=0
        for w in wages:
            hours=D(w['count'])/D(w['rate']);wage_hours+=hours;wage_profit+=w['profit'];wage_count+=w['count']
            w['hours']=str(hours);w['hourly']=str(w['profit']/hours) if hours and w['profit']>0 else None;w['profit']=str(w['profit'])
        total={'count':wage_count,'profit':str(wage_profit),'hours':str(wage_hours),'hourly':str(wage_profit/wage_hours) if wage_hours and wage_profit>0 else None}
        # Historical peaks describe values actually observed, not a retroactive
        # recomputation with a later goal. Preserve them independently of replay.
        observed={(side,start):(peak,closed,json.loads(tiers)) for side,start,peak,closed,tiers in
                  self.db.execute('SELECT side,start_count,peak,closed,tiers FROM money_average_observed')}
        pending=[]
        for side,summary in summaries.items():
            for row in summary.money_rounds:
                start=row['end']-row['hands'];old=observed.get((side,start))
                if old and old[1]:row['max_average']=old[0];row['tiers']=list(old[2])
                else:
                    row['max_average']=max(row['max_average'],old[0] if old else 0)
                    pending.append((side,start,row['max_average'],1,json.dumps(row['tiers'])))
            if summary.count>summary.money_start:
                old=observed.get((side,summary.money_start))
                # Active peaks belong to this cycle's valid replayed observations.
                # A previously saved value may be obsolete after a history edit,
                # virtual correction or recovery; never resurrect it as a maximum.
                if not old or old[1] or summary.money_max_average!=old[0]:
                    pending.append((side,summary.money_start,summary.money_max_average,0,json.dumps(summary.money_tiers)))
        if pending:
            self.controller.ledger.store._check_main_file()
            with self.db:self.db.executemany('INSERT OR REPLACE INTO money_average_observed VALUES(?,?,?,?,?)',pending)
        result={side:s.view() for side,s in summaries.items()}
        if summaries['current'].b9_enabled:
            # History counts the same actual B9 virtual entries, so its plan and cap match.
            result['history']['distribution']=list(result['current']['distribution'])
            avg=result['history']['average_exact']
            result['history']['dynamic']=dynamic_values(D(avg) if avg is not None else None,summaries['current'].b9_stake)
        result.update(clock=list(reversed(clock)),wages=wages,wage_total=total,settings=settings,
                      recovery={'rate':settings['recovery.rate'],'rows':recovery.view('latest')})
        self.cache=(stamp,result);return result
    def interval(self,start,end):
        if not isinstance(start,int) or not isinstance(end,int) or start<1 or end<start:raise ValueError('请输入有效的起止口号')
        vals=[D(raw) for raw, in self.db.execute("SELECT json_extract(state,'$.D') FROM events WHERE valid=1 AND global_count BETWEEN ? AND ?",(start,end))]
        return {'start':start,'end':end,'count':len(vals),'profit':str(sum(vals,D(0))),'average':str(sum(vals,D(0))/len(vals)) if vals else None}

