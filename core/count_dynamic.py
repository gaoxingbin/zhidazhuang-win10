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
