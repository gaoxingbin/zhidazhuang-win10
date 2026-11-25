"""Independent 10,000-hand rolling preflight, before ANY seven-style UI change.

The preflight never creates/writes user history or cash. It exercises the exact
130 recognizers every newly settled B/P hand and compares them with independent
incremental reference trackers and periodic whole-history replays.
"""
from collections import Counter
from decimal import Decimal
import json
import random
import re
import sys

from four_entry_120 import FourEntryTracker
from six_model_61 import SixModelTracker
from pattern_entry_121 import PatternModelTracker, NAMES, validate

FOUR = ("三珠路", "单跳", "打不同", "二加一")
ALL = FOUR + NAMES
STAKES = ("20", "20000", "80")    # intentionally non-monotone arbitrary settings
EXAMPLES = (
    "PPBPBP",
    "PBBBPPPBPBBBPBBBPPBPB",
    "PPBPBPPBBPPBPBPPB",
    "PBBBPBBPBPPPPBBBBBBBBPB",
    "PBPBBBBPBPPPPBBBPB",
    "PBBBPPPBBPBBBPBBPPPBP",
)
rng = random.Random(81858131)
prefix = "PP".join(EXAMPLES)
road = prefix + "".join(rng.choices("BP", k=10000-len(prefix)))
assert len(road) == 10000

def source_pick(state, graph_amounts):
    """Proposal-only max-amount arbiter: does not write or settle a bet."""
    options = []
    for name in state["models"]:
        options.append((name, Decimal(state["stake"])))
    for name in state["graph_models"]:
        raw = graph_amounts.get(name, "")
        if raw not in ("", None):
            options.append((name, Decimal(validate(raw))))
    if not options:
        return None
    best = options[0]
    for candidate in options[1:]:
        if candidate[1] > best[1]:
            best = candidate
    return best

