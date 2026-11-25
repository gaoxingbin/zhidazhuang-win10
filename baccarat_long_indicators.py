"""Read-only rolling CHOP(20) and LSI(120) on effective Banker/Player outcomes.

Every effective result advances exactly one position; ties do not advance.
These indicators describe historical shape/imbalance, NOT future win odds.
Neither indicator ever touches settlement, capital or stake logic.
"""
from array import array
from collections import deque
from math import log

CHOP_PERIOD = 20
LSI_PERIOD = 120
CHOP_RED_MAX = 30.0
CHOP_YELLOW_MAX = 45.0
NAN = float("nan")
INDICATOR_RED = "#b3233c"
INDICATOR_BLUE = "#1558bb"
INDICATOR_YELLOW = "#F5B800"

def lsi_color(state):
    return INDICATOR_RED if state == 1 else INDICATOR_BLUE if state == -1 else INDICATOR_YELLOW



def chop_color(value):
    """Color shared by dashboard integer and chart curve."""
    if value != value:  # nan
        return "#94a3b8"
    return INDICATOR_RED if value < 30 else INDICATOR_YELLOW if value <= 45 else INDICATOR_BLUE


def chop_label(value):
    if value != value:
        return "待满20口"
    return "集中" if value < 30 else "一般" if value <= 45 else "曲折"


def chop20_from_symbols(symbols):
    """Classical CHOP formula for 20 B/P OHLC candles, each TR=1.

    Each B steps +1, P steps -1. For the 20 candles the total true range
    is 20 and the highest high minus lowest low is the excursion range.
    The absolute vertical position on the cumulative K-line is irrelevant.
    """
    if len(symbols) < CHOP_PERIOD:
        return NAN
    at = highest = lowest = 0
    for value in list(symbols)[-CHOP_PERIOD:]:
        if value in ("B", 66, b"B"):
            at += 1
        elif value in ("P", 80, b"P"):
            at -= 1
        else:
            raise ValueError("CHOP只接受有效庄闲口")
        highest = max(highest, at)
        lowest = min(lowest, at)
    spread = highest - lowest
    if not spread:
        return NAN
    return min(100.0, max(0.0, 100.0 * log(CHOP_PERIOD / spread) / log(CHOP_PERIOD)))


class RollingLongIndicators:
    """Storage aligned one-for-one with StockKLine effective candles."""

    def __init__(self):
        self._short = deque(maxlen=CHOP_PERIOD)
        self._long = deque(maxlen=LSI_PERIOD)
        self._medium = deque(maxlen=60)
        self._medium_bankers = 0
        self.medium_state = 0
        self._bankers = 0
        self.state = 0  # 1=long Banker bias, -1=long Player bias, 0=neutral
        self.chop = array("d")
        self.lsi = array("d")
        self.lsi_states = array("b")
        self.lsi60 = array("d")
        self.lsi60_states = array("b")

    def append(self, symbol):
        if symbol not in ("B", "P"):
            raise ValueError("LSI/CHOP只接受有效庄闲口")
        if len(self._medium) == 60 and self._medium[0] == "B":
            self._medium_bankers -= 1
        self._medium.append(symbol)
        if symbol == "B":
            self._medium_bankers += 1
        if len(self._medium) < 60:
            self.lsi60.append(NAN)
            self.lsi60_states.append(0)
        else:
            b60 = self._medium_bankers
            p60 = 60 - b60
            self.lsi60.append(100.0 * (b60 - p60) / 60)
            if self.medium_state == 1 and b60 <= 31:
                self.medium_state = 0
            elif self.medium_state == -1 and p60 <= 30:
                self.medium_state = 0
            if self.medium_state == 0:
                if b60 >= 34:
                    self.medium_state = 1
                elif p60 >= 33:
                    self.medium_state = -1
            self.lsi60_states.append(self.medium_state)
        self._short.append(symbol)
        self.chop.append(chop20_from_symbols(self._short))
        if len(self._long) == LSI_PERIOD and self._long[0] == "B":
            self._bankers -= 1
        self._long.append(symbol)
        if symbol == "B":
            self._bankers += 1
        if len(self._long) < LSI_PERIOD:
            self.lsi.append(NAN)
            self.lsi_states.append(0)
            return
        bankers = self._bankers
        players = LSI_PERIOD - bankers
        self.lsi.append(100.0 * (bankers - players) / LSI_PERIOD)
        if self.state == 1 and bankers <= 62:
            self.state = 0
        elif self.state == -1 and players <= 61:
            self.state = 0
        if self.state == 0:
            if bankers >= 67:
                self.state = 1
            elif players >= 66:
                self.state = -1
        self.lsi_states.append(self.state)

    @property
    def latest_chop(self):
        return self.chop[-1] if self.chop else NAN

    @property
    def latest_lsi(self):
        return self.lsi[-1] if self.lsi else NAN
