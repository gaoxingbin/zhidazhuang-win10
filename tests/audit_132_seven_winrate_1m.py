"""B132: 1,000,000 effective eight-deck baccarat B/P outcome win-rate audit.

This *only* simulates hypothetical outcomes and existing model recognizers.
No personal ledger, files, accounts, and no cash modifications.

Every wager decision is made from the last settled hand BEFORE the new
simulated hand is dealt (prevents lookahead). Ties do not advance B/P roads.
All seven active patterns are separately scored on the same next hand; their
counts can overlap. Only the greatest-amount pattern is selected for the
merged seven-entry system (settings below are illustrations, not user data).
"""
import json
import random
import sys
from pathlib import Path
from collections import Counter
from decimal import Decimal

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from four_entry_120 import FourEntryTracker
from seven_entry_132 import SEVEN_NAMES, FOUR_NAMES, GRAPH_NAMES, choose_seven_entry

SEED = 81858132100
VALID_HANDS = 1000000
SHOE_DECKS = 8
# These example stake settings impact ONLY which overlapping pattern is chosen.
# They do NOT change separate pattern win rates.
FOUR_EXAMPLE = ("40", "80", "160")
GRAPH_EXAMPLE = {"拍拍连": "200", "单拍连": "80", "闲转庄": "150"}
COMMISSION = Decimal("0.95")


def fresh_shoe(rng):
    # In each deck: 1..9 occurs four times, 10/J/Q/K each count as 0,
    # so zero-value cards appear 16 times, exactly 52 cards per deck.
    cards = ([0]*16 + [value for value in range(1, 10) for _ in range(4)]) * SHOE_DECKS
    assert len(cards) == 416
    rng.shuffle(cards)
    return cards


def draw_baccarat(cards):
    # Standard dealing order: Player-1, Banker-1, Player-2, Banker-2.
    player_first = cards.pop()
    banker_first = cards.pop()
    player_second = cards.pop()
    banker_second = cards.pop()
    p = (player_first + player_second) % 10
    b = (banker_first + banker_second) % 10
    if p < 8 and b < 8:
        third = None
        if p <= 5:
            third = cards.pop()
            p = (p + third) % 10
        if third is None:
            # Player stood at 6 or 7; Banker draws on 0..5.
            banker_draws = b <= 5
        else:
            banker_draws = (
                b <= 2 or
                (b == 3 and third != 8) or
                (b == 4 and 2 <= third <= 7) or
                (b == 5 and 4 <= third <= 7) or
                (b == 6 and 6 <= third <= 7)
            )
        if banker_draws:
            b = (b + cards.pop()) % 10
    return "B" if b > p else "P" if p > b else "T"


def rate(w, n):
    return round(100.0 * w / n, 4) if n else None


def assemble(name, appearances, wins):
    total = appearances[name]
    success = wins[name]
    losses = total - success
    # Per one-unit hypothetical Banker bet, BEFORE any dynamic stake sizing.
    net_units = Decimal(success) * COMMISSION - Decimal(losses)
    return dict(name=name, bets=total, wins=success, losses=losses,
                win_rate_pct=rate(success, total),
                roi_pct_flat_one_unit=round(float(net_units / Decimal(total) * 100),4) if total else None)


