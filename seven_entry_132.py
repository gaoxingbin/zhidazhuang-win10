"""B132 seven-entry current-hand arbitration (presentation only).

The four legacy entry patterns share ONE tier. The three graph patterns keep
their individually configured, independently persisted display amounts.
All seven independent recognizers must run on every completed B/P hand.
This module never writes an event, adjusts a tier or settles a wager.
"""
from decimal import Decimal, InvalidOperation

FOUR_NAMES = ("三珠路", "单跳", "打不同", "二加一")
GRAPH_NAMES = ("拍拍连", "单拍连", "闲转庄")
SEVEN_NAMES = FOUR_NAMES + GRAPH_NAMES


def choose_seven_entry(state, graph_amounts):
    """Return {name, amount, group} for largest eligible CURRENT signal.

    Ties use the fixed historical order FOUR_NAMES then GRAPH_NAMES. A missing,
    nonpositive, or invalid independent graph stake cannot win arbitration.
    The output is a proposal. The editable actual stake input owns settlement.
    """
    if not state:
        return None
    # The first four signals use the legacy active gate. Graph signals are
    # independent and can be valid even while the legacy engine is paused.
    current_four = (set(state.get("models") or ())
                    if state.get("active", True) else set())
    current_graph = set(state.get("graph_models") or ())
    if not current_four and not current_graph:
        return None

    proposals = []
    if current_four:
        try:
            stake_text = str(state.get("stake") or "")
            amount = Decimal(stake_text)
            if amount.is_finite() and amount > 0:
                proposals.extend((name, stake_text, amount, "four")
                                 for name in FOUR_NAMES if name in current_four)
        except (InvalidOperation, ValueError):
            pass

    for name in GRAPH_NAMES:
        if name not in current_graph:
            continue
        try:
            original = str((graph_amounts or {}).get(name) or "").strip()
            amount = Decimal(original)
        except (InvalidOperation, ValueError):
            continue
        if amount.is_finite() and amount > 0:
            proposals.append((name, original, amount, "graph"))

    if not proposals:
        return None
    winner = max(proposals, key=lambda candidate: candidate[2])
    return {"name": winner[0], "amount": winner[1], "group": winner[3]}
