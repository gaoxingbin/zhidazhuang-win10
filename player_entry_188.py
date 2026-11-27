"""Player advisory signals from consecutive effective B/P outcomes."""

THREE_OVER_EIGHT = '三穿八买闲'
PLAYER_STRENGTH = '庄闲强弱买闲'


def _above(road):
    return road[-3:].count('P') * 8 > road[-8:].count('P') * 3


def _strong(road):
    return (len(road) >= 20 and road[-20:].count('P') >= 11
            and road[-10:].count('P') >= 6)


def buy_signals(road):
    if not road.endswith('P'):
        return ()
    previous = road[:-1]
    signals = []
    if len(previous) >= 8 and _above(road) and not _above(previous):
        signals.append(THREE_OVER_EIGHT)
    if _strong(road) and not _strong(previous):
        signals.append(PLAYER_STRENGTH)
    return tuple(signals)
