"""Read-only rolling Banker/Player strength and three-hand guidance."""
from array import array
from collections import deque
from short_banker_region import ShortBankerRegion, fusion_strength, double_sixty_strength
from strength_statistics import StrengthStatistics


class StrengthTracker:
    def __init__(self):
        self.count = 0
        self.short_banker_region = ShortBankerRegion()
        self.window = deque(maxlen=20)
        self.points = array("b")
        self.markers = array("b")  # 85 fusion entry markers, retained.
        self.double_markers = array("b")
        self.results = bytearray()
        self.openings = array("b")
        self.trend_side = 0
        self.statistics = StrengthStatistics()  # 85 fusion independent statistics.
        self.double_statistics = StrengthStatistics()  # 86 double-60 independent statistics.
        self.double_signal = 0
        self.signal = self.wave = self.peak = self.side = self.remaining = 0

    def consume(self, result):
        if result not in ("B", "P"):
            return
        self.count += 1
        self.short_banker_region.consume(result)
        self.statistics.consume(1 if result == 'B' else -1, self.count)
        self.double_statistics.consume(1 if result == 'B' else -1, self.count)
        self.window.append(int(result == "B"))
        window = list(self.window)
        recent = sum(window[-10:])
        net = recent * 2 - min(10, self.count)
        self.openings.append(self.points[-1] if self.points else 0)
        self.points.append(net)
        self.results.append(ord(result))
        self.markers.append(0)
        self.double_markers.append(0)
        if self.count < 20:
            return
        # Enter on all three fusion gates; exit with 20-hand hysteresis.
        # Mark only the entry candle, never a prior or future candle.
        total = sum(window)
        # 86 primary: both 10- and 20-hand proportions >= 60%; no third gate.
        # Exit immediately when the gates fail; enter on each fresh signal only.
        double_candidate = double_sixty_strength(recent, total - recent)
        if double_candidate != self.double_signal:
            self.double_signal = double_candidate
            if double_candidate:
                self.double_markers[-1] = double_candidate
                self.double_statistics.signal(double_candidate, self.count)
        # Original 85 fusion mode retains its own delayed-exit behavior.
        candidate = fusion_strength(recent, total - recent)
        previous_signal = self.signal
        if self.signal == 1 and total <= 9:
            self.signal = 0
        elif self.signal == -1 and total >= 11:
            self.signal = 0
        if not self.signal and candidate:
            self.signal = candidate
            self.markers[-1] = candidate
            self.statistics.signal(candidate, self.count)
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
        cycles = self.statistics.view(self.count)
        double_cycles = self.double_statistics.view(self.count)
        return dict(double_cycles=double_cycles, double_signal=self.double_signal,
                    double_markers=self.double_markers, fusion_signal=self.signal,
                    fusion_cycles=cycles,
                    fusion_new_signal=self.markers[-1] if self.markers else 0,
                    short_banker_region=self.short_banker_region.view(), cycles=cycles, count=self.count, points=self.points,
                    markers=self.markers, results=self.results,
                    openings=self.openings, recent=sum(window[-10:]),
                    previous=sum(window[:10]) if len(window) == 20 else None,
                    total=sum(window), short=sum(window[-5:]),
                    signal=self.signal, side=self.side, remaining=self.remaining,
                    wave=self.wave, peak=self.peak)
