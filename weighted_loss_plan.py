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
    # Share the target-entry guard with the main UI. An unapproved planning
    # model must not accept sub-cent targets or a zero-cent scaled start that
    # the main preview rejects. This does not approve the 300/350/450 plan.
    from twenty_hand_target import scale_reference
    checked = scale_reference(goal)
    target = checked["target"]
    factor = checked["ratio"]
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
        # Round each displayed addition first, then accumulate those exact
        # cents. Hidden fractional additions must not alter later trial rows.
        added = cents_up(addition * factor)
        virtual += added
        if index <= 3:
            stake = initial
        else:
            # Loss-only scenario: all preceding stakes lost.
            # This is a planning formula, not a guaranteed outcome.
            stake = cents_up((losses + virtual) / D(index - 1) / COMMISSION)
        losses += stake
        rows.append(dict(hand=index, added=added,
                         virtual_total=cents_up(virtual), stake=stake,
                         loss_total=losses))
    # Legacy trial number includes virtual profit; it is NOT a permissible
    # real-money recovery instruction. Reconcile feasibility using only REAL
    # losses and the scaled $80 limit, with per-win banker commission rounding.
    from twenty_hand_target import capped_recovery_scenario
    recovery = cents_up((losses + virtual) / D("20") / COMMISSION)
    real_only=capped_recovery_scenario(losses,target)
    return dict(rows=rows, start=initial,
                recovery=recovery,  # historical unapproved trial, not a bet
                baseline_recovery=real_only["reference_cap"],
                loss_total=losses, virtual_total=cents_up(virtual),
                real_loss_recovery=real_only["unbounded_required_stake"],
                cap_net_if_all_win=real_only["net_if_all_win_at_cap"],
                target_reachable_at_cap=real_only["meets_target_at_cap"],
                status=real_only["status"],
                approved_for_betting=False,
                factor=factor, target=target)
