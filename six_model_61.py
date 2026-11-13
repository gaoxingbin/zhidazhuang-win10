"""81858-61 six-pattern, fixed-three, history-derived advisory.

Never writes a second B/P ledger. Only completed, already recorded outcomes are read.
A signal appears before the NEXT fixed group first result; never predicts from future data.
"""
from decimal import Decimal, InvalidOperation

PATTERNS = ("BBP", "BPB", "BPP", "PBP", "PPB", "PPP")
DEFAULT_STAKES = ("10", "20", "40")


def validate_stakes(values):
    if len(values) != 3:
        raise ValueError("三珠路下注必须填写三档注码")
    cleaned = []
    for v in values:
        try:
            n = Decimal(str(v).strip())
        except (InvalidOperation, ValueError):
            raise ValueError("三珠路下注金额必须是有效数字")
        if not n.is_finite() or n <= 0 or n > 10000000:
            raise ValueError("每档金额须大于0且不超过1000万")
        if n.as_tuple().exponent < -2:
            raise ValueError("金额最多保留两位小数")
        cleaned.append(format(n.normalize(), "f"))
    return tuple(cleaned)


class SixModelTracker:
    """Incremental, replayable six-pattern state based on original B/P history.

    'Active' latches on the first B of a run, and PPP is the last eligible\n    signal in the ensuing P streak: if the PPP wager loses, pause until a\n    fresh B. Three consecutive Bs also pause until a fresh single B.
    Stakes carry over idle groups, direction changes, and temporary pauses.
    Only a win or the third actual losing MODEL bet resets the stake tier.
    """
    def __init__(self, stakes=DEFAULT_STAKES, direction="B"):
        if direction not in ("B", "P"):
            raise ValueError("下注方向只能是B或P")
        self.direction = direction
        self.label = "庄" if direction == "B" else "闲"
        self.stakes = validate_stakes(stakes)
        self.count = 0
        self.history_tail = ""
        self.banker_run = 0
        self.active = False
        self.pause_reason = 'waiting_for_banker'
        self.tier = 0
        self.last_bet = None
        self.bets = 0
        self.wins = 0
        self.full_losses = 0
        self.model_net = Decimal("0")

    def preview(self):
        signal = self.history_tail if self.count and self.count % 3 == 0 else ""
        ready = self.active and signal in PATTERNS
        return {
            "active": self.active,
            "paused": not self.active,
            "pause_reason": self.pause_reason if not self.active else "",
            "banker_run": self.banker_run,
            "count": self.count,
            "pattern": signal if ready else "",
            "direction": self.label if ready else "",
            "stake": self.stakes[self.tier] if ready else "",
            "tier_index": self.tier,
            "stakes": list(self.stakes),
            "next_count": self.count + 1,
            "bets": self.bets,
            "wins": self.wins,
            "full_losses": self.full_losses,
            "model_net": str(self.model_net),
            "last_bet": self.last_bet,
        }

    def consume(self, outcome):
        if outcome == "T" or outcome is None:
            return self.preview()
        if outcome not in ("B", "P"):
            raise ValueError("历史结果只接受B、P或和局T")
        # Keep the model rules in target/opposite order; the ledger retains actual B/P.
        if self.direction == "P":
            outcome = "B" if outcome == "P" else "P"
        pending = self.preview()
        # A losing bet triggered by PPP is the LAST attempt of that player run.
        # After the loss, never emit another PPP until a new B appears.
        ppp_failed = bool(pending["pattern"] == "PPP" and outcome == "P")
        if pending["pattern"]:
            amount = Decimal(pending["stake"])
            win = outcome == "B"
            self.model_net += amount * (Decimal("0.95") if self.direction == "B" else Decimal("1")) if win else -amount
            self.bets += 1
            if win:
                self.wins += 1
                self.tier = 0
            elif self.tier == 2:
                self.full_losses += 1
                self.tier = 0
            else:
                self.tier += 1
            self.last_bet = {
                "count": self.count + 1, "pattern": pending["pattern"],
                "stake": pending["stake"], "direction": self.label,
                "won": win,
            }
        self.count += 1
        self.history_tail = (self.history_tail + outcome)[-3:]
        if outcome == "P":
            self.banker_run = 0
            if ppp_failed:
                self.active = False
                self.pause_reason = "ppp_missed"
            # Stay paused across any number of additional P outcomes.
        else:
            self.banker_run += 1
            if self.banker_run >= 3:
                self.active = False
                self.pause_reason = "three_bankers"
            else:
                # A fresh B after player streak starts a new 1B/2B interval.
                self.active = True
                self.pause_reason = ""
        return self.preview()


def replay(outcomes, stakes=DEFAULT_STAKES):
    tracker = SixModelTracker(stakes)
    for outcome in outcomes:
        tracker.consume(outcome)
    return tracker.preview()
