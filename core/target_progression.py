"""Proportional virtual additions at round net-player-lead checkpoints."""
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from twenty_hand_target import money
from virtual_profit_allocation import allocation_rows

BASE_GOAL=Decimal('1000')

def scaled_tiers(goal):
    try:value=Decimal(str(goal))
    except (InvalidOperation,ValueError):raise ValueError('请输入有效预盈')
    if not value.is_finite() or value<=0 or value.as_tuple().exponent < -2:
        raise ValueError('预盈必须为正数，最多两位小数')
    tiers=tuple(money(Decimal(v)*value/BASE_GOAL) for v in ('15','100','200','250'))
    if tiers[0]<=0:raise ValueError('预盈太小，最低注码不足0.01')
    return tiers

def build_plan(goal):
    tiers=scaled_tiers(goal);target=money(goal)
    additions={n:a for n,a,_ in allocation_rows(target)}
    cumulative=[Decimal('0.00')];rows=[];loss=Decimal('0.00');total=Decimal('0.00')
    cap=money((tiers[2]*Decimal('.85')/10).quantize(Decimal('1'),rounding=ROUND_HALF_UP)*10)
    for n in range(1,21):
        before=total
        stake=tiers[0] if n==1 else min(cap,max(tiers[0],money((loss+before)/Decimal(n-1)*Decimal('1.5'))))
        loss=money(loss+stake);added=additions.get(n,Decimal('0.00'));total+=added;cumulative.append(total)
        rows.append(dict(hand=n,stake=stake,win_net=money(stake*Decimal('.95')),added=added,virtual_total=total,loss_total=loss))
    recovery=min(cap,max(tiers[0],money((loss+total)/20*Decimal('1.5'))))
    net=money(money(recovery*Decimal('.95'))*20-loss)
    return dict(rows=rows,start=tiers[0],factor=target/BASE_GOAL,target=target,tiers=tiers,
        virtual_total=total,loss_total=loss,recovery=recovery,required_recovery=money((loss+total)/Decimal('19')),
        baseline_recovery=cap,cap_net_if_all_win=net,target_reachable_at_cap=net>=target,
        difference_from_target=money(net-target),cumulative_targets=tuple(cumulative),
        status='全输后全赢情景试算，不代表实际收益',approved_for_betting=False)

def live_advice(state,goal,peak_deficit,manual_target='0',effective_real_profit=None):
    p=build_plan(goal);deficit=max(0,-int(state['F']));peak=min(20,max(deficit,int(peak_deficit)))
    planned=p['cumulative_targets'][peak];target=money(planned+money(manual_target))
    real=money(state['I'] if effective_real_profit is None else effective_real_profit)
    shortfall=max(Decimal('0'),money(target-real))
    average=money((real-target)/deficit) if deficit else money(real-target)
    required=max(p['start'],money(abs(average)*Decimal('1.5')))
    stake=min(required,p['baseline_recovery'])
    return dict(goal=p['target'],deficit=deficit,peak_deficit=peak,planned_target=planned,
        manual_target=money(manual_target),effective_target=target,realized_loss=max(Decimal('0'),-real),
        effective_real_profit=real,net_shortfall=shortfall,net_average=average,required_stake=required,
        stake=stake,cap=p['baseline_recovery'],complete=peak>=20,
        status='超出常规区间' if required>p['baseline_recovery'] else '按原动态下注公式联动',mode='动态下注')
