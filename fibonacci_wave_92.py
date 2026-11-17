"""Standard Fibonacci retracement of a manually chosen historical wave.

Three independent clicks: A previous wave's start, B its end, C the measured
end of the following wave. Never substitutes the newest candle for C.
Only chart annotations use this module; no wagers or ledger data are written.
"""
from math import isfinite
from fibonacci_extensions_98 import BASE_RATIOS, nearest_two, ratio_levels

STANDARD_LEVELS = BASE_RATIOS  # all preserved v97 ratios, including newly added 1.382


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


def neighboring_levels(value, ratios=None):
    """Current/next two ratios, extending beyond 2, 3, 4, 5... on demand."""
    from bisect import bisect_left
    if not isfinite(value):
        return ()
    if ratios is None:
        return nearest_two(value, forward_only=True)
    if len(ratios) < 2:
        return ()
    index = bisect_left(ratios, round(float(value), 9))
    index = min(index, len(ratios) - 2)
    return tuple(ratios[index:index + 2])


def visible_wave_reference(points, highs, lows, visible, selected=None):
    """Measure the wave AFTER the two user-chosen anchors, never a global close.

    For a preceding downward A->B wave, use the highest subsequent candle high
    through the selected white cursor (or the visible right edge); for a preceding
    upward wave, use the lowest subsequent candle low. Earlier Fibonacci levels
    crossed in that observation interval must not reappear in two-line mode.
    A cursor left of B is not a valid post-wave endpoint.
    """
    if len(points) < 2:
        raise ValueError("黄金分割需要两个高低点")
    first_price, second_price = float(points[0][1]), float(points[1][1])
    if first_price == second_price:
        return second_price
    first, last = map(int, visible)  # [first, last) candle indices
    count = min(len(highs), len(lows))
    start = max(0, int(points[1][0]) + 1)
    end = min(count, last)
    if selected is not None and first <= int(selected) < last and int(selected) >= start:
        end = min(end, int(selected) + 1)
    if start >= end:
        return second_price
    if first_price > second_price:
        # Rebound of a preceding fall: count candle wicks, not just closes.
        return max(second_price, max(float(v) for v in highs[start:end]))
    # Pullback of a preceding rise: count candle wicks, not just closes.
    return min(second_price, min(float(v) for v in lows[start:end]))


def levels_for_wave(points, show_all=False):
    """Horizontal prices for the standard A->B retracement, with a display filter."""
    m = retracement_measure(points)
    a, b = float(points[0][1]), float(points[1][1])
    ratios = ratio_levels(m["ratio"]) if show_all else neighboring_levels(m["ratio"])
    return [(r, b + (a-b)*r) for r in ratios]
