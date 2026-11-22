"""B132 10k new K-lines x 7 modes, LIVE chooser against an independent arbiter.

No DB or stake settlement. One fresh K-line triggers a full seven-mode
recognition pass, then maximum-amount selection among the CURRENT triggers.
"""
from collections import Counter
from decimal import Decimal
import json
import random
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from audit_seven_rolling_131 import audit as audit_recognizers, road, ALL
from four_entry_120 import FourEntryTracker
from seven_entry_132 import choose_seven_entry, FOUR_NAMES, GRAPH_NAMES

SEED=81858132
rng=random.Random(SEED)


def independent_best(preview, values):
    choices=[]
    for name in FOUR_NAMES:
        if name in preview["models"]:
            choices.append((name,Decimal(preview["stake"]),str(preview["stake"]),"four"))
    for name in GRAPH_NAMES:
        if name in preview["graph_models"] and values.get(name):
            val=Decimal(str(values[name]))
            if val.is_finite() and val>0:
                choices.append((name,val,str(values[name]),"graph"))
    if not choices:
        return None
    best=max(choices,key=lambda e:e[1])
    return dict(name=best[0],amount=best[2],group=best[3])


def main():
    # First exercise seven historical conditions against separately replayed
    # reference trackers and the 100 whole-history rebuild checkpoints.
    recognizers=audit_recognizers()
    tracker=FourEntryTracker(("20","20000","80"))
    hit=Counter()
    selected=Counter()
    overlap=0
    no_signal=0
    changed=0
    previous=None
    tie_checks=0
    for hand,candle in enumerate(road,1):
        if hand % 113==0:
            old=tracker.preview()
            assert tracker.consume("T",0)==old,("tie K-line changed",hand)
            tie_checks+=1
        preview=tracker.consume(candle,0)
        present=tuple(preview["models"])+tuple(preview["graph_models"])
        assert len(present)==len(set(present)),("duplicate current trigger",hand,present)
        assert set(present).issubset(ALL),("unexpected trigger",hand,present)
        assert preview["count"]==hand,("stale K-line count",hand)
        if previous is not None and previous!=present:changed+=1
        previous=present
        for name in present:hit[name]+=1
        if len(present)>1:overlap+=1
        if not present:no_signal+=1
        # Three independently editable settings; deliberately cross 20, 200,
        # 20,000 and decimals. Every candle gets a fresh amount arbitration.
        choices=["","0.1","20","200","20000","99999.99"]
        values={name:rng.choice(choices) for name in GRAPH_NAMES}
        observed=choose_seven_entry(preview,values)
        expected=independent_best(preview,values)
        assert observed==expected,("B132 production maximum mismatch",hand,observed,expected,present,values)
        if observed:
            assert observed["name"] in present,("stale source",hand,observed)
            selected[observed["name"]]+=1
        if not present:assert observed is None
    assert all(hit[name]>0 for name in ALL),(hit,"not all seven appeared")
    assert len(road)==10000 and tie_checks and overlap and changed and no_signal
    result=dict(status="passed", new_candles=10000,seven_mode_checks=70000,
                independent_replay_checkpoints=recognizers["full_replay_checkpoints"],
                overlap_candles=overlap,no_signal_candles=no_signal,
                changed_signals=changed,ties_not_counted=tie_checks,
                mode_hits=dict(hit),winner_counts=dict(selected),
                max_selection_checks=10000,
                detection_mismatch=0,selected_max_mismatch=0,
                source_mismatch=0)
    print("SEVEN_132_RESULT",json.dumps(result,ensure_ascii=False),flush=True)


if __name__=="__main__":
    main()
