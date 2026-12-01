"""B120: four advisory entry patterns, one shared positive progression.
Read recorded B/P outcomes only; ties do not advance the road or the stake tier.
No casino connection or separate accounting ledger.
"""
from collections import deque
from decimal import Decimal, InvalidOperation
from six_model_61 import SixModelTracker, DEFAULT_STAKES, validate_stakes

_UNSPECIFIED = object()

class FourEntryTracker:
    def __init__(self, stakes=DEFAULT_STAKES):
        self.stakes = validate_stakes(stakes)
        self.active_stakes = tuple(v for v in self.stakes if v)
        self.legacy = SixModelTracker(self.stakes)
        self.runs = deque(maxlen=12)
        self.single_count = 0
        self.double_ready = False
        self.rolling_road_tail = ""  # B142: latest eight effective B/P hands, independent of display pages
        # Independent historical state for 打不同, not limited by the display's 12 runs.
        self.different_chain = 0
        self.different_ready = False
        # B176: independently remember two singleton groups and the whole
        # following multi-B block; never rely on the 12-run display tail.
        self.two_plus_single_count = 0
        self.two_plus_reference = False
        self.two_plus_in_multi = False
        from pattern_entry_121 import PatternModelTracker
        self.pattern_models = PatternModelTracker()
        from boll_entry_161 import BollEntry
        self.boll_entry = BollEntry()
        self.player_entry_tail = ""
        self.pat_success_count = 0  # B134: read-only consecutive winning 拍拍连 groups
        self.count = self.tier = self.bets = self.wins = self.full_losses = 0
        self.completed_wins = 0
        self.model_net = Decimal("0")
        self.last_bet = None

    def modes(self):
        old = self.legacy.preview()
        modes = ["三珠路"] if old["pattern"] else []
        runs = list(self.runs)
        if len(runs) >= 5:
            tail = runs[-5:]
            if ([r[0] for r in tail] == list("PBPBP")
                    and all(n == 1 for _, n in tail[1:])):
                modes.append("单跳")
        if runs and runs[-1] == ("B", 1):
            if self.different_ready:
                modes.append("打不同")
            if self.two_plus_reference and self.two_plus_single_count == 2:
                modes.append("二加一")
        return modes

    def preview(self):
        state = self.legacy.preview()
        modes = self.modes()
        from pattern_entry_121 import PLAYER_PAT, signals
        graph_modes = signals(self.runs, self.pattern_models)
        # Compute both display groups from the same settled hand, never from
        # a selected mode. Keep four-mode stake/statistics logic unchanged.
        state.update(graph_models=graph_modes, all_models=tuple(modes)+graph_modes)
        # B133: eighth FULL-BOARD 3-bead mode. Preserve all seven B132
        # fields and original modulo/1-2-B restrictions exactly as before.
        from all_board_three_133 import NAME as FULL_NAME, signal as full_signal
        new_pattern = full_signal(self.legacy.history_tail)
        state["full_board_pattern"] = new_pattern
        state["boll_entry_161"] = self.boll_entry.signal
        state["all_eight_models"] = state["all_models"] + ((FULL_NAME,) if new_pattern else ())
        from casino_road_141 import matched_patterns
        state["casino_rolling_tail"] = self.rolling_road_tail
        state["casino_rolling_matches"] = matched_patterns(self.rolling_road_tail)
        state["reverse_single_signal"] = self.single_count >= 4 and bool(self.runs and self.runs[-1] == ("B", 1))
        state["reverse_double_signal"] = self.double_ready and bool(self.runs and self.runs[-1] == ("B", 2))
        state["all_nineteen_models"] = state["all_eight_models"] + tuple(
            "赌场图形:%s:%s" % (side, pattern) for side, pattern in state["casino_rolling_matches"]
        ) + (("突破打单跳",) if state["reverse_single_signal"] else ()) + (("两庄打闲",) if state["reverse_double_signal"] else ())
        from player_entry_188 import buy_signals
        state["player_indicator_signals"] = buy_signals(self.player_entry_tail)
        state["player_pat_signal"] = self.pattern_models.player_pat()
        if state["player_pat_signal"]:
            state["all_nineteen_models"] += (PLAYER_PAT,)
        state["pat_success_count"] = self.pat_success_count
        state["shared_tier_stake"] = self.active_stakes[self.tier]
        state.update(active=bool(modes) or state["active"], paused=not modes and state["paused"],
                     pattern=(state["pattern"] or modes[0]) if modes else "",
                     models=modes, direction="庄" if modes else "",
                     stake=self.active_stakes[self.tier] if modes else "",
                     tier_index=self.tier, bets=self.bets, wins=self.wins,
                     full_losses=self.full_losses, completed_wins=self.completed_wins,
                     model_net=str(self.model_net), last_bet=self.last_bet)
        if modes:
            state["pause_reason"] = ""
        return state

    def consume(self, outcome, actual_stake=_UNSPECIFIED, direction="B", bet_source=None, *, entry_rules_206=False):
        if outcome in ("T", None):
            return self.preview()
        if outcome not in ("B", "P"):
            raise ValueError("历史结果只接受B、P或和局T")
        pending = self.preview()
        if entry_rules_206 and direction == 'B':
            from entry_rules_206 import banker_state
            pending = banker_state(pending)
        amount = Decimal("0")
        if pending["models"]:
            try:
                amount = Decimal(pending["stake"] if actual_stake is _UNSPECIFIED else str(actual_stake))
            except (InvalidOperation, ValueError, TypeError):
                pass
        # Missing source means a historical pre-B132 event: replay unchanged.
        # New B132 graph-only selections must NEVER advance the four-mode tier.
        four_selected = bet_source is None or bet_source in pending["models"]
        if amount.is_finite() and amount > 0 and direction == "B" and pending["models"] and four_selected:
            won = outcome == "B"
            self.bets += 1
            self.model_net += amount * Decimal("0.95") if won else -amount
            if won:
                self.wins += 1
                if self.tier == len(self.active_stakes) - 1:
                    self.completed_wins += 1
                    self.tier = 0
                else:
                    self.tier += 1
            else:
                self.full_losses += 1
                self.tier = 0
            self.last_bet = dict(count=self.count+1, pattern=pending["pattern"],
                                 models=pending["models"], stake=str(amount), direction="庄", won=won)
        last_side, last_size = self.runs[-1] if self.runs else (None, 0)
        if outcome == "B":
            if last_side != "B":
                self.single_count += 1
            else:
                self.single_count = 0
                if last_size >= 2:
                    self.double_ready = False
        elif last_side == "B" and last_size == 2:
            self.double_ready = True
        self.legacy.consume(outcome)
        # Observe the original signal before consuming; never modify its recognizer.
        from pat_run_count_134 import next_count
        self.pat_success_count = next_count(self.pat_success_count, self.pattern_models, outcome)
        self.pattern_models.consume(outcome)
        self.boll_entry.consume(outcome)
        self.count += 1
        self.player_entry_tail = (self.player_entry_tail + outcome)[-21:]
        self.rolling_road_tail = (self.rolling_road_tail + outcome)[-8:]
        if self.runs and self.runs[-1][0] == outcome:
            self.runs[-1] = (outcome, self.runs[-1][1] + 1)
        else:
            if self.runs and self.runs[-1][0] == "B":
                length = self.runs[-1][1]
                # Only completed Banker groups update the reference.
                # A multi-B block can contain one or many groups.
                if length == 1:
                    self.two_plus_single_count = min(3, self.two_plus_single_count + 1)
                    self.two_plus_in_multi = False
                else:
                    if not self.two_plus_in_multi:
                        self.two_plus_reference = self.two_plus_single_count >= 2
                    self.two_plus_single_count = 0
                    self.two_plus_in_multi = True
                if length == 1:
                    # The first singleton following a chain closes that
                    # historical reference; the next new B can be a match.
                    self.different_ready = self.different_chain == 2
                    self.different_chain = 1
                else:
                    self.different_ready = False
                    if self.different_chain:
                        self.different_chain = 2
            self.runs.append((outcome, 1))
        return self.preview()
