"""B173 display-only dual-side captions; recognition and accounting unchanged."""
from eight_entry_133 import EIGHT_NAMES
from seven_entry_132 import FOUR_NAMES, GRAPH_NAMES
from all_board_three_133 import signal as full_signal
from casino_road_141 import PATTERNS
from boll_entry_161 import NAME as BOLL
from player_entry_165 import label as player_label

def bank_signals(state, enabled, casino_enabled, boll):
    state = state or {}
    names = []
    for name in EIGHT_NAMES:
        active = (state.get('active', True) and name in (state.get('models') or ())
                  if name in FOUR_NAMES else
                  name in (state.get('graph_models') or ()) if name in GRAPH_NAMES else
                  bool(full_signal(state.get('full_board_pattern'))))
        if active and enabled.get(name, True):
            names.append(name)
    if casino_enabled:
        matches = state.get('casino_rolling_matches') or ()
        names.extend('庄图形'+str(i) for i,p in enumerate(PATTERNS['B'],1)
                     if ('B',p) in matches)
    if boll and boll.get('direction') == 'B':
        names.append(BOLL)
    return tuple(dict.fromkeys(names))

def captions(selected, players, bank_names, actual):
    names = list(dict.fromkeys(bank_names or ()))
    parts = []
    name = (selected or {}).get('name')
    if selected:
        parts.append('买庄 '+name+' '+str(actual))
        if name in names:
            names.remove(name)
    if names:
        parts.append('庄信号：'+' / '.join(names))
    bank = '｜'.join(parts)
    player = player_label(players or ())
    if player and (names or selected):
        bank = '庄闲冲突｜'+bank
    from pair_entry_204 import display_name, NAME
    if name == '赌场图形' and '庄图形2' in (bank_names or ()):
        bank = bank.replace('赌场图形', NAME)
    return display_name(bank), player
