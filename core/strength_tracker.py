"""Read-only rolling Banker/Player strength and three-hand guidance."""
from array import array
from collections import deque
from short_banker_region import ShortBankerRegion, fusion_strength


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
        self.markers.append(0)
        if self.count < 20:
            return
        # Enter on all three fusion gates; exit with 20-hand hysteresis.
        # Mark only the entry candle, never a prior or future candle.
        total = sum(window)
        candidate = fusion_strength(recent, total - recent)
        previous_signal = self.signal
        if self.signal == 1 and total <= 9:
            self.signal = 0
        elif self.signal == -1 and total >= 11:
            self.signal = 0
        if not self.signal and candidate:
            self.signal = candidate
            self.markers[-1] = candidate
        signal = self.signal
        self.remaining = max(0, self.remaining - 1)
        if signal and signal != previous_signal:
            self.wave, self.peak = signal, signal * net
            if not self.remaining or self.side != signal:
                self.side, self.remaining = signal, 3
        if self.wave:
            self.peak = max(self.peak, self.wave * net)

    def view(self):
        window = list(self.window)
        cycles = {side: dict(data, histogram=dict(data["histogram"]),
                            live=self.count-data["first"]+1 if data["first"] else 0)
                  for side, data in self.cycles.items()}
        return dict(short_banker_region=self.short_banker_region.view(), cycles=cycles, count=self.count, points=self.points,
                    markers=self.markers, results=self.results,
                    openings=self.openings, recent=sum(window[-10:]),
                    previous=sum(window[:10]) if len(window) == 20 else None,
                    total=sum(window), short=sum(window[-5:]),
                    signal=self.signal, side=self.side, remaining=self.remaining,
                    wave=self.wave, peak=self.peak)
