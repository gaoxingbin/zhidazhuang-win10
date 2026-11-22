"""Read-only, same-shoe B133 eight-entry 10k/30k overlap, redundancy audit.

- Exact production B133 recognizers, 8-deck baccarat, banker commission.
- 10,000 hands is the first 10,000 of the 30,000 effective B/P hands.
- Every one of 8 modes emits a signal independently before current draw.
- Signals are counted separately; exactly one wager at most per B/P hand.
- Ties excluded; no random fixed-binary shortcut; no personal ledger writes.
"""
import json
import random
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
# The historical audit's cards/drawing algorithm is frozen; this script copies
# the same dealing rules to keep the audit self-contained on the B133 branch.
from four_entry_120 import FourEntryTracker
from all_board_three_133 import NAME as FULL, signal as signal_full
from eight_entry_133 import EIGHT_NAMES, choose_eight_entry
from seven_entry_132 import SEVEN_NAMES, choose_seven_entry
from six_model_61 import PATTERNS

SEED = 81858132100  # matches frozen B132 1M run
FOUR_STAKES = ("40", "80", "160")
GRAPH_AMOUNTS = {"拍拍连": "200", "单拍连": "80", "闲转庄": "150"}
FULL_STAKE = "20"  # B133 default; only controls max-stake source selection
N = 30000

def new_shoe(rng):
    cards = ([0]*16 + [v for v in range(1,10) for _ in range(4)]) * 8
    assert len(cards)==416
    rng.shuffle(cards)
    return cards

def deal(cards):
    p1=cards.pop(); b1=cards.pop(); p2=cards.pop(); b2=cards.pop()
    p=(p1+p2)%10; b=(b1+b2)%10
    if p<8 and b<8:
        p3=None
        if p<=5:
            p3=cards.pop()
            p=(p+p3)%10
        if p3 is None:
            needs=b<=5
        else:
            needs=(b<=2 or (b==3 and p3!=8) or
                   (b==4 and 2<=p3<=7) or
                   (b==5 and 4<=p3<=7) or
                   (b==6 and 6<=p3<=7))
        if needs:
            b=(b+cards.pop())%10
    return "B" if b>p else "P" if p>b else "T"

