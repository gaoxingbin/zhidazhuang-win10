"""Visual-only cumulative B/P ZigZag pivots and Fibonacci price levels.

Thresholds count vertical cumulative K-line units, not elapsed hands.
The 20/60 hand horizons are descriptive viewing scales, not forced resets:
a 20-hand consolidation must not split a major wave.
"""
from bisect import bisect_right
from fibonacci_extensions_98 import BASE_RATIOS, nearest_two, ratio_levels
from dataclasses import dataclass

RATIOS = BASE_RATIOS


@dataclass(frozen=True)
class Pivot:
    index: int
    price: int
    confirmed_at: int
    kind: str  # "high" or "low"


class ZigZag:
    """Incremental past-only reversal detector, with delayed confirmation.

    A pivot's chart location may precede confirmation, but it is not made
    available to a live observer until confirmed_at. No historical signal
    is retrospectively activated at the pivot's earlier timestamp.
    """

    def __init__(self, reversal=5):
        if not isinstance(reversal, int) or reversal < 1:
            raise ValueError("reversal must be a positive whole number")
        self.reversal = reversal
        self.pivots = []
        self.confirmed_times = []
        self.direction = 0  # 0 unknown, +1 tracking high, -1 tracking low
        self.high_price = 0
        self.low_price = 0
        self.high_index = -1  # starting K-line value before first hand
        self.low_index = -1
        self.last_index = -1

    def _record(self, index, price, at, kind):
        if self.pivots and self.pivots[-1].index == index:
            return
        self.pivots.append(Pivot(index, price, at, kind))
        self.confirmed_times.append(at)

    def append(self, price, index):
        if index != self.last_index + 1:
            raise ValueError("indices must be appended in order")
        self.last_index = index
        price = int(price)
        d = self.reversal
        if self.direction == 0:
            if price >= self.low_price + d:
                self._record(self.low_index, self.low_price, index, "low")
                self.direction = 1
                self.high_price, self.high_index = price, index
            elif price <= self.high_price - d:
                self._record(self.high_index, self.high_price, index, "high")
                self.direction = -1
                self.low_price, self.low_index = price, index
            else:
                if price > self.high_price:
                    self.high_price, self.high_index = price, index
                if price < self.low_price:
                    self.low_price, self.low_index = price, index
        elif self.direction == 1:
            if price > self.high_price:
                self.high_price, self.high_index = price, index
            elif self.high_price - price >= d:
                self._record(self.high_index, self.high_price, index, "high")
                self.direction = -1
                self.low_price, self.low_index = price, index
        else:
            if price < self.low_price:
                self.low_price, self.low_index = price, index
            elif price - self.low_price >= d:
                self._record(self.low_index, self.low_price, index, "low")
                self.direction = 1
                self.high_price, self.high_index = price, index

    def segment_at(self, completed_index):
        """Last two pivots already confirmed at completed_index."""
        n = bisect_right(self.confirmed_times, completed_index)
        return (self.pivots[n - 2], self.pivots[n - 1]) if n >= 2 else None


def fib_levels(segment, ratios=RATIOS):
    """Retracement from the wave's ending pivot toward the starting pivot."""
    start, end = segment
    return [(r, end.price + (start.price - end.price) * r) for r in ratios]


def nearby_levels(segment, current, show_all=False, ratios=None):
    """Two nearest ratios from the observed wave; extensions never cap at 1.618.

    The optional ratios argument is for explicitly bounded comparisons;
    normal display dynamically extends as far as the completed wave goes.
    """
    start, end = segment
    span = start.price - end.price
    if not span:
        return []
    position = (current - end.price) / span
    if ratios is not None:
        from bisect import bisect_left
        ordered = sorted(set(ratios))
        if show_all:
            selected = ordered
        else:
            idx = bisect_left(ordered, position)
            left = min(max(idx - 1, 0), len(ordered) - 2)
            selected = ordered[left:left + 2]
    else:
        selected = ratio_levels(position) if show_all else nearest_two(position, negative_wave=(span < 0))
    return [(r, end.price + span*r) for r in selected]


def rolling_three_levels(segment, current):
    """Return three consecutive levels around the closest Fibonacci level."""
    start, end = segment
    span = start.price - end.price
    if not span:
        return []
    position = (current - end.price) / span
    ratios = _rolling_ratios(position)
    index = bisect_right(ratios, position)
    middle = index - 1
    if position - ratios[middle] > ratios[index] - position:
        middle = index
    levels = [(ratio, end.price + span * ratio)
              for ratio in ratios[middle - 1:middle + 2]]
    return sorted(levels, key=lambda level: level[1])


def _rolling_ratios(position):
    positive = ratio_levels(abs(position) + 2)
    return tuple(-ratio for ratio in reversed(positive[1:])) + positive


def ranked_fibonacci_levels(segment, current):
    """Nearest three levels strictly below and above the current value."""
    start, end = segment
    span = start.price - end.price
    if not span:
        return [], []
    position = (current - end.price) / span
    ratios = _rolling_ratios(position)
    levels = sorted((end.price + span * ratio, ratio) for ratio in ratios)
    below = [level for level in levels if level[0] < current]
    above = [level for level in levels if level[0] > current]
    return list(reversed(below[-3:])), above[:3]
