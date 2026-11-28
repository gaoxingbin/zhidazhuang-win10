"""Optional per-entry reference amounts; existing recognizers/accounting unchanged."""
import json
import os
from pathlib import Path
from eight_entry_133 import EIGHT_NAMES
from casino_road_141 import PATTERNS, NAME as CASINO
from pattern_entry_121 import validate
from rolling_entry_143 import STOP, display as legacy_display
from casino_road_141 import format_hint
from boll_entry_161 import NAME as BOLL

from single_player_entry_193 import NAME as SINGLE_PLAYER

FILE = 'entry_amounts_153.json'
KEYS = EIGHT_NAMES + tuple('{}:{}'.format(side, p)
                          for side, patterns in PATTERNS.items() for p in patterns) + ('突破打单跳', '两庄打闲', BOLL, SINGLE_PLAYER)


def defaults():
    return {key: '' for key in KEYS}


def normalized(values):
    values = values or {}
    result = {key: validate(values.get(key, '')) for key in KEYS}
    return result


def load(directory):
    try:
        return normalized(json.loads((Path(directory) / FILE).read_text(encoding='utf-8')))
    except (OSError, ValueError, TypeError, AttributeError):
        return defaults()


def save(directory, values):
    result = normalized(values)
    path = Path(directory) / FILE
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix('.tmp')
    with tmp.open('w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)
    return result


def apply_amount(chosen, state, amounts):
    if not chosen or chosen['name'] == STOP:
        return chosen
    key = chosen['name']
    label = key
    if key == CASINO:
        matches = tuple((state or {}).get('casino_rolling_matches') or ())
        # Preserve the existing cross-model/direction arbitration. Within the
        # chosen casino side, the catalogue's frozen pattern order breaks ties.
        side = chosen['direction']
        candidates = [(i, p) for i, p in enumerate(PATTERNS[side], 1)
                      if (side, p) in matches]
        if not candidates:
            return chosen
        number, pattern = candidates[0]
        key = '{}:{}'.format(side, pattern)
        label = '{}图形{}'.format('庄' if side == 'B' else '闲', number)
    amount = (amounts or {}).get(key, '')
    if amount == '':
        return chosen
    return dict(chosen, name=label, amount=amount, entry_amount_override=True,
                manual_stake=True, stake_key=key)


def pat_priority(state, enabled, manual_amounts, graph_amounts=None):
    """Presentation only: the existing enabled 拍拍连 signal owns its manual quote."""
    if '拍拍连' not in ((state or {}).get('graph_models') or ()) or not (enabled or {}).get('拍拍连', True):
        return None
    raw = (manual_amounts or {}).get('拍拍连', '')
    if raw == '':
        raw = (graph_amounts or {}).get('拍拍连', '')
    try:
        raw = validate(raw)
    except (ValueError, TypeError):
        raw = ''
    return dict(name='拍拍连', amount=raw, direction='B', count=1,
                entry_amount_override=True, pat_priority=True, manual_stake=raw != '')


def display(chosen):
    if chosen and chosen.get('pat_priority'):
        return '拍拍连 ' + chosen['amount']
    if chosen and chosen.get('entry_amount_override'):
        return format_hint(chosen)
    return legacy_display(chosen)


def configured_proposal(state, graph_amounts, full_amount, enabled, road,
                        casino_amount, casino_enabled, amounts):
    from decimal import Decimal
    from eight_entry_133 import choose_eight_entry
    from seven_entry_132 import FOUR_NAMES, GRAPH_NAMES
    from all_board_three_133 import NAME as FULL, signal as full_signal
    from casino_road_141 import hint
    state = state or {}
    priority = pat_priority(state, enabled, amounts, graph_amounts)
    if priority is not None:
        return priority
    old = choose_eight_entry(state, graph_amounts, full_amount, enabled)
    if any((amounts or {}).get(name, '') != '' for name in EIGHT_NAMES):
        candidates = []
        for name in EIGHT_NAMES:
            if not (enabled or {}).get(name, True):
                continue
            active = ((state.get('active', True) and name in (state.get('models') or ()))
                      if name in FOUR_NAMES else
                      name in (state.get('graph_models') or ()) if name in GRAPH_NAMES else
                      bool(full_signal(state.get('full_board_pattern'))))
            if not active:
                continue
            explicit = (amounts or {}).get(name, '')
            fallback = (state.get('stake', '') if name in FOUR_NAMES else
                        (graph_amounts or {}).get(name, '') if name in GRAPH_NAMES else full_amount)
            raw = explicit if explicit != '' else fallback
            try:
                number = Decimal(str(raw))
                if number.is_finite() and (number > 0 or (number == 0 and explicit != '')):
                    candidates.append((number, name, str(raw)))
            except Exception:
                continue
        if candidates:
            _, name, amount = max(candidates, key=lambda item: item[0])
            old = dict(name=name, amount=amount)
        else:
            old = None
    ordinary = hint(state, graph_amounts, full_amount, enabled, road,
                    casino_amount, casino_enabled, old)
    explicit = dict(graph_amounts or {})
    explicit.update((key, value) for key, value in (amounts or {}).items() if value != '')
    selected = apply_amount(ordinary, state, explicit)
    if selected and selected['name'] == CASINO and casino_amount:
        return dict(selected, manual_stake=True, stake_key=CASINO)
    return selected
