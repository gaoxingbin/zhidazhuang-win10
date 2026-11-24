"""B143 presentation-only arbitration. No ledger or tier mutations."""
from decimal import Decimal, InvalidOperation
from casino_road_141 import hint, format_hint, NAME as CASINO
from eight_entry_133 import choose_eight_entry, EIGHT_NAMES

STOP = "突破不打"

def proposal(state, graph_amounts, full_amount, enabled, road, casino_amount, casino_enabled):
    state = state or {}
    old = choose_eight_entry(state, graph_amounts, full_amount, enabled)
    ordinary = hint(state, graph_amounts, full_amount, enabled, road,
                    casino_amount, casino_enabled, old)
    if state.get("breakthrough_signal"):
        return {"name": STOP, "amount": "0", "direction": "B",
                "count": (ordinary["count"] if ordinary else 0) + 1}
    # Keep the existing display priority. If no amount is configured for
    # the winning reference signal, present zero rather than another stake.
    return ordinary

def input_amount(chosen):
    if not chosen:
        return "0"
    try:
        raw = str(chosen.get("amount") or "").strip()
        value = Decimal(raw)
        if value.is_finite() and value >= 0:
            return raw
    except (InvalidOperation, ValueError, TypeError):
        pass
    return "0"

def ledger_source(chosen):
    # Casino and stop are advisory only and do not become accounting sources.
    name = (chosen or {}).get("name", "")
    return name if name in EIGHT_NAMES else ""

def display(chosen):
    if not chosen:
        return ""
    if chosen["name"] == STOP:
        return STOP
    return format_hint(chosen, chosen if chosen["name"] in EIGHT_NAMES else None)
