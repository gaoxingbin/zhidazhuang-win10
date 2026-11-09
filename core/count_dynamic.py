"""Six independent recovery boundaries, replayed from actual valid outcomes."""
from decimal import Decimal as D, ROUND_HALF_UP, ROUND_CEILING

RATES = (90, 80, 70, 60, 50, 40)

def boundary(deficit, rate):
    recovered = int((D(deficit)*D(rate)/100).quantize(D(1), rounding=ROUND_HALF_UP))
    return deficit-recovered

def advance(boundaries, deficit, lost):
    if deficit <= 0:
        boundaries.clear()
    elif (not boundaries and deficit >= 20) or (boundaries and lost):
        for rate in RATES:
            boundaries[rate] = boundary(deficit, rate)

def quotes(deficit, need, boundaries, direction='B'):
    rows=[]
    need=max(D(0),D(str(need)))
    for rate in RATES:
        edge=boundaries.get(rate)
        remaining=deficit-edge if edge is not None else None
        status='未到下风20口' if edge is None else ('已追回' if need == 0 else ('需重设目标' if remaining <= 0 else '进行中'))
        stake=None
        if status=='进行中':
            # Actual net settlement rounds to cents; ceiling avoids underfunding
            # the final required net cent. Already incurred commission stays in need.
            stake=(need/D(remaining)/(D('.95') if direction=='B' else D(1))).quantize(D('.01'),rounding=ROUND_CEILING)
        rows.append({'rate':rate,'boundary':edge,'remaining':remaining,'need':str(need),'stake':str(stake) if stake is not None else None,'status':status})
    return rows


def selected_view(rows, amounts, choice='count:80:0', remaining=None):
    """Display the selected tier first, followed by up to two later tiers."""
    mode,rate,index=choice.split(':');rate=int(rate);index=int(index)
    values=[r['stake'] for r in rows] if mode=='count' else list(map(str,amounts))
    selected=RATES.index(rate) if mode=='count' else index
    # Never backfill earlier tiers at the end; missing later tiers stay blank.
    start=selected
    visible=(values[start:start+3]+[None]*3)[:3]
    stake=values[selected] if selected<len(values) else None
    capacity=None if remaining is None or stake is None or D(stake)<=0 else int(D(str(remaining))//D(stake))
    return {'visible':visible,'stake':stake,'capacity':capacity,'start':start,'selected':selected,'mode':mode}

