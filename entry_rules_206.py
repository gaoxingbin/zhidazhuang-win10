"""B206 entry presentation and fixed bead state, based on settled outcomes only."""

BEAD = '三珠路'
BEAD_LABEL = '三珠路买庄'
REMOVED = frozenset(('单跳', '单拍连', '全盘三珠路'))
FIXED_PATTERNS = frozenset(('BBP', 'BPB', 'BPP', 'PBP', 'PPB', 'PPP'))


def fixed_pattern(count, tail):
    group = tail[-3:]
    return group if count and count % 3 == 0 and group in FIXED_PATTERNS else ''


def banker_state(state):
    if state is None:
        return None
    result = dict(state)
    tail = state.get('casino_rolling_tail', '')
    blocked = tail.endswith('PPP')
    fixed = fixed_pattern(state.get('count', 0), tail)
    original = [name for name in state.get('models', ()) or ()
                if name not in REMOVED and name != BEAD]
    if fixed:
        original.insert(0, BEAD)
    result['models'] = () if blocked else tuple(original)
    result['graph_models'] = () if blocked else tuple(
        name for name in state.get('graph_models', ()) or () if name not in REMOVED)
    result['casino_rolling_matches'] = tuple(
        (side, pattern) for side, pattern in state.get('casino_rolling_matches', ()) or ()
        if side == 'B' and not blocked)
    result['full_board_pattern'] = ''
    result['active'] = bool(result['models'])
    if fixed and not blocked:
        result['pattern'] = fixed
    if result['models']:
        result['stake'] = state.get('shared_tier_stake', state.get('stake', ''))
    return result


def bollinger_state(state, player_enabled):
    signal = (state or {}).get('boll_entry_161')
    if not signal:
        return state
    side, tracks = signal
    if side == 'B':
        tracks = tuple(track for track in tracks if track != '中轨')
    elif not player_enabled:
        tracks = ()
    return dict(state, boll_entry_161=(side, tracks) if tracks else None)


def banker_quotes(state, enabled, graph_amounts, manual, casino_amount, casino_enabled,
                  basis, percent, unified, recent, progression, single, boll):
    from banker_rules_205 import banker_offer
    from casino_road_141 import PATTERNS
    from entry_ratio_154 import amount

    if recent.endswith(b'PPP'):
        return ()
    state = state or {}
    linked = amount(basis, percent) if percent is not None else None
    quotes = []

    def append(name, explicit, fallback=''):
        offer = {'direction': 'B', 'name': name, 'amount': explicit or linked or fallback,
                 'manual_stake': bool(explicit)}
        if unified is not None and not explicit:
            offer['amount'] = unified
        quotes.append(banker_offer(offer, recent, progression))

    for name in state.get('models', ()) or ():
        if enabled.get(name, True):
            append(BEAD_LABEL if name == BEAD else name, manual.get(name, ''), state.get('stake', '') if percent is None else '')
    for name in state.get('graph_models', ()) or ():
        if enabled.get(name, True):
            append(name, manual.get(name, '') or graph_amounts.get(name, ''))
    if casino_enabled:
        matches = state.get('casino_rolling_matches') or ()
        for index, pattern in enumerate(PATTERNS['B'], 1):
            if ('B', pattern) in matches:
                shape = ''.join('庄' if char == 'B' else '闲' for char in pattern)
                append(f'赌场图形第{index}式（{shape}）', manual.get('B:'+pattern, '') or casino_amount)
    if single:
        from single_player_entry_193 import NAME
        append(NAME, manual.get(NAME, ''))
    if boll and boll['direction'] == 'B':
        for track in boll['boll_tracks']:
            quotes.append(dict(boll, name='布林线'+track+'买庄'))
    return tuple(quotes)


def detail_rows(quotes, players):
    return tuple(dict.fromkeys(
        [('庄', quote['name'], quote.get('amount', ''), quote.get('automatic_progression', False)) for quote in quotes]
        + [('闲', name, amount, False) for name, amount in players]))