class Counts:
    def __init__(self):
        self.hands=0; self.ties=0; self.banker=0
        self.mode=Counter(); self.mode_wins=Counter()
        self.only=Counter(); self.multi=Counter()
        self.pairs=Counter(); self.exact_combo=Counter()
        self.six_forms=Counter()
        self.selected=Counter(); self.selected_wins=Counter()
        self.any_hands=self.any_wins=self.old_any=self.old_any_wins=0
        self.double_hands=self.extra_signals=0
        self.full_old_three=self.full_with_other_old=self.full_only=0
        self.full_and_seven_without_old_three=0
        self.full_did_not_appear=0
        self.old_three_without_full=0
        self.full_wins=self.full_total=0
        self.graph_only_without_full=0

    def observe(self, signals, chosen, outcome, full_pattern):
        self.hands+=1
        success=outcome=="B"
        self.banker+=int(success)
        assert len(signals)==len(set(signals))
        assert set(signals).issubset(set(EIGHT_NAMES))
        count=len(signals); key=tuple(sorted(signals))
        self.multi[count]+=1
        if count>1:self.double_hands+=1
        if count>0:
            self.any_hands+=1
            self.any_wins+=int(success)
            self.extra_signals+=count-1
            self.exact_combo[key]+=1
        else:
            self.exact_combo[()]+=1
        if count==1:
            self.only[signals[0]]+=1
        for name in signals:
            self.mode[name]+=1
            self.mode_wins[name]+=int(success)
        for a,b in combinations(signals,2):
            self.pairs[tuple(sorted((a,b)))]+=1
        old=[n for n in signals if n!=FULL]
        if old:
            self.old_any+=1
            self.old_any_wins+=int(success)
        if FULL in signals:
            assert full_pattern in PATTERNS
            self.six_forms[full_pattern]+=1
            self.full_total+=1
            self.full_wins+=int(success)
            if "三珠路" in old:self.full_old_three+=1
            if old:self.full_with_other_old+=1
            else:self.full_only+=1
            if old and "三珠路" not in old:self.full_and_seven_without_old_three+=1
        else:self.full_did_not_appear+=1
        if "三珠路" in old and FULL not in signals:self.old_three_without_full+=1
        assert chosen is None or chosen["name"] in signals, (signals,chosen)
        if chosen:
            self.selected[chosen["name"]]+=1
            self.selected_wins[chosen["name"]]+=int(success)

    def summary(self):
        assert self.hands==sum(self.multi.values())
        assert self.any_hands+self.multi[0]==self.hands
        assert sum(self.mode.values())==sum(k*v for k,v in self.multi.items())
        assert self.extra_signals==sum(self.mode.values())-self.any_hands
        assert sum(self.selected.values())==self.any_hands
        assert self.old_any+self.full_only==self.any_hands
        assert self.full_total==self.full_with_other_old+self.full_only
        assert self.full_old_three==self.mode["三珠路"]  # exact subset of full
        assert self.old_three_without_full==0
        assert self.mode[FULL]==sum(self.six_forms.values())
        assert sum(self.only.values())==self.multi[1]
        assert self.double_hands==sum(self.multi[i] for i in range(2,9))
        return {
            "status":"passed",
            "effective_hands":self.hands,
            "physical_hands":self.hands+self.ties,
            "ties_excluded":self.ties,
            "banker_outcomes":self.banker,
            "eight_models":list(EIGHT_NAMES),
            "per_mode_triggers":{n:self.mode[n] for n in EIGHT_NAMES},
            "per_mode_wins":{n:self.mode_wins[n] for n in EIGHT_NAMES},
            "all_mode_signal_instances_including_duplicates":sum(self.mode.values()),
            "unique_bet_eligible_hands":self.any_hands,
            "no_signal_hands":self.multi[0],
            "hands_with_multiple_signals":self.double_hands,
            "duplicate_signal_instances_removed_by_max_one_per_hand":self.extra_signals,
            "number_of_signals_same_hand_histogram":{str(i):self.multi[i] for i in range(9)},
            "old_seven_any_signal_hands":self.old_any,
            "old_seven_any_signal_wins":self.old_any_wins,
            "full_board_triggers":self.full_total,
            "full_board_wins":self.full_wins,
            "full_board_six_formulas":{n:self.six_forms[n] for n in PATTERNS},
            "old_three_triggers_also_full":self.full_old_three,
            "old_three_not_full":self.old_three_without_full,
            "full_board_overlap_any_old_seven":self.full_with_other_old,
            "full_board_only_no_old_seven":self.full_only,
            "full_board_overlap_old_seven_but_not_old_three":self.full_and_seven_without_old_three,
            "mode_exclusive_only_those_signal":{n:self.only[n] for n in EIGHT_NAMES},
            "top_pairs":sorted([{"first":x[0],"second":x[1],"hands":v} for x,v in self.pairs.items()],key=lambda x:-x["hands"])[:20],
            "top_exact_mode_combinations":sorted([{"modes":list(x),"hands":v} for x,v in self.exact_combo.items() if len(x)>1], key=lambda x:-x["hands"])[:20],
            "winning_source_count_by_max_amount":{n:self.selected[n] for n in EIGHT_NAMES},
            "winning_source_bankers":{n:self.selected_wins[n] for n in EIGHT_NAMES},
            "selected_merged_bankers":sum(self.selected_wins.values()),
            "example_stake_configuration":{"four":list(FOUR_STAKES),"graph":GRAPH_AMOUNTS,"full":FULL_STAKE},
            "full_board_triggers_pcnt":round(100*self.full_total/self.hands,3),
            "full_only_incremental_pct_of_hands":round(100*self.full_only/self.hands,3),
            "duplicate_pct_of_trigger_instances":round(100*self.extra_signals/sum(self.mode.values()),3),
            "observations":"All 8 currently predict Banker; overlap is not conflicting direction. The old 三珠路 is a strict subset of 全盘三珠路, so deleting its *signal* loses no unique hand but might change stake selection and shared progression. No deployed code changes."
        }

def run():
    rng=random.Random(SEED)
    tracker=FourEntryTracker(FOUR_STAKES)
    totals=Counts(); first10=Counts()
    cards=[]; n=0
    while n<N:
        if len(cards)<=52:
            cards=new_shoe(rng)
        outcome=deal(cards)
        if outcome=="T":
            totals.ties+=1
            if n<10000:first10.ties+=1
            frozen=tracker.preview()
            assert tracker.consume("T",0)==frozen
            continue
        n+=1
        state=tracker.preview()
        signals=tuple(state["all_eight_models"])
        assert len(signals)==len(set(signals))
        assert len(signals)<=8
        assert set(signals).issubset(set(EIGHT_NAMES))
        assert state["full_board_pattern"]==signal_full(tracker.legacy.history_tail)
        if "三珠路" in signals:
            assert FULL in signals
        selected=choose_eight_entry(state,GRAPH_AMOUNTS,FULL_STAKE)
        old_selected=choose_seven_entry(state,GRAPH_AMOUNTS)
        assert selected is not None or not signals
        assert old_selected is not None or not state["all_models"]
        if selected:
            assert selected["name"] in signals
        totals.observe(signals,selected,outcome,state["full_board_pattern"])
        if n<=10000:
            first10.observe(signals,selected,outcome,state["full_board_pattern"])
        tracker.consume(outcome,selected["amount"] if selected else "0",
                        bet_source=selected["name"] if selected else "")
        assert tracker.count==n
        if n in (10000,30000):
            data=(first10 if n==10000 else totals).summary()
            print("EIGHT_OVERLAP_"+str(n)+"_RESULT "+json.dumps(data,ensure_ascii=False,sort_keys=True),flush=True)
    assert first10.hands==10000 and totals.hands==30000
    assert totals.full_total>=first10.full_total
    assert totals.old_any>=first10.old_any
    print("EIGHT_OVERLAP_AUDIT_PASS "+json.dumps({"10k":first10.hands,"30k":totals.hands},ensure_ascii=False))

if __name__=="__main__":run()
