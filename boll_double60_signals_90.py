"""v90 visual-only Bollinger(20,2) + 86 double-sixty confluence markers.

A marker is placed AFTER the effective hand closes. It is never a forecast,
bet instruction, or source of stake/accounting changes. Ties do not advance.
"""
from array import array
from math import isfinite

UPPER_TOUCH_DISTANCE = 1.0  # in synthetic one-hand K-line points
REVERSAL_LOOKBACK = 12
# 1 banker trend, -1 player trend, 2 player->banker, -2 banker->player
KINDS = {1: "庄强顺势", -1: "闲强顺势", 2: "闲转庄", -2: "庄转闲"}


def _at_upper(model, index):
    return (
        index >= 19 and isfinite(model.bb_upper[index])
        and model.closes[index] >= model.bb_mid[index]
        and model.closes[index] >= model.bb_upper[index] - UPPER_TOUCH_DISTANCE
    )


def _at_lower(model, index):
    return (
        index >= 19 and isfinite(model.bb_lower[index])
        and model.closes[index] <= model.bb_mid[index]
        and model.closes[index] <= model.bb_lower[index] + UPPER_TOUCH_DISTANCE
    )


def _middle_chop(model, end):
    """No arrow when recent bars cross the middle band repeatedly."""
    if end < 25:
        return False
    signs = []
    for i in range(end - 5, end + 1):
        delta = model.closes[i] - model.bb_mid[i]
        signs.append(1 if delta > 0 else (-1 if delta < 0 else 0))
    changes = sum(signs[j] * signs[j - 1] == -1 for j in range(1, len(signs)))
    return changes >= 3


def confluence_kind(model):
    """Use *only* candles and strength gates through the current closed hand."""
    i = model.count - 1
    if i < 20 or not isfinite(model.bb_upper[i]) or _middle_chop(model, i):
        return 0
    side = model.strength.double_signal  # exact 86 double-sixty state
    symbol = model.results[i]

    # Following a band: two consecutive close positions near that band.
    if side == 1 and symbol == ord("B") and _at_upper(model, i) and _at_upper(model, i - 1):
        return 1
    if side == -1 and symbol == ord("P") and _at_lower(model, i) and _at_lower(model, i - 1):
        return -1

    # Reversal: two opposite-colored closed candles back INSIDE the channel,
    # after at least two upper/lower touches in the preceding 12 hands.
    if i < 22:
        return 0
    last_two_player = model.results[i - 1] == model.results[i] == ord("P")
    last_two_banker = model.results[i - 1] == model.results[i] == ord("B")
    both_inside = all(
        model.bb_lower[j] < model.closes[j] < model.bb_upper[j]
        for j in (i - 1, i)
    )
    if not both_inside:
        return 0
    start = max(19, i - REVERSAL_LOOKBACK)
    recent = range(start, i - 1)
    if side == -1 and last_two_player and sum(_at_upper(model, j) for j in recent) >= 2:
        return -2
    if side == 1 and last_two_banker and sum(_at_lower(model, j) for j in recent) >= 2:
        return 2
    return 0


class BollDoubleSixtySignals:
    """Record only the first confirmed bar of a continuous confluence."""
    def __init__(self):
        self.markers = array("b")
        self.kinds = array("b")
        self._active_kind = 0
        self._quiet = 0

    def append(self, model):
        kind = confluence_kind(model)
        self.kinds.append(kind)
        if kind:
            marker = (1 if kind > 0 else -1) if kind != self._active_kind else 0
            self._active_kind = kind
            self._quiet = 0
        else:
            marker = 0
            self._quiet += 1
            if self._quiet >= 2:
                self._active_kind = 0
        self.markers.append(marker)
        return marker
