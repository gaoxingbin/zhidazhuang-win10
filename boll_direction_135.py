"""Read-only B135 Bollinger %B direction-start markers.

Detects the first close leaving a 0.25..0.75 %B sideways region after
3/4/5 completed sideways closes. The signal describes a *past* breakout,
not a prediction, a bet entry or a change to the bankroll engine.
"""
import math

SIDES = (3, 4, 5)
LOW = 0.25
HIGH = 0.75


def percent_b(close, lower, upper):
    """Standard (close - lower) / (upper - lower), nan until BOLL is valid."""
    if not all(math.isfinite(v) for v in (close, lower, upper)):
        return float("nan")
    if upper <= lower:
        return float("nan")
    return (close - lower) / (upper - lower)


def direction_start(previous_percent_bs, current_percent_b, sideways_hands=5):
    """+1 above high, -1 below low, zero otherwise.

    Evaluates *completed* current bar only. Only the preceding N bars must
    be inside the range; the trigger bar itself is necessarily outside.
    No consecutive B or consecutive P is required.
    """
    if sideways_hands not in SIDES:
        raise ValueError("横盘确认口数只允许3、4、5")
    if not math.isfinite(current_percent_b) or len(previous_percent_bs) < sideways_hands:
        return 0
    prior = previous_percent_bs[-sideways_hands:]
    if not all(math.isfinite(v) and LOW <= v <= HIGH for v in prior):
        return 0
    return int(current_percent_b > HIGH) - int(current_percent_b < LOW)
