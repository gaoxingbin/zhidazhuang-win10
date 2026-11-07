"""Real funding-cycle capacity; virtual targets never enter this calculation."""
from decimal import Decimal as D,ROUND_HALF_UP

def budget_value(value):
    try:v=D(str(value))
    except Exception:raise ValueError('总资产须为有效非负金额')
    if not v.is_finite() or v<0 or v>D(1000000000) or v!=v.quantize(D('.01')):raise ValueError('总资产须为非负金额，最多两位小数且不超过十亿')
    return v.quantize(D('.01'))

def available_stakes(budget,real_profit,net_hands):
    real=D(str(real_profit));loss=max(D(0),-real);deficit=max(0,-int(net_hands))
    avg=loss/D(deficit) if loss>0 and deficit else None
    total=None if budget is None else D(str(budget))
    remaining=None if total is None else max(D(0),total+real)
    capacity=None if avg is None or remaining is None else int(remaining*D(deficit)//loss)
    return {'total':None if total is None else format(total,'.2f'),'remaining':None if remaining is None else format(remaining,'.2f'),
            'real_average':None if avg is None else format(avg.quantize(D('.01'),rounding=ROUND_HALF_UP),'.2f'),
            'capacity':capacity,'deficit':deficit,'real_loss':format(loss,'.2f')}
