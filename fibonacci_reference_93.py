"""v93 visual-only reference for a manually anchored A→B Fibonacci wave.

The observed C is the rebound HIGH (after a downwave) or pullback LOW
(after an upwave) in the current visible window, optionally capped at
the user's white-cursor hand. Never uses data to the right of that hand,
nor substitutes a global latest candle when browsing historical ranges.
"""
from math import isfinite


def observed_wave_reference(points, highs, lows, *, selected=None, visible=None):
    if len(points) < 2:
        raise ValueError("黄金分割需要两个高低点")
    a, b = (float(points[j][1]) for j in (0, 1))
    if not (isfinite(a) and isfinite(b)) or a == b:
        raise ValueError("黄金分割高低点必须有效且不能重合")
    count = min(len(highs), len(lows))
    if not count:
        return b
    begin_visible, end_visible = (0, count) if visible is None else visible
    start = max(0, int(points[0][0]), int(points[1][0]) + 1, int(begin_visible))
    end = min(count - 1, int(end_visible) - 1)
    if selected is not None and start <= int(selected) <= end:
        end = int(selected)
    if start > end:
        return b
    # Upward recovery after a downwave, downward correction after an upwave.
    if a > b:
        return max(b, max(float(v) for v in highs[start:end+1]))
    return min(b, min(float(v) for v in lows[start:end+1]))
