"""B133: arbitrate existing SEVEN frozen signals plus one all-board eighth.

Do not alter B132 source, display-only suggestion, actual bet stays editable.
All eight sources are independently checked. The eighth signal has an
independent stake; never advances the four-model shared win-progression tier.
"""
from decimal import Decimal, InvalidOperation
from all_board_three_133 import NAME, signal
from seven_entry_132 import SEVEN_NAMES, choose_seven_entry

EIGHT_NAMES = SEVEN_NAMES + (NAME,)


def choose_eight_entry(state, graph_amounts, full_board_amount):
    previous = choose_seven_entry(state, graph_amounts)
    if not state or not signal(state.get("full_board_pattern")):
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
