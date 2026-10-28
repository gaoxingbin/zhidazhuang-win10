"""Proportional expected-profit plan; never changes actual ledger events."""
from decimal import Decimal, ROUND_HALF_UP, ROUND_CEILING
NODES=((5,10),(10,20),(15,70),(20,1000))
def money(value):
    return Decimal(str(value)).quantize(Decimal('.01'),rounding=ROUND_HALF_UP)
def plan(goal):
    goal=Decimal(str(goal))
    if not goal.is_finite() or not 0<goal<=Decimal('1000000000'):
        raise ValueError('预盈须大于0且不超过十亿')
    scale=goal/1000
    total=Decimal(0);rows=[]
    for count,base in NODES:
        extra=money(Decimal(base)*scale);total+=extra
        rows.append({'count':count,'extra':extra,'total':total})
    return {'goal':goal,'scale':scale,'start':money(15*scale),
            'tiers':[money(Decimal(v)*scale) for v in (15,100,200,250)],'rows':rows}
def virtual_total(goal,diff):
    rows=plan(goal)['rows']
    return sum((r['extra'] for r in rows if r['count']<=max(0,-diff)),Decimal(0))
def strategy(state,goal):
    out=dict(state)
    out['I']=Decimal(str(state['I']))-virtual_total(goal,state['F'])
    out['_weighted']=True
    return out
def ceil_ten(value):
    return (Decimal(str(value))/10).quantize(Decimal(1),rounding=ROUND_CEILING)*10
