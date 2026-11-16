"""Version 85: read-only, entry-only Banker/Player signal statistics.

Every signal is judged using the NEXT effective B/P result. Ties do not
advance the counters. No historical result is read when emitting a signal.
"""
from collections import Counter


class SignalSide:
    def __init__(self, side):
        self.side = side
        self.right = self.wrong = 0
        self.last_success = None
        self.pending_errors = 0
        self.consecutive_wrong = 0  # Also counts misses before first success.
        self.records = []  # (first_success_hand, next_success_hand, errors_between, effective_gap)
        self.error_hist = Counter()
        self.gap_hist = Counter()
        self.total_gap = 0
        self.shortest = self.longest = 0
        self.three_hist = Counter()
        self.three_completed = 0
        self.three_net = 0.0
        self.three_peak = 0.0
        self.three_max_drawdown = 0.0
        self.three_loss_run = self.three_max_loss_run = 0

    def settled(self, correct, hand):
        if not correct:
            self.consecutive_wrong += 1
            self.wrong += 1
            if self.last_success is not None:
                self.pending_errors += 1
            return
        self.consecutive_wrong = 0
        self.right += 1
        if self.last_success is not None:
            gap = hand - self.last_success
            errors = self.pending_errors
            self.records.append((self.last_success, hand, errors, gap))
            self.error_hist[errors] += 1
            self.gap_hist[gap] += 1
            self.total_gap += gap
            self.shortest = min(self.shortest or gap, gap)
            self.longest = max(self.longest, gap)
        self.last_success = hand
        self.pending_errors = 0

    def finish_three(self, wins, profit):
        self.three_completed += 1
        self.three_hist[wins] += 1
        self.three_net += profit
        self.three_peak = max(self.three_peak, self.three_net)
        self.three_max_drawdown = max(self.three_max_drawdown,
                                      self.three_peak - self.three_net)
        if profit < -1e-9:
            self.three_loss_run += 1
            self.three_max_loss_run = max(self.three_max_loss_run, self.three_loss_run)
        else:
            self.three_loss_run = 0

    def view(self, hand):
        group_count = len(self.records)
        return dict(right=self.right, wrong=self.wrong,
                    rate=self.right / (self.right + self.wrong) if self.right + self.wrong else None,
                    pending=self.pending_errors,
                    consecutive_wrong=self.consecutive_wrong,
                    # At the beginning there is no completed success-to-success interval.
                    live=hand - self.last_success if self.last_success is not None else None,
                    last_success=self.last_success,
                    first=self.records[0][0] if self.records else 0,
                    last=self.last_success or 0,
                    shortest=self.shortest, longest=self.longest,
                    histogram=self.error_hist, gap_hist=self.gap_hist,
                    total_gap=self.total_gap, groups=group_count,
                    records=self.records,
                    triple=dict(completed=self.three_completed,
                                histogram=self.three_hist, net=self.three_net,
                                max_drawdown=self.three_max_drawdown,
                                loss_run=self.three_loss_run,
                                max_loss_run=self.three_max_loss_run))


class StrengthStatistics:
    def __init__(self):
        self.sides = {1: SignalSide(1), -1: SignalSide(-1)}
        self.pending_first = None   # (side, entry_hand): resolved on the next effective hand
        self.three_active = []      # [side, hands_seen, wins, net_units]

    def consume(self, actual, hand):
        """Call once per EFFECTIVE result, before evaluating this candle's new signal."""
        if self.pending_first is not None:
            side, entry_hand = self.pending_first
            if hand <= entry_hand:
                raise ValueError("A signal cannot judge its own entry candle")
            self.sides[side].settled(actual == side, hand)
            self.pending_first = None
        continuing = []
        for trial in self.three_active:
            side, seen, wins, profit = trial
            wins += int(actual == side)
            profit += (0.95 if side == 1 else 1.0) if actual == side else -1.0
            seen += 1
            if seen == 3:
                self.sides[side].finish_three(wins, profit)
            else:
                continuing.append([side, seen, wins, profit])
        self.three_active = continuing

    def signal(self, side, hand):
        """Only one newly marked entry candle starts one trial for this side."""
        if side not in (1, -1):
            raise ValueError("Unknown signal side")
        if self.pending_first is not None:
            raise ValueError("Prior entry has not received its next effective outcome")
        self.pending_first = (side, hand)
        self.three_active.append([side, 0, 0, 0.0])

    def view(self, hand):
        return {side: stats.view(hand) for side, stats in self.sides.items()}
