"""B161: six mirrored Bollinger entry conditions, read-only and causal."""
from collections import deque
from math import sqrt
NAME = "布林线买点"

class _Side:
    def __init__(self):
        self.prev = None
        self.prev_low = False
        self.outer_armed = self.opposite_seen = self.mid_armed = False

    def consume(self, same, d, sd):
        lo = d <= -2*sd + 1e-10
        hi = d >= 2*sd - 1e-10
        lower = same and (lo or self.prev_low)
        second = self.outer_armed and self.opposite_seen and same
        upper = (hi and same) or second
        if second:
            self.outer_armed = self.opposite_seen = False
        if hi and not self.outer_armed:
            self.outer_armed = True
            self.opposite_seen = False
        if self.outer_armed and not same:
            self.opposite_seen = True
        cross_down = self.prev is not None and self.prev > 0 and d <= 0
        cross_up = self.prev is not None and self.prev < 0 and d >= 0
        if cross_down:
            self.mid_armed = True
        middle = same and (cross_up or self.mid_armed)
        if middle:
            self.mid_armed = False
        self.prev, self.prev_low = d, lo
        return upper, middle, lower

class BollEntry:
    def __init__(self):
        self.window = deque(maxlen=20)
        self.close = 0
        self.banker, self.player = _Side(), _Side()
        self.signal = None

    def consume(self, symbol):
        if symbol in ("T", None):
            return self.signal
        if symbol not in ("B", "P"):
            raise ValueError("invalid B/P")
        self.close += 1 if symbol == "B" else -1
        self.window.append(self.close)
        self.signal = None
        if len(self.window) < 20:
            return None
        mid = sum(self.window)/20
        sd = sqrt(max(0, sum(x*x for x in self.window)/20-mid*mid))
        d = self.close-mid
        for side, tracker, delta, names in (
            ("B", self.banker, d, ("上轨", "中轨", "下轨")),
            ("P", self.player, -d, ("下轨", "中轨", "上轨"))):
            flags = tracker.consume(symbol == side, delta, sd)
            if any(flags):
                self.signal = (side, tuple(name for name, flag in zip(names, flags) if flag))
        return self.signal

def quote(state, enabled, manual, basis, percent):
    from entry_ratio_154 import amount
    if not (enabled or {}).get(NAME, False):
        return None
    signal = (state or {}).get("boll_entry_161")
    if not signal:
        return None
    side, tracks = signal
    explicit = (manual or {}).get(NAME, "")
    value = explicit or amount(basis, percent) or ""
    return dict(name=NAME, direction=side, amount=value, count=1, manual_stake=bool(explicit),
                entry_amount_override=True, boll_tracks=tuple(tracks))

def label(p):
    if not p:
        return ""
    return "布林线买" + ("庄" if p["direction"] == "B" else "闲") + " " + p["amount"]
