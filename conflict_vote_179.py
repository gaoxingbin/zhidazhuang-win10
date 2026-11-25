"""B179 user-defined color voting, advisory only; no settlement mutations."""
from baccarat_long_indicators import (
    INDICATOR_RED, INDICATOR_BLUE, RollingLongIndicators, chop_color,
)
from flip_rate_160 import flip_rate

PREFIX = "庄闲冲突｜"


def color_vote(color):
    return 1 if color == INDICATOR_RED else -1 if color == INDICATOR_BLUE else 0


def choose(strength, flip, chop, lsi):
    """Priority: strength+flip agreement; otherwise 2/3 of flip, CHOP, LSI60."""
    if strength in (1, -1) and strength == flip:
        return strength
    votes = (flip, chop, lsi)
    for side in (1, -1):
        if votes.count(side) >= 2:
            return side
    return 0


class ConflictVotes:
    """Read the same settled history as dashboard; rebuild on corrections."""
    def __init__(self):
        self.history = b""
        self.model = RollingLongIndicators()

    def read(self, strength_state, mode="86版"):
        if not strength_state or "results" not in strength_state:
            return None
        results = strength_state["results"]
        raw = results.encode("ascii") if isinstance(results, str) else bytes(results)
        if not raw.startswith(self.history):
            self.history = b""
            self.model = RollingLongIndicators()
        for result in raw[len(self.history):]:
            self.model.append(chr(result))
        self.history = raw
        strength = strength_state.get("double_signal" if mode == "86版" else "fusion_signal", 0)
        reading = flip_rate(raw)
        flip = color_vote(reading[3]) if reading is not None else 0
        chop = color_vote(chop_color(self.model.latest_chop))
        lsi = self.model.lsi60_states[-1] if self.model.lsi60_states else 0
        return (strength, flip, chop, lsi)


def resolved_captions(bank, player, votes):
    """Only resolve a genuine dual-side conflict; retain all data otherwise."""
    if not bank.startswith(PREFIX) or not player or votes is None:
        return bank, player
    side = choose(*votes)
    if side == 1:
        return PREFIX + "选择买庄｜" + bank[len(PREFIX):], ""
    if side == -1:
        return "", PREFIX + "选择买闲｜" + player
    return PREFIX + "待确认｜" + bank[len(PREFIX):], player
