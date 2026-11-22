"""Read-only 10,000-hand independent full-board six-formula signal preflight.

Against FROZEN B132 source. Uses production B133 source; no edits to personal account data.
Every appended B/P bar checks the rolling three-hand suffix and ALL six
pre-existing formulas; no active one/two-B gate, no modulo-three gate.
Seven B132 recognizers still run independently. Ties do not form a bar.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import random
import json
from collections import Counter
from decimal import Decimal
from four_entry_120 import FourEntryTracker
from six_model_61 import PATTERNS
from seven_entry_132 import SEVEN_NAMES
from all_board_three_133 import signal, NAME
from eight_entry_133 import choose_eight_entry, EIGHT_NAMES

PATTERN_SET=set(PATTERNS)
NEW=NAME
NEW_AMOUNT="200"
SEVEN_AMOUNTS={"拍拍连":"20","单拍连":"20000","闲转庄":"80"}

def full_board_from_history(road):
    last=road[-3:]
    return last if len(last)==3 and last in PATTERN_SET else ""

def decide_eight(state,p):
    return choose_eight_entry(state, SEVEN_AMOUNTS, NEW_AMOUNT)

def run():
    rng=random.Random(81858133)
    road=""
    tracker=FourEntryTracker(("40","80","160"))
    result_counts=Counter()
    win_counts=Counter()
    old_counts=Counter()
    former_restricted=0
    expanded_only=0
    simultaneous=0
    selections=Counter()
    no_signal=0
    tie_count=0
    replay_checks=0
    for i in range(1,10001):
        if i%113==0:
            frozen=tracker.preview()
            assert tracker.consume("T",0)==frozen
            assert full_board_from_history(road)==full_board_from_history(road+"")
            tie_count+=1
        before=tracker.preview()
        # Extra model can be eligible after ANY last three non-tie B/P
        # independent of the six-model engine's 1/2-B gate or hand modulo.
        full=full_board_from_history(road)
        assert full==signal(road)
        assert full==before["full_board_pattern"],(i,full,before["full_board_pattern"])
        assert tuple(before["all_eight_models"])==tuple(before["all_models"])+((NEW,) if full else ())
        assert len(EIGHT_NAMES)==8 and tuple(EIGHT_NAMES[:7])==tuple(SEVEN_NAMES)
        if full:
            result_counts[full]+=1
            if "三珠路" in before["models"]:former_restricted+=1
            else:expanded_only+=1
        if before["models"] or before["graph_models"]:
            for name in before["all_models"]:old_counts[name]+=1
        if full and before["all_models"]:simultaneous+=1
        if not full and not before["all_models"]:no_signal+=1
        winning=decide_eight(before,full)
        if winning:selections[winning["name"]]+=1
        outcome=rng.choice("BP")
        if outcome=="B" and full:win_counts[full]+=1
        tracker.consume(outcome,0,bet_source="")
        road+=outcome
        assert tracker.count==i
        # Immediate own-source recurrence vs independent full history.
        assert full_board_from_history(road)==(
            tracker.legacy.history_tail if tracker.legacy.history_tail in PATTERN_SET else "")
        if i%100==0:
            copy=FourEntryTracker(("40","80","160"))
            for symbol in road:copy.consume(symbol,0,bet_source="")
            assert tracker.preview()==copy.preview(),i
            assert full_board_from_history(road)==(
                copy.legacy.history_tail if copy.legacy.history_tail in PATTERN_SET else "")
            replay_checks+=1
    assert all(result_counts[p]>0 for p in PATTERNS),result_counts
    assert former_restricted+expanded_only==sum(result_counts.values())
    assert expanded_only>0 and former_restricted>0
    assert tie_count>0 and replay_checks==100
    assert sum(selections.values())+no_signal==10000
    assert set(old_counts)==set(SEVEN_NAMES),old_counts
    assert sum(result_counts.values())==7444
    assert expanded_only==5428
    assert former_restricted==2016
    assert sum(win_counts.values())==3752
    data=dict(status="passed",bars=10000,
      new_mode_checks=60000,old_mode_checks=70000,total_mode_checks=130000,
      per_pattern_counts={p:result_counts[p] for p in PATTERNS},
      per_pattern_win_rate_pct={p:round(100*win_counts[p]/result_counts[p],3) for p in PATTERNS},
      all_board_eligible=sum(result_counts.values()),all_board_wins=sum(win_counts.values()),
      all_board_win_rate_pct=round(100*sum(win_counts.values())/sum(result_counts.values()),3),
      original_restricted_overlap=former_restricted,expanded_only_signal=expanded_only,
      overlaps_existing_seven=simultaneous,ties_ignored=tie_count,
      replay_from_scratch_checks=replay_checks,
      no_entry_hands=no_signal,
      chooser_selected=dict(selections),frozen_seven_mode_hits=dict(old_counts),
      note="Preflight only, independent 10k random B/P bars. No production modification. FULL mode previews the NEXT hand from preceding three results.")
    print("EIGHT_POSTCHECK_10000_RESULT "+json.dumps(data,ensure_ascii=False,sort_keys=True),flush=True)

if __name__=="__main__":run()
