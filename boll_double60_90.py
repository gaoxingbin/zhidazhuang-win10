"""v90 display-only Bollinger × double-60 confluence markers.

One completed Banker/Player result produces exactly one immutable candidate.
This never writes wagers, accounting, or the input history.  The thresholds
are experimental visual filters, NOT validated Baccarat winning signals.
"""
import math

NEAR_BAND_FRACTION = 0.25  # closest quarter of mid-to-outer-band distance
WALK_WINDOW = 5
WALK_MIN = 3
REVERSAL_LOOKBACK = 20


def _near_band(model, index, upper):
    if index < 19:
        return False
    mid = model.bb_mid[index]
    edge = model.bb_upper[index] if upper else model.bb_lower[index]
    if not (math.isfinite(mid) and math.isfinite(edge)):
        return False
    distance = abs(edge - mid)
    if distance < 1e-9:
        return False
    if upper:
        return model.highs[index] >= edge - NEAR_BAND_FRACTION * distance
    return model.lows[index] <= edge + NEAR_BAND_FRACTION * distance


def _walking(model, index, upper):
    if index < 23:
        return False
    direction = ord("B") if upper else ord("P")
    if model.results[index] != direction:
        return False
    mid = model.bb_mid[index]
    if upper and model.closes[index] < mid:
        return False
    if not upper and model.closes[index] > mid:
        return False
    return sum(_near_band(model, j, upper)
               for j in range(index - WALK_WINDOW + 1, index + 1)) >= WALK_MIN


def _middle_zigzag(model, index):
    """No arrows when four of five closes hug the midline and keep crossing."""
    if index < 23:
        return False
    signs = []
    near = 0
    for j in range(index - 4, index + 1):
        mid, upper, lower = model.bb_mid[j], model.bb_upper[j], model.bb_lower[j]
        if not all(math.isfinite(x) for x in (mid, upper, lower)):
            return False
        span = max((upper - lower) / 2, 1e-9)
        displacement = model.closes[j] - mid
        if abs(displacement) <= span / 3:
            near += 1
        signs.append(1 if displacement > 0 else -1 if displacement < 0 else 0)
    crossings = sum(a != b and a != 0 and b != 0
                    for a, b in zip(signs, signs[1:]))
    return near >= 4 and crossings >= 2


def next_marker(model, last_upper, last_lower, active):
    """Return (new_arrow, last_upper_walk, last_lower_walk, active_direction).

    Red +1: double-60 Banker and walking upper, or rebound from a lower
    band walk with two upward closing candles back inside the channel.
    Blue -1: the mirrored double-60 Player condition.
    Signals apply to the NEXT hand; the arrow is anchored at the completed
    signal candle, never shifted into the past or future.
    """
    i = model.count - 1
    if i < 23:
        return 0, last_upper, last_lower, 0

    up_walk = _walking(model, i, True)
    down_walk = _walking(model, i, False)
    if up_walk:
        last_upper = i
    if down_walk:
        last_lower = i

    side = model.strength.double_signal  # existing v86 two 60% gates
    candidate = 0
    if side and not _middle_zigzag(model, i):
        two_down = i >= 1 and model.results[i] == ord("P") and model.results[i - 1] == ord("P")
        two_up = i >= 1 and model.results[i] == ord("B") and model.results[i - 1] == ord("B")
        back_from_upper = (
            last_upper >= 0 and 0 < i - last_upper <= REVERSAL_LOOKBACK
            and two_down
            and model.closes[i] < model.bb_upper[i]
            and model.closes[i - 1] < model.bb_upper[i - 1])
        back_from_lower = (
            last_lower >= 0 and 0 < i - last_lower <= REVERSAL_LOOKBACK
            and two_up
            and model.closes[i] > model.bb_lower[i]
            and model.closes[i - 1] > model.bb_lower[i - 1])
        if side == -1 and back_from_upper:
            candidate = -1
        elif side == 1 and back_from_lower:
            candidate = 1
        elif side == 1 and up_walk:
            candidate = 1
        elif side == -1 and down_walk:
            candidate = -1

    marker = candidate if candidate != active else 0
    return marker, last_upper, last_lower, candidate


FIB_VISIBLE_LEVELS = (0.382, 0.5, 0.618, 0.786, 0.833, 1.0, 1.272, 1.618)


def nearest_fib_levels(first_price, second_price, current_price):
    """Return at most two neighboring retracement ratios relative to anchors.

    Existing v89 convention is 0 at the second clicked anchor and 1 at
    the first, so both high→low and low→high drags retain their meaning.
    Below 0.382 and above 1.618, show only the nearest limit line.
    """
    span = first_price - second_price
    if abs(span) < 1e-12:
        return ()
    position = (current_price - second_price) / span
    if position <= FIB_VISIBLE_LEVELS[0]:
        return (FIB_VISIBLE_LEVELS[0],)
    for lower, upper in zip(FIB_VISIBLE_LEVELS, FIB_VISIBLE_LEVELS[1:]):
        if position <= upper:
            return (lower, upper)
    return (FIB_VISIBLE_LEVELS[-1],)


def fibonacci_local_reference(points, closes, selected=None):
    """Pick a reference from the manually chosen historical wave, not global latest.

    Two (hand_index, price) anchors define a standalone Fibonacci drawing.
    White-crosshair movement within or just after that wave can inspect its
    local retracement. A recently drawn wave also follows new completed hands.
    An older wave defaults to its second manual anchor so its levels stay
    visible even when the whole table has thousands of later B/P records.
    """
    if len(points) < 2:
        raise ValueError("黄金分割需要两个手动锚点")
    first_index, first_price = points[0]
    second_index, second_price = points[1]
    left, right = sorted((int(first_index), int(second_index)))
    radius = min(250, max(30, 3 * max(1, right - left)))
    if selected is not None and left <= selected <= right + radius:
        if 0 <= selected < len(closes):
            return float(closes[selected])
    # Keep following a very recent wave without tying *historical* anchors
    # to a faraway current hand. The chart's own hand must already exist.
    latest = len(closes) - 1
    if selected is None and right <= latest <= right + min(20, max(5, (right-left)//2)):
        return float(closes[latest])
    return float(second_price)
