"""Baccarat historical deviation channel and confirmed rebound zones (display only).

Cumulative Banker=+1, Player=-1; ties do not create candles. The rolling
ten-hand channel, density, and support/resistance use ONLY completed hands.
A local extreme needs three completed hands on each side: it is never shown
or counted at the earlier pivot time before that confirmation.
"""
from array import array
from bisect import bisect_right
from collections import Counter, deque
from math import sqrt, nan, isfinite


def clustered_levels(counts, merge=1):
    """Aggregate confirmed extrema within an overall one-unit price span.

    Avoid single-link chaining (e.g., levels 1,2,3 must NOT become one zone).
    Results: (weighted central price, distinct confirmed touches).
    """
    if merge < 0:
        raise ValueError("merge must be nonnegative")
    result = []
    group = []
    for price, touches in sorted(counts.items()):
        if not touches:
            continue
        if group and price - group[0][0] > merge:
            total = sum(q for _, q in group)
            result.append((sum(p*q for p, q in group)/total, total))
            group = []
        group.append((price, touches))
    if group:
        total = sum(q for _, q in group)
        result.append((sum(p*q for p, q in group)/total, total))
    return result


def nearest_four(support_counts, resistance_counts, current, merge=1):
    """Closest two historic lows below price, highs above; no invented levels."""
    low = [(v, count) for v, count in clustered_levels(support_counts, merge)
           if v < current]
    high = [(v, count) for v, count in clustered_levels(resistance_counts, merge)
            if v > current]
    low.sort(key=lambda x: (current-x[0], -x[1]))
    high.sort(key=lambda x: (x[0]-current, -x[1]))
    return {"support": low[:2], "resistance": high[:2]}


class ReboundChannel:
    def __init__(self, window=10, k=2, order=3, merge=1):
        if window < 2 or order < 1:
            raise ValueError("window must be >=2 and order >=1")
        self.window, self.k, self.order, self.merge = window, k, order, merge
        self.closes = array("i")
        self.middle, self.upper, self.lower, self.z = (array("d") for _ in range(4))
        self._rolling = deque()
        self._sum = 0.0
        self._sumsq = 0.0
        self._density = Counter()
        self._events = {"support": [], "resistance": []}
        self._event_times = {"support": [], "resistance": []}
        self._counts = {"support": Counter(), "resistance": Counter()}
        self._last_event = {"support": None, "resistance": None}

    def append(self, close):
        close = int(close)
        i = len(self.closes)
        self.closes.append(close)
        self._density[close] += 1
        if len(self._rolling) == self.window:
            old = self._rolling.popleft()
            self._sum -= old
            self._sumsq -= old*old
        self._rolling.append(close)
        self._sum += close
        self._sumsq += close*close
        if len(self._rolling) == self.window:
            mean = self._sum / self.window
            sd = sqrt(max(0.0, self._sumsq/self.window - mean*mean))
            self.middle.append(mean)
            self.upper.append(mean + self.k*sd)
            self.lower.append(mean - self.k*sd)
            self.z.append((close-mean)/sd if sd else nan)
        else:
            for values in (self.middle, self.upper, self.lower, self.z):
                values.append(nan)
        pivot_i = i - self.order
        if pivot_i < self.order:
            return
        neighborhood = self.closes[pivot_i-self.order : pivot_i+self.order+1]
        center = self.closes[pivot_i]
        for kind, condition in (("support", center == min(neighborhood)),
                                ("resistance", center == max(neighborhood))):
            if not condition:
                continue
            previous = self._last_event[kind]
            # Flat plateaus are one touch, not one touch per consecutive candle.
            if previous and previous == (pivot_i-1, center):
                self._last_event[kind] = (pivot_i, center)
                continue
            self._last_event[kind] = (pivot_i, center)
            self._events[kind].append((i, center))
            self._event_times[kind].append(i)
            self._counts[kind][center] += 1

    def _counts_at(self, kind, completed_index):
        if completed_index == len(self.closes)-1:
            return self._counts[kind]
        n = bisect_right(self._event_times[kind], completed_index)
        return Counter(value for _, value in self._events[kind][:n])

    def levels_at(self, completed_index):
        if not (0 <= completed_index < len(self.closes)):
            return {"support": [], "resistance": []}
        current = self.closes[completed_index]
        return nearest_four(self._counts_at("support", completed_index),
                            self._counts_at("resistance", completed_index),
                            current, self.merge)

    def density_at(self, completed_index):
        if not (0 <= completed_index < len(self.closes)):
            return None
        counts = (self._density if completed_index == len(self.closes)-1
                  else Counter(self.closes[:completed_index+1]))
        current = self.closes[completed_index]
        return min(counts.items(), key=lambda x: (-x[1], abs(x[0]-current), x[0]))

    def z_at(self, completed_index):
        if not (0 <= completed_index < len(self.z)):
            return nan
        return self.z[completed_index]
