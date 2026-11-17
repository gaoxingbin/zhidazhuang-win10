"""Dynamic visual-only Fibonacci levels for Baccarat's cumulative B/P waves.

Preserve all prior levels and extend by complete integer units, indefinitely.
For each integer m>=2, levels m, m+.272, m+.382, m+.618 are available.
The 0..1.618 range follows existing ratios plus the requested 1.382.

The list extends based on the observed, completed historical wave. It is
not a prediction, and no level enters a stake or ledger calculation.
"""
from bisect import bisect_left, bisect_right
from math import ceil, floor, isfinite

BASE_RATIOS = (0.0, .236, .382, .5, .618, .786, .833,
               1.0, 1.272, 1.382, 1.618)
EXTRA_FRACTIONS = (.272, .382, .618)


def ratio_levels(position=0.0):
    """Return all ratios through the next full unit beyond observed position.

    With an unextended wave, retain exactly the base group; as the price
    travels beyond 1.618, grow the set to include 2, 3, 4, 5, ... .
    There is deliberately no arbitrary numeric upper bound.
    """
    position = float(position)
    if not isfinite(position):
        return BASE_RATIOS
    if position <= BASE_RATIOS[-1]:
        return BASE_RATIOS
    last_integer = max(2, ceil(position) + 1)
    levels = list(BASE_RATIOS)
    for n in range(2, last_integer + 1):
        levels.append(float(n))
        levels.extend(round(n + f, 3) for f in EXTRA_FRACTIONS)
    return tuple(levels)


def nearest_two(position, *, forward_only=False, negative_wave=False):
    """Two adjacent thresholds surrounding current position, or current/next.

    forward_only retains the manual-drawing convention: at a level, show
    that exact level and the next one. Otherwise, show the two closest
    bracketing levels, as the automatic 3/5-grid overlay did in v97.
    """
    if not isfinite(position):
        return ()
    levels = ratio_levels(position)
    # Make sure there are two future thresholds even for exact top crossings.
    if position >= levels[-1]:
        levels = ratio_levels(position + 2)
    # For a falling preceding wave the exact threshold belongs to the\n    # threshold/next pair, matching the pre-v98 price-sorted behavior.\n    idx = (bisect_right(levels, round(float(position), 9))\n           if negative_wave and not forward_only\n           else bisect_left(levels, round(float(position), 9)))
    if forward_only:
        left = min(max(idx, 0), len(levels) - 2)
    else:
        left = min(max(idx - 1, 0), len(levels) - 2)
    return tuple(levels[left:left + 2])
