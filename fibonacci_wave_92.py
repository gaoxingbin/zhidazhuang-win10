"""Standard Fibonacci retracement of a manually chosen historical wave.

Three independent clicks: A previous wave's start, B its end, C the measured
end of the following wave. Never substitutes the newest candle for C.
Only chart annotations use this module; no wagers or ledger data are written.
"""
from math import isfinite

STANDARD_LEVELS = (0., 0.236, 0.382, 0.5, 0.618, 0.786, 0.833, 1., 1.272, 1.618)  # preserve all original 91 levels


def retracement_measure(points):
    """Calculate the wave-to-wave retracement as (C-B)/(A-B).

    A=100, B=80, C=90 -> retracement 50% of 20-point preceding downwave.
    A=80, B=100, C=90 -> retracement 50% of preceding upwave.
    """
    if len(points) != 3:
        raise ValueError("波段对比必须选择前波起点、前波终点、后波终点三个点")
    a, b, c = (float(p[1]) for p in points)
    if not all(isfinite(p) for p in (a, b, c)):
        raise ValueError("波段端点必须是有限数值")
    if a == b:
        raise ValueError("前一波的高低点不能相同")
    return {
        "previous_points": abs(a - b),
        "following_points": abs(c - b),
        "ratio": (c - b) / (a - b),
        "previous_direction": "下跌" if b < a else "上涨",
        "following_direction": "反弹" if (c - b) * (b - a) < 0 else "延续",
    }


def neighboring_levels(value, ratios=STANDARD_LEVELS):
    """Display the next TWO standard Fibonacci levels, no formula changes.

    At exactly .382 -> (.382, .5).
    Above .382, e.g. .4 -> (.5, .618).
    At exactly .5 -> (.5, .618).
    This is a DISPLAY FILTER: no implication future price reaches a level.
    """
    from bisect import bisect_left
    if not isfinite(value) or len(ratios) < 2:
        return ()
    index = bisect_left(ratios, round(float(value), 9))
    index = min(index, len(ratios) - 2)
    return tuple(ratios[index:index + 2])


def levels_for_wave(points):
    """Horizontal prices for standard retracement of a prior wave A->B."""
    m = retracement_measure(points)
    a, b = float(points[0][1]), float(points[1][1])
    ratios = neighboring_levels(m["ratio"])
    return [(r, b + (a-b)*r) for r in ratios]
