"""Read-only rolling Banker/Player strength and three-hand guidance."""
from array import array
from collections import deque
from short_banker_region import ShortBankerRegion, rolling_strength


class StrengthTracker:
    def __init__(self):
        self.count = 0
        self.short_banker_region = ShortBankerRegion()
        self.window = deque(maxlen=20)
        self.points = array("b")
        self.markers = array("b")
        self.results = bytearray()
        self.openings = array("b")
        self.trend_side = 0
        self.cycles = {1: self.new_cycle(), -1: self.new_cycle()}
        self.signal = self.wave = self.peak = self.side = self.remaining = 0

    @staticmethod
    def new_cycle():
        return dict(right=0, wrong=0, pending=0, shortest=0, longest=0,
                    first=0, last=0, histogram={})

    def score(self, actual):
        ended = self.cycles[-actual]
        if ended["first"]:
            short = self.count - ended["last"]
            long = self.count - ended["first"]
            ended["shortest"] = min(ended["shortest"] or short, short)
            ended["longest"] = max(ended["longest"], long)
            ended["first"] = ended["last"] = 0
        if not self.signal:
            return
        cycle = self.cycles[self.signal]
        if actual != self.signal:
            cycle["wrong"] += 1
            cycle["pending"] += 1
        else:
            cycle["right"] += 1
            misses = cycle["pending"]
            histogram = cycle["histogram"]
            histogram[misses] = histogram.get(misses, 0) + 1
            cycle["pending"] = 0
            cycle["first"] = cycle["first"] or self.count
            cycle["last"] = self.count

    def consume(self, result):
        if result not in ("B", "P"):
            return
        self.count += 1
        self.short_banker_region.consume(result)
        self.score(1 if result == 'B' else -1)
        self.window.append(int(result == "B"))
        window = list(self.window)
        recent = sum(window[-10:])
        net = recent * 2 - min(10, self.count)
        self.openings.append(self.points[-1] if self.points else 0)
        self.points.append(net)
        self.results.append(ord(result))
        trend_side = (net > 0) - (net < 0)
        crossed = bool(trend_side and self.trend_side and trend_side != self.trend_side)
        if trend_side and self.count >= 10:
            self.trend_side = trend_side
        self.markers.append(0)
        if self.count < 20:
            return
        signal = rolling_strength(recent, sum(window[:10]))
        self.remaining = max(0, self.remaining - 1)
        if signal and signal != self.signal:
            self.wave, self.peak = signal, signal * net
            if not self.remaining or self.side != signal:
                self.side, self.remaining = signal, 3
        if self.wave:
            self.peak = max(self.peak, self.wave * net)
        if crossed and signal == trend_side:
            self.markers[-1] = signal
        self.signal = signal

    def view(self):
        window = list(self.window)
        cycles = {side: dict(data, histogram=dict(data["histogram"]),
                            live=self.count-data["first"]+1 if data["first"] else 0)
                  for side, data in self.cycles.items()}
        return dict(short_banker_region=self.short_banker_region.view(), cycles=cycles, count=self.count, points=self.points,
                    markers=self.markers, results=self.results,
                    openings=self.openings, recent=sum(window[-10:]), short=sum(window[-5:]),
                    signal=self.signal, side=self.side, remaining=self.remaining,
                    wave=self.wave, peak=self.peak)
