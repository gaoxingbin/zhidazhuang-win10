"""B137 read-only Bollinger mid-channel frame and position guidance.

Gray lines at %B = .25/.50/.75 follow each completed candle's changing
BOLL(20,2) band. This is the SIDEWAYS FRAME inside the real outer bands
(%B=0 and 1), not a replacement for upper/lower Bollinger boundaries.
Visual output only; no staking, settlement, or account mutation.
"""
import math

from boll_direction_135 import LOW, HIGH

MID = 0.50


def frame_levels(lower, upper):
    """Price values for lower/middle/upper frame boundaries; invalid -> NaNs."""
    if not all(math.isfinite(v) for v in (lower, upper)) or upper <= lower:
        return (float("nan"),) * 3
    width = upper - lower
    return (lower + LOW * width,
            lower + MID * width,
            lower + HIGH * width)


def position_hint(current_percent_b, previous_percent_b=float("nan")):
    """Describe completed candle's LOCATION and 1-candle movement, not prediction."""
    if not math.isfinite(current_percent_b):
        return "数据不足"
    if current_percent_b > HIGH:
        where = "已向上越过横盘上限"
    elif current_percent_b < LOW:
        where = "已向下越过横盘下限"
    elif current_percent_b >= MID:
        where = "横盘框内偏上"
    else:
        where = "横盘框内偏下"
    if not math.isfinite(previous_percent_b):
        return where
    change = current_percent_b - previous_percent_b
    if change > 0.0005:
        change_label = "本口向上移动"
    elif change < -0.0005:
        change_label = "本口向下移动"
    else:
        change_label = "本口基本持平"
    return where + "｜" + change_label
