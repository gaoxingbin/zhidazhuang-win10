"""Count only confirmed one/two-Banker runs and their following Player run."""
from collections import deque
from itertools import islice


def rolling_strength(recent, previous):
    """Apply the original 10-versus-10 rule to Banker counts."""
    if recent >= 6 and recent - previous >= 2:
        return 1
    if recent <= 4 and previous - recent >= 2:
        return -1
    return 0

def double_sixty_strength(recent, previous):
    """Two 60% gates: last 10 and last 20, mirrored for Player; no trend gate."""
    total = recent + previous
    if recent >= 6 and total >= 12:
        return 1
    if recent <= 4 and total <= 8:
        return -1
    return 0


def fusion_strength(recent, previous):
    """Symmetric three-gate entry, using only the last 20 valid outcomes."""
    total = recent + previous
    if recent >= 6 and total >= 12 and recent - previous >= 2:
        return 1
    if recent <= 4 and total <= 8 and previous - recent >= 2:
        return -1
    return 0


class ShortBankerRegion:
    def __init__(self):
        self.banker = self.player = 0
        self.banker_run = 0
        self.following_short_run = False
        self.window = deque(maxlen=20)
        self.regional_hands = 0

    def consume(self, result):
        if result == "B":
            self.banker_run = min(3, self.banker_run + 1)
            self.following_short_run = False
            if self.banker_run == 3:
                self.window.clear()
                self.regional_hands = 0
        elif result == "P":
            if self.banker_run:
                self.following_short_run = self.banker_run < 3
                if self.following_short_run:
                    self.banker += self.banker_run
                    self.regional_hands += self.banker_run
                    self.window.extend([1] * self.banker_run)
                self.banker_run = 0
            if self.following_short_run:
                self.player += 1
                self.regional_hands += 1
                self.window.append(0)

    def view(self):
        recent = sum(islice(self.window, max(0, len(self.window) - 10), None))
        previous = sum(islice(self.window, 10)) if len(self.window) == 20 else None
        signal = rolling_strength(recent, previous) if previous is not None else 0
        return dict(banker=self.banker, player=self.player, hands=self.regional_hands,
                    previous=previous, recent=recent, signal=signal)
