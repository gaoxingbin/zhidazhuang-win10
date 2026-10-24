"""Reconstructed 81858-1 net-profit plan; actual ledger settlement stays separate.

An addition at loss checkpoint n is available BEFORE the following hand.
The first scheduled addition is after loss 3, the last after loss 20.
"""
from decimal import Decimal
from twenty_hand_target import money, scale_reference, minimum_recovery_stake

BASE_GOAL=Decimal('1061.85')
# Positive and nondecreasing; no zero-addition hands from checkpoint 3 to 20.
BASE_ADDITIONS=('3.30',)*9+('3.32','3.40','3.85','5.76','13.05','38.16','117.18','347.43','500.00')

def build_plan(goal):
    scaled=scale_reference(goal);factor=scaled['ratio']
    cumulative=[Decimal('0.00')]*3;total=Decimal('0.00')
    for index,addition in enumerate(BASE_ADDITIONS):
        total+=Decimal(addition)
        # For tiny but valid targets reserve at least one cent for every
        # remaining increment. The cap can then make the goal unattainable;
        # report that outcome instead of silently dropping additions.
        remaining=len(BASE_ADDITIONS)-index-1
        lower=cumulative[-1]+Decimal('.01')
        upper=scaled['target']-Decimal('.01')*remaining
        cumulative.append(min(upper,max(lower,money(total*factor))))
    cumulative[-1]=scaled['target']
    if any(cumulative[n]<=cumulative[n-1] for n in range(3,21)):
        raise ValueError('预盈过小，无法保证每口至少新增0.01；请提高目标')
    loss=Decimal('0.00');rows=[]
    for hand in range(1,21):
        before=cumulative[hand-1]
        stake=scaled['minimum_stake'] if hand<=3 else min(scaled['reference_recovery_stake'],minimum_recovery_stake(loss,before,hand-1))
        loss=money(loss+stake)
        rows.append({'hand':hand,'stake':stake,'win_net':money(stake*Decimal('.95')),
                     'virtual_before':before,'added':cumulative[hand]-before,
                     'virtual_total':cumulative[hand],'loss_total':loss})
    required=minimum_recovery_stake(loss,cumulative[20],20)
    recovery=min(required,scaled['reference_recovery_stake'])
    net=money(money(recovery*Decimal('.95'))*20-loss)
    return dict(rows=rows,start=scaled['minimum_stake'],factor=factor,target=scaled['target'],
                virtual_total=cumulative[20],loss_total=loss,recovery=recovery,
                required_recovery=required,baseline_recovery=scaled['reference_recovery_stake'],
                cap_net_if_all_win=net,target_reachable_at_cap=net>=scaled['target'],
                difference_from_target=money(net-scaled['target']),
                cumulative_targets=tuple(cumulative),
                status='指定全输再全赢路径核对通过' if net>=scaled['target'] else '目标无法达到（保持参考上限；请查看差额）',
                approved_for_betting=False)

def live_advice(state,goal,peak_deficit,manual_target='0',effective_real_profit=None):
    p=build_plan(goal)
    deficit=max(0,-int(state['F']))
    peak=min(20,max(deficit,int(peak_deficit)))
    planned=p['cumulative_targets'][peak]
    target=money(planned+money(manual_target))
    real=money(state['L'] if effective_real_profit is None else effective_real_profit)
    loss=max(Decimal('0'),-real)
    shortfall=max(Decimal('0'),money(target-real))
    initial_mode=peak<3 and target==0
    if deficit<1:
        required=p['start'];net_average=Decimal('0.00')
    elif peak<3 and target==0:
        required=p['start'];net_average=money(loss/deficit)
    else:
        required=minimum_recovery_stake('0',shortfall,deficit)
        net_average=money(shortfall/deficit)
    cap=p['baseline_recovery'];stake=min(required,cap)
    possible=deficit<1 or money(money(stake*Decimal('.95'))*deficit+real)>=target
    return {'goal':p['target'],'deficit':deficit,'peak_deficit':peak,
            'planned_target':planned,'manual_target':money(manual_target),'effective_target':target,
            'realized_loss':loss,'effective_real_profit':real,'net_shortfall':shortfall,'net_average':net_average,'required_stake':required,
            'stake':stake,'cap':cap,'complete':peak>=20,
            'status':'前三口固定平注' if initial_mode else (('目标已达到，可停止下注' if deficit>0 and shortfall==0 else '按当前真实账目分摊') if possible else '目标暂时无法达到（保持上限）'),
            'mode':'回收平注' if peak>=20 else '分摊平注'}
