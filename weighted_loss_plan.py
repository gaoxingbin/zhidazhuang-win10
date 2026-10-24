"""81858-1: isolated, auditable 20-hand loss-only planning model.
No writes to the actual betting ledger or account balances.
"""
from decimal import Decimal, ROUND_CEILING

D = Decimal
BASE_GOAL = D("1061.85")
BASE_START = D("15")
BASE_RECOVERY = D("80")
COMMISSION = D("0.95")

def cents_up(x):
    return x.quantize(D("0.01"), rounding=ROUND_CEILING)

def plan(goal):
    target = D(str(goal))
    if not target.is_finite() or target <= 0:
        raise ValueError("预盈必须是正数")
    factor = target / BASE_GOAL
    initial = cents_up(BASE_START * factor)
    # First 15: 300, next 4: 350, twentieth: 450.
    # First three hands have zero virtual additions.
    increments = [D("0")] * 3
    increments += [D("300") / 12] * 12
    increments += [D("350") / 4] * 4
    increments += [D("450")]
    losses = D("0")
    virtual = D("0")
    rows = []
    for index, addition in enumerate(increments, 1):
        virtual += addition * factor
        if index <= 3:
            stake = initial
        else:
            # Loss-only scenario: all preceding stakes lost.
            # This is a planning formula, not a guaranteed outcome.
            stake = cents_up((losses + virtual) / D(index - 1) / COMMISSION)
        losses += stake
        rows.append(dict(hand=index, added=cents_up(addition * factor),
                         virtual_total=cents_up(virtual), stake=stake,
                         loss_total=losses))
    recovery = cents_up((losses + virtual) / D("20") / COMMISSION)
    return dict(rows=rows, start=initial, recovery=recovery,
                baseline_recovery=cents_up(BASE_RECOVERY * factor),
                loss_total=losses, virtual_total=cents_up(virtual),
                factor=factor, target=target)
