"""Read-only, stock-formula technical indicators for Baccarat B/P candles.

Each valid Banker hand is +1, each Player hand -1; ties produce no candle.
These values never feed accounting, stakes, forecasts, or round boundaries.
Indicators use the original stock formulas on one-hand OHLC candles.
"""
from array import array
from collections import deque
from math import sqrt

from core.strength_tracker import StrengthTracker
from baccarat_long_indicators import RollingLongIndicators
from boll_double60_90 import next_marker
from boll_direction_135 import SIDES, percent_b, direction_start
from auto_wave_fib_96 import ZigZag
from rebound_channel_97 import ReboundChannel

MA_HOURS = (1, 3, 5, 20, 30, 60, 144, 200)
HANDS_PER_HOUR = 110
MA_PERIODS = tuple(h * HANDS_PER_HOUR for h in MA_HOURS)
NAN = float("nan")


class StockKLine:
    def __init__(self):
        self.results = bytearray()
        # Read-only replay of the exact existing recognizer, not a new formula.
        from pattern_entry_121 import PatternModelTracker
        self._pat_tracker = PatternModelTracker()
        self.pat_markers = array('b')
        self.strength = StrengthTracker()
        self.long_indicators = RollingLongIndicators()
        self.closes = array("i")
        self.highs = array("i")
        self.lows = array("i")
        self.ma = {p: array("f") for p in MA_PERIODS}
        self.bb_mid = array("f")
        self.bb_upper = array("f")
        self.bb_lower = array("f")
        self.dif = array("f")
        self.dea = array("f")
        self.hist = array("f")
        self.k = array("f")
        self.d = array("f")
        self.j = array("f")
        self.rsi = array("f")
        self.confluence_markers = array("b")  # v90 arrows, no account mutation
        self.boll_percent_b = array("f")  # v135 read-only Bollinger position
        self.boll_direction_signals = {n: array("b") for n in SIDES}
        self.major_wave = ZigZag(5)  # v96 main wave: 5-point confirmed reversals
        self.minor_wave = ZigZag(3)  # v97 independently displayed minor wave
        self.rebound_channel = ReboundChannel(window=10, k=2, order=3, merge=1)
        self._last_upper_walk = -1
        self._last_lower_walk = -1
        self._active_confluence = 0
        self._ma_windows = {p: deque(maxlen=p) for p in MA_PERIODS}
        self._ma_sums = {p: 0.0 for p in MA_PERIODS}
        self._boll = deque(maxlen=20)
        self._boll_sum = 0.0
        self._boll_sq = 0.0
        self._ema12 = None
        self._ema26 = None
        self._dea = None
        self._k = self._d = 50.0
        self._gain = self._loss = 0.0
        self._avg_gain = self._avg_loss = None

    @property
    def count(self):
        return len(self.closes)

    def append(self, symbol):
        if symbol not in ("B", "P"):
            raise ValueError("K线只接受有效庄B或闲P")
        previous = self.closes[-1] if self.closes else 0
        close = previous + (1 if symbol == "B" else -1)
        self.results.append(ord(symbol))
        self._pat_tracker.consume(symbol)
        self.pat_markers.append(int(self._pat_tracker.pat()))
        self.strength.consume(symbol)
        self.long_indicators.append(symbol)
        self.closes.append(close)
        self.major_wave.append(close, self.count - 1)
        self.minor_wave.append(close, self.count - 1)
        self.rebound_channel.append(close)
        self.highs.append(max(previous, close))
        self.lows.append(min(previous, close))
        for period in MA_PERIODS:
            window = self._ma_windows[period]
            total = self._ma_sums[period]
            if len(window) == period:
                total -= window[0]
            window.append(close)
            total += close
            self._ma_sums[period] = total
            self.ma[period].append(total / period if len(window) == period else NAN)

        if len(self._boll) == 20:
            old = self._boll[0]
            self._boll_sum -= old
            self._boll_sq -= old * old
        self._boll.append(close)
        self._boll_sum += close
        self._boll_sq += close * close
        if len(self._boll) == 20:
            middle = self._boll_sum / 20
            sigma = sqrt(max(0.0, self._boll_sq / 20 - middle * middle))
            self.bb_mid.append(middle)
            self.bb_upper.append(middle + 2 * sigma)
            self.bb_lower.append(middle - 2 * sigma)
        else:
            self.bb_mid.append(NAN)
            self.bb_upper.append(NAN)
            self.bb_lower.append(NAN)

        # B135 directional start: current completed bar exits the 0.25..0.75
        # band after N already-completed sideways bars. No funding changes.
        current_pb = percent_b(close, self.bb_lower[-1], self.bb_upper[-1])
        for n in SIDES:
            self.boll_direction_signals[n].append(
                direction_start(self.boll_percent_b, current_pb, n))
        self.boll_percent_b.append(current_pb)

        if self._ema12 is None:
            self._ema12 = self._ema26 = float(close)
            self._dea = 0.0
        else:
            self._ema12 += (close - self._ema12) * 2 / 13
            self._ema26 += (close - self._ema26) * 2 / 27
        dif = self._ema12 - self._ema26
        self._dea += (dif - self._dea) * 2 / 10
        self.dif.append(dif)
        self.dea.append(self._dea)
        self.hist.append(2 * (dif - self._dea))

        first = max(0, self.count - 9)
        high = max(self.highs[first:])
        low = min(self.lows[first:])
        rsv = 50.0 if high == low else 100.0 * (close - low) / (high - low)
        self._k = 2 * self._k / 3 + rsv / 3
        self._d = 2 * self._d / 3 + self._k / 3
        self.k.append(self._k)
        self.d.append(self._d)
        self.j.append(3 * self._k - 2 * self._d)

        move = close - previous
        gain = max(0, move)
        loss = max(0, -move)
        if self.count <= 14:
            self._gain += gain
            self._loss += loss
            if self.count == 14:
                self._avg_gain = self._gain / 14
                self._avg_loss = self._loss / 14
        else:
            self._avg_gain = (13 * self._avg_gain + gain) / 14
            self._avg_loss = (13 * self._avg_loss + loss) / 14
        if self._avg_gain is None:
            self.rsi.append(NAN)
        elif self._avg_loss == 0:
            self.rsi.append(100.0 if self._avg_gain else 50.0)
        else:
            self.rsi.append(100 - 100 / (1 + self._avg_gain / self._avg_loss))
        # Calculate only after this completed K-line and both source indicators.
        # A marker cannot move when future B/P outcomes are appended.
        marker, self._last_upper_walk, self._last_lower_walk, self._active_confluence = next_marker(
            self, self._last_upper_walk, self._last_lower_walk, self._active_confluence)
        self.confluence_markers.append(marker)

    def extend(self, symbols):
        for symbol in symbols:
            self.append(symbol)

    def candle(self, index):
        close = self.closes[index]
        opening = close - (1 if self.results[index] == ord("B") else -1)
        return opening, self.highs[index], self.lows[index], close

    def range_summary(self, start_index, end_index):
        """Inclusive, read-only B/P count between any two completed candles.

        Indices are zero-based; output hand numbers are one-based.  Reversing
        the two mouse selections does not change the reported interval.
        """
        if (type(start_index) is not int or type(end_index) is not int):
            raise ValueError("区间端点必须是有效K线下标")
        first, last = sorted((start_index, end_index))
        if not (0 <= first <= last < self.count):
            raise IndexError("区间端点超出已记录的有效庄闲口数")
        hands = last - first + 1
        difference = self.closes[last] - (self.closes[first - 1] if first else 0)
        banker = (hands + difference) // 2
        return {
            "start": first + 1, "end": last + 1,
            "hands": hands, "banker": banker,
            "player": hands - banker, "difference": difference,
        }

    def latest_summary(self):
        if not self.count:
            return {"hands": 0, "banker": 0, "player": 0, "difference": 0}
        banker = self.results.count(ord("B"))
        return {"hands": self.count, "banker": banker, "player": self.count - banker,
                "difference": self.closes[-1]}
