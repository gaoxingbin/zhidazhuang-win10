"""221: re-audit every Banker buy point against the LATEST settled hand.

Display / 下一注 only. Recognition rules, the shared tier, the ledger and every
accounting formula are untouched: this module only filters what the screen
shows for the NEXT hand.

1. Each newly recorded B/P hand (0.1 included; only 0.2 is finance-only)
   produces a fresh state. A Banker suggestion is kept only when that fresh
   state still supports it; otherwise it is void, and with nothing valid the
   hint and 下一注 are cleared. Nothing carries over from the previous hand.
2. 二加一突破 (突破打单跳): after three consecutive single Bankers, the fourth
   single Banker makes the next hand 买闲. 下一注 becomes 闲 and 打不同 is not
   shown for that hand.
"""

BREAKTHROUGH = '突破打单跳'
DIFFERENT = '打不同'


def breakthrough_active(state, enabled):
    return bool((state or {}).get('reverse_single_signal')) and (enabled or {}).get(BREAKTHROUGH, True)


def current_banker_state(state, enabled):
    """The 206 Banker view of THIS hand, minus 打不同 while 二加一突破 holds."""
    from entry_rules_206 import banker_state
    result = banker_state(state)
    if result is None or not breakthrough_active(state, enabled):
        return result
    result = dict(result)
    result['models'] = tuple(name for name in result.get('models', ()) or () if name != DIFFERENT)
    result['all_models'] = tuple(name for name in result.get('all_models', ()) or () if name != DIFFERENT)
    result['active'] = bool(result['models'])
    if not result['models']:
        result['pattern'] = ''
    return result


def still_valid(selected, bank_state, quotes):
    """Keep a Banker suggestion only if the latest hand still supports it."""
    if not selected:
        return None
    if selected.get('direction') != 'B' or not quotes:
        return None
    from seven_entry_132 import FOUR_NAMES, GRAPH_NAMES
    state = bank_state or {}
    name = selected.get('name')
    if name in FOUR_NAMES and not (state.get('active', True) and name in (state.get('models') or ())):
        return None
    if name in GRAPH_NAMES and name not in (state.get('graph_models') or ()):
        return None
    return selected


def audit(state, bank_state, selected, quotes, players, enabled):
    """Return (selected, banker_quotes, breakthrough) for the next hand."""
    quotes = tuple(quotes or ())
    if breakthrough_active(state, enabled):
        quotes = tuple(quote for quote in quotes if quote.get('name') != DIFFERENT)
        amount = next((value for name, value in players or () if name == BREAKTHROUGH), None)
        if amount is not None:
            return None, quotes, {'name': BREAKTHROUGH, 'direction': 'P', 'amount': amount or ''}
    return still_valid(selected, bank_state, quotes), quotes, None