def simulate():
    rng = random.Random(SEED)
    tracker = FourEntryTracker(FOUR_EXAMPLE)
    shoe = []
    shoes = 0
    ties = 0
    events = 0
    all_patterns = Counter()
    all_wins = Counter()
    chosen = Counter()
    chosen_wins = Counter()
    segments = []
    selected_stakes = Decimal("0")
    selected_net = Decimal("0")
    overlap_events = 0
    idle_events = 0
    any_signal = 0
    any_signal_wins = 0
    selected_total = 0
    selected_win_total = 0
    segment_selected = segment_win = segment_any = segment_any_win = 0
    total_seen = 0
    # Winning episodes: record how many successive LOSING bets happened
    # immediately before the next WINNING bet. Hands without a bet do NOT
    # increment or reset the losing-bet counter.
    current_losses = 0
    maximum_losses = 0
    recovered_histogram = Counter()  # excludes wins after 0 losses
    all_wins_prev_losses = Counter()   # includes wins after 0 losses
    loss_runs_before_win = []
    mode_current_losses = Counter()
    mode_longest_losses = Counter()

    while events < VALID_HANDS:
        if len(shoe) <= 52:  # stop roughly one deck before the end
            shoe = fresh_shoe(rng)
            shoes += 1
        outcome = draw_baccarat(shoe)
        if outcome == "T":
            ties += 1
            old = tracker.preview()
            assert tracker.consume("T", 0) == old, "Tie must not change B/P signals"
            continue
        assert outcome in ("B", "P")
        events += 1
        success = outcome == "B"
        if success:
            total_seen += 1

        # Observe current next-hand signals, before recording outcome.
        state = tracker.preview()
        models = tuple(state["all_models"])
        assert len(models) == len(set(models)), ("duplicated signals", events, models)
        assert set(models).issubset(set(SEVEN_NAMES)), ("unrecognized signal", events, models)

        for model in models:
            all_patterns[model] += 1
            if success:
                all_wins[model] += 1
                mode_current_losses[model] = 0
            else:
                mode_current_losses[model] += 1
                mode_longest_losses[model] = max(mode_longest_losses[model], mode_current_losses[model])
        if models:
            any_signal += 1
            segment_any += 1
            if success:
                any_signal_wins += 1
                segment_any_win += 1
        else:
            idle_events += 1
        if len(models) > 1:
            overlap_events += 1

        # Exact production B132 maximum-source selector. Winner of same-hand
        # overlap is the only simulated real wager; no duplicate settlements.
        winner = choose_seven_entry(state, GRAPH_EXAMPLE)
        if winner:
            name = winner["name"]
            assert name in models, ("stale source", events, name, models)
            actual = Decimal(winner["amount"])
            assert actual > 0
            chosen[name] += 1
            selected_total += 1
            segment_selected += 1
            selected_stakes += actual
            selected_net += actual * (COMMISSION if success else Decimal("-1"))
            if success:
                all_wins_prev_losses[current_losses] += 1
                if current_losses:
                    recovered_histogram[current_losses] += 1
                    loss_runs_before_win.append(current_losses)
                current_losses = 0
                chosen_wins[name] += 1
                selected_win_total += 1
                segment_win += 1
            else:
                current_losses += 1
                maximum_losses = max(maximum_losses, current_losses)
            # Four-mode tier advances only when the selected source is four.
            tracker.consume(outcome, str(actual), bet_source=name)
        else:
            tracker.consume(outcome, 0, bet_source="")
            assert not models, ("unexpected non-selected active pattern", events, models)
        assert tracker.count == events, ("dropped or duplicated bar", events)
        if events % 100000 == 0:
            segments.append(dict(segment=events//100000,
                                start=events-99999,end=events,
                                hands=100000,
                                any_signal_bets=segment_any,
                                any_signal_wins=segment_any_win,
                                any_signal_win_rate_pct=rate(segment_any_win,segment_any),
                                chosen_bets=segment_selected,
                                chosen_wins=segment_win,
                                chosen_win_rate_pct=rate(segment_win,segment_selected)))
            if events == 100000:
                # Independent published 100k run with same seed and settings.
                assert total_seen == 50747, ("100k Banker prefix changed",total_seen)
                assert selected_total == 32435 and selected_win_total == 16368, (
                    "100k seven-entry prefix changed",selected_total,selected_win_total)
                assert ties == 10541 and maximum_losses == 15, (
                    "100k shoe/streak prefix changed",ties,maximum_losses)
            print("CHECKPOINT_100K",json.dumps(segments[-1],ensure_ascii=False),flush=True)
            segment_selected=segment_win=segment_any=segment_any_win=0

    seven = [assemble(name, all_patterns, all_wins) for name in SEVEN_NAMES]
    selected = [assemble(name, chosen, chosen_wins) for name in SEVEN_NAMES]
    assert all(item["bets"] > 0 for item in seven), seven
    assert sum(x["bets"] for x in selected) == selected_total
    assert sum(x["wins"] for x in selected) == selected_win_total
    assert selected_total <= any_signal <= VALID_HANDS
    assert idle_events + any_signal == VALID_HANDS
    assert len(segments) == 10 and sum(x["hands"] for x in segments) == VALID_HANDS
    assert sum(x["chosen_bets"] for x in segments) == selected_total
    # Consecutive-loss distribution is calculated ONLY on the single actually
    # selected merged wager stream, with all nonbetting hands skipped.
    def bin_for(n):
        if n <= 3: return "1–3"
        if n <= 6: return "4–6"
        if n <= 9: return "7–9"
        return "10+"
    bins = Counter()
    for n, how_many in recovered_histogram.items():
        bins[bin_for(n)] += how_many
    recovered_total = sum(recovered_histogram.values())
    assert recovered_total == len(loss_runs_before_win)
    assert sum(all_wins_prev_losses.values()) == selected_win_total
    assert maximum_losses >= max(recovered_histogram,default=0)
    # How often a run of >=k losses has occurred (including unfinished tail).
    continuous_loss_runs = list(loss_runs_before_win) + ([current_losses] if current_losses else [])
    thresholds={str(k):sum(run>=k for run in continuous_loss_runs) for k in (2,3,4,5,6,8,10,12,15,18,20,25,30)}
    result = dict(status="passed",edition="只打庄81858-132",
        shoe_rule="Eight decks, standard Player/Banker third-card rules; restart before final ~52 cards",
        effective_bp_hands=VALID_HANDS, tie_hands_excluded=ties,
        physical_hands=VALID_HANDS+ties,shoes=shoes,
        banker_wins=total_seen,player_wins=VALID_HANDS-total_seen,
        baseline_banker_win_rate_pct=rate(total_seen,VALID_HANDS),
        seed=SEED,
        separate_patterns=seven,
        merged_example_stakes=dict(four=list(FOUR_EXAMPLE),graph=GRAPH_EXAMPLE),
        chosen_pattern_breakdown=selected,
        per_pattern_max_consecutive_losses={name:mode_longest_losses[name] for name in SEVEN_NAMES},
        merged_loss_streak=dict(
            max_consecutive_losses=maximum_losses,
            max_recovered_losses_before_win=max(recovered_histogram,default=0),
            trailing_unrecovered_losses=current_losses,
            win_after_zero_losses=all_wins_prev_losses[0],
            recovered_loss_runs=recovered_total,
            recovery_histogram={str(k):recovered_histogram[k] for k in sorted(recovered_histogram)},
            recovery_bands={k:dict(count=bins[k],percent_of_recovered_runs=rate(bins[k],recovered_total))
                            for k in ("1–3","4–6","7–9","10+")},
            streaks_reaching_at_least=thresholds,
            basis="actual merged selected bets only; no-signal K-lines ignored; wins reset streak"),
        verified_first_100k=dict(bankers=50747, selected_bets=32435, selected_wins=16368,
                                 ties=10541, maximum_loss_streak=15),
        any_pattern_eligible=dict(bets=any_signal,wins=any_signal_wins,
                                  losses=any_signal-any_signal_wins,
                                  win_rate_pct=rate(any_signal_wins,any_signal)),
        merged_selected=dict(bets=selected_total,wins=selected_win_total,
                             losses=selected_total-selected_win_total,
                             win_rate_pct=rate(selected_win_total,selected_total),
                             net_after_banker_commission=str(selected_net),
                             total_staked=str(selected_stakes),
                             staking_roi_pct=round(float(selected_net/selected_stakes*100),4) if selected_stakes else None),
        simultaneous_signals=overlap_events,no_signal_hands=idle_events,
        per_100000_hands=segments,
        note="Overlapping signals each count for their individual mode, but merged selection bets only once (maximum amount). Loss streaks follow merged actual bet stream, skipping hands with no wager. All seven recommend Banker in this version. No lookahead; one random sample does not prove advantage.")
    print("B132_SEVEN_1M_RESULT "+json.dumps(result,ensure_ascii=False,sort_keys=True),flush=True)
    return result


if __name__=="__main__":
    simulate()
