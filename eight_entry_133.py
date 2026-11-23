"""B133: arbitrate existing SEVEN frozen signals plus one all-board eighth.

Do not alter B132 source, display-only suggestion, actual bet stays editable.
All eight sources are independently checked. The eighth signal has an
independent stake; never advances the four-model shared win-progression tier.
"""
from decimal import Decimal, InvalidOperation
from all_board_three_133 import NAME, signal
from seven_entry_132 import SEVEN_NAMES, choose_seven_entry

EIGHT_NAMES = SEVEN_NAMES + (NAME,)


def choose_eight_entry(state, graph_amounts, full_board_amount, enabled=None):
    # B134: mask ONLY suggested entries; original recognizers/accounting remain frozen.
    # enabled=None preserves the exact B133 API and its historic behavior.
    if enabled is not None and state:
        state = dict(state)
        state["models"] = tuple(name for name in (state.get("models") or ())
                                if enabled.get(name, True))
        state["graph_models"] = tuple(name for name in (state.get("graph_models") or ())
                                      if enabled.get(name, True))
    previous = choose_seven_entry(state, graph_amounts)
    if (not state or not (enabled is None or enabled.get(NAME, True))
            or not signal(state.get("full_board_pattern"))):
        return previous
    try:
        raw = str(full_board_amount if full_board_amount is not None else "").strip()
        stake = Decimal(raw)
    except (InvalidOperation, ValueError):
        return previous
    if not stake.is_finite() or stake <= 0:
        return previous
    # Keep all seven previous tie priorities unchanged.
    if previous is not None and Decimal(previous["amount"]) >= stake:
        return previous
    return {"name": NAME, "amount": raw, "group": "full_board"}