def audit():
    tracker = FourEntryTracker(STAKES)
    legacy = SixModelTracker(STAKES)
    graph = PatternModelTracker()
    # Independent reference using full group history rather than 12-run cache.
    groups = []
    difference_chain = 0
    difference_ready = False
    played = []
    event_count = 0
    seen = Counter()
    selections = Counter()
    switches = overlaps = empty = high = low = tie_events = replay_checks = 0
    last = ()
    prev = None
    for hand, outcome in enumerate(road, 1):
        # The 130 tracker must retain its signal on ties (ties create no K-line).
        if hand % 113 == 0:
            previous = tracker.preview()
            assert tracker.consume("T", 0) == previous, ("tie altered signal", hand)
            tie_events += 1
        # All 7 decisions are recomputed after exactly this new historical hand.
        # Zero actual stake is deliberate: this preflight is a pure signal audit.
        actual = 0
        current = tracker.consume(outcome, actual)
        legacy.consume(outcome)
        graph.consume(outcome)
        played.append((outcome, actual))
        event_count += 1

        if groups and groups[-1][0] == outcome:
            groups[-1][1] += 1
        else:
            if groups and groups[-1][0] == "B":
                length = groups[-1][1]
                if length == 1:
                    difference_ready = difference_chain == 2
                    difference_chain = 1
                else:
                    difference_ready = False
                    if difference_chain:
                        difference_chain = 2
            groups.append([outcome, 1])

        expected_four = []
        if legacy.preview()["pattern"]:
            expected_four.append(FOUR[0])
        if len(groups) >= 5:
            tail = groups[-5:]
            if ([s for s, n in tail] == list("PBPBP")
                    and all(n == 1 for s, n in tail[1:])):
                expected_four.append(FOUR[1])
        if groups and groups[-1] == ["B", 1]:
            prior = [n for s, n in groups[:-1] if s == "B"]
            if difference_ready:
                expected_four.append(FOUR[2])
            # B176: independent full-history oracle for one OR multiple
            # consecutive multi-B groups, followed by exactly two singletons.
            shape = "".join("S" if n == 1 else "M" for n in prior)
            if re.search(r"SSM+SS$", shape):
                expected_four.append(FOUR[3])
        expected_three = tuple(name for name, value in
                               ((NAMES[0], graph.pat()),
                                (NAMES[1], graph.single_pat()),
                                (NAMES[2], graph.player_turn())) if value)
        expected = tuple(expected_four) + expected_three

        assert tracker.count == hand, ("lagging hand count", hand, tracker.count)
        assert current["count"] == hand, ("count preview", hand)
        assert tuple(current["models"]) == tuple(expected_four), ("four mismatch", hand, expected_four, current["models"])
        assert tuple(current["graph_models"]) == expected_three, ("graph mismatch", hand, expected_three, current["graph_models"])
        assert tuple(current["all_models"]) == expected, ("all mismatch", hand)
        assert len(set(expected)) == len(expected), ("duplicate model", hand)
        assert all(x in ALL for x in expected), ("unknown model", hand)
        assert current == tracker.preview(), ("stale view", hand)
        assert current["tier_index"] == 0 and current["bets"] == 0, ("preflight wrote stake state", hand)

        if hand % 71 == 1:
            graph_amounts = {
                NAMES[0]: rng.choice(("20","200","20000","123.45","100000","")),
                NAMES[1]: rng.choice(("20","200","20000","0.1","")),
                NAMES[2]: rng.choice(("20","200","20000","100000","")),
            }
            # Ensure the simulation actually covers user-specified 20 / 20000
            for v in graph_amounts.values():
                if v == "20": low += 1
                if v == "20000": high += 1
        chosen = source_pick(current, graph_amounts)
        eligible = [(name, Decimal(current["stake"])) for name in expected_four]
        eligible += [(name, Decimal(graph_amounts[name])) for name in expected_three if graph_amounts[name] != ""]
        if chosen:
            max_amount = max(amount for name, amount in eligible)
            assert chosen in eligible and chosen[1] == max_amount, ("max selection", hand, chosen, eligible)
            assert chosen[0] in expected, ("stale source", hand, chosen)
            selections[chosen[0]] += 1
        else:
            assert not eligible, ("missing suggested max", hand)
        if not expected:
            empty += 1
            assert chosen is None, ("stale box at idle", hand)
        if len(expected) >= 2:
            overlaps += 1
        if prev is not None and expected != prev:
            switches += 1
        prev = expected
        for name in expected:
            seen[name] += 1

        # FULL replay checkpoint is a fresh instance, not a shared-cache or
        # shared tracker. 10,000 entries => every 100th bar plus final.
        if hand % 100 == 0 or hand == 10000:
            rerun = FourEntryTracker(STAKES)
            for historical_result, historical_stake in played:
                rerun.consume(historical_result, historical_stake)
            assert rerun.preview() == current, ("full replay mismatch", hand)
            replay_checks += 1

    assert event_count == 10000
    assert all(seen[x] > 0 for x in ALL), ("some modes never exercised", dict(seen))
    assert overlaps > 0 and switches > 0 and empty > 0 and tie_events > 0
    # This preflight verifies signal detection only; settling selected stake
    # with mixed independent progression requires an additional integration audit.
    result = dict(status="passed", base="81858-B-130-four-entry-source",
                  new_candles=event_count, seven_checks=event_count*7,
                  ties_no_candle=tie_events, full_replay_checkpoints=replay_checks,
                  signal_changes=switches, overlapping_hands=overlaps,
                  no_signal_hands=empty, mode_occurrences=dict(seen),
                  proposed_max_selection_counts=dict(selections),
                  configured_four_stakes=list(STAKES),
                  sampled_graph_low_20=low, sampled_graph_high_20000=high,
                  scope="signal correctness + proposal-only maximum; NO cash/bet writes",
                  warnings=["Simulation is not a proof of future prediction accuracy.",
                            "Mixed seven-mode actual-bet tier isolation not yet implemented."])
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return result

if __name__ == "__main__":
    try:
        audit()
    except Exception as exc:
        import traceback
        traceback.print_exc()
        sys.exit(1)
