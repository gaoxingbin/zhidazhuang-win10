"""Visual-only cumulative B/P ZigZag pivots and Fibonacci price levels.

Thresholds count vertical cumulative K-line units, not elapsed hands.
The 20/60 hand horizons are descriptive viewing scales, not forced resets:
a 20-hand consolidation must not split a major wave.
"""
from bisect import bisect_left, bisect_right
from dataclasses import dataclass

RATIOS = (0.0, .236, .382, .5, .618, .786, .833, 1.0, 1.272, 1.618)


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


def nearby_levels(segment, current, show_all=False, ratios=RATIOS):
    levels = fib_levels(segment, ratios)
    if show_all or len(levels) <= 2:
        return levels
    ordered = sorted(levels, key=lambda p: p[1])
    index = bisect_left([price for _, price in ordered], current)
    left = min(max(0, index - 1), len(ordered) - 2)
    return sorted(ordered[left:left + 2], key=lambda p: p[0])
