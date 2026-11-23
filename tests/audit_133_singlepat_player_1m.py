"""READ-ONLY B133 1M effective B/P hands: 单拍连 ONLY, next hand BET PLAYER.

Uses B133 exact production FourEntryTracker and PatternModelTracker signal,
unchanged graph recognizing rules. All other seven triggers are ignored.
P pays 1:1; losses to Banker -1; ties are pushes and do not make B/P bars.
No real ledger writes. Seeded standard eight-deck Baccarat shoe, no lookahead.
"""
import json
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from four_entry_120 import FourEntryTracker
from pattern_entry_121 import NAMES

SEED=81858132100
TOTAL=1000000
SIDE="P"
SOURCE="单拍连"
STAKES=("40","80","160")

def shoe8(rng):
    cards=([0]*16+[i for i in range(1,10) for _ in range(4)])*8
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
            b_draw=b<=5
        else:
            b_draw=(b<=2 or (b==3 and p3!=8) or
                    (b==4 and 2<=p3<=7) or
                    (b==5 and 4<=p3<=7) or
                    (b==6 and 6<=p3<=7))
        if b_draw:
            b=(b+cards.pop())%10
    return "B" if b>p else "P" if p>b else "T"

def rate(a,b):
    return round(a*100/b,4) if b else None

def main():
    assert SOURCE in NAMES
    rng=random.Random(SEED)
    tracker=FourEntryTracker(STAKES)
    cards=[]
    hands=ties=bankers=0
    bets=wins=losses=0
    max_loss=max_win=0
    loss_run=win_run=0
    loss_runs=Counter()
    win_runs=Counter()
    prev_won=None
    win_after_win=win_following_win_n=0
    next_wins_after_loss=loss_followed_n=0
    segment_bets=segment_wins=0
    segments=[]
    while hands<TOTAL:
        if len(cards)<=52:
            cards=shoe8(rng)
        result=deal(cards)
        if result=="T":
            ties+=1
            if hands<30000:
                state=tracker.preview()
                assert tracker.consume("T",0,bet_source="")==state
            continue
        hands+=1
        bankers+=int(result=="B")
        # All signals arise BEFORE the outcome of the current new hand.
        state=tracker.preview()
        active=tuple(state["graph_models"])
        assert len(active)==len(set(active))
        assert set(active).issubset(set(NAMES))
        # Only 单拍连 is scored, even if other B133 signals trigger.
        if SOURCE in active:
            bets+=1
            segment_bets+=1
            won=result==SIDE
            if prev_won is True:
                win_following_win_n+=1
                win_after_win+=int(won)
            elif prev_won is False:
                loss_followed_n+=1
                next_wins_after_loss+=int(won)
            if won:
                wins+=1
                segment_wins+=1
                if loss_run:
                    loss_runs[loss_run]+=1
                    loss_run=0
                win_run+=1
                max_win=max(max_win,win_run)
            else:
                losses+=1
                if win_run:
                    win_runs[win_run]+=1
                    win_run=0
                loss_run+=1
                max_loss=max(max_loss,loss_run)
            prev_won=won
        # Calling tracker.consume with zero bet never alters the original
        # four-model wager tiers; graph recognizer remains exact production.
        tracker.consume(result,0,bet_source="")
        assert tracker.count==hands
        if hands in (10000,30000):
            expected={10000:(224,1007),30000:(687,3131)}[hands]
            assert (bets,ties)==expected,(hands,bets,ties,expected)
            print("B133_SINGLEPAT_P_PREFIX "+json.dumps(
                {"bp_hands":hands,"triggers":bets,"player_wins":wins,
                 "player_losses":losses,"win_rate_pct":rate(wins,bets),
                 "ties_excluded":ties},ensure_ascii=False),flush=True)
        if hands%100000==0:
            segments.append({"segment":hands//100000,"bp_hands":100000,
                             "triggers":segment_bets,"player_wins":segment_wins,
                             "player_win_rate_pct":rate(segment_wins,segment_bets)})
            print("B133_SINGLEPAT_P_CHECKPOINT "+json.dumps(segments[-1],ensure_ascii=False),flush=True)
            segment_bets=segment_wins=0
    assert hands==TOTAL
    assert ties==104992 and bankers==507339,(ties,bankers)
    assert bets==wins+losses
    assert sum(s["triggers"] for s in segments)==bets
    assert sum(s["player_wins"] for s in segments)==wins
    assert sum(k*v for k,v in loss_runs.items())+loss_run==losses
    assert sum(k*v for k,v in win_runs.items())+win_run==wins
    assert win_following_win_n+int(prev_won is True)==wins
    assert loss_followed_n+int(prev_won is False)==losses
    result={
        "status":"passed",
        "edition":"只打庄81858-133",
        "source_mode":SOURCE,
        "hypothetical_bet_side":"闲(P)",
        "source_signal_unchanged":"Exact B133 单拍连 graph_models; previous history only, next effective B/P hand",
        "seed":SEED,
        "effective_bp_hands":hands,
        "excluded_ties":ties,
        "physical_hands":hands+ties,
        "full_shoe_player_outcomes":hands-bankers,
        "full_shoe_banker_outcomes":bankers,
        "bet_count":bets,
        "player_bet_wins":wins,
        "player_bet_losses":losses,
        "player_bet_win_rate_pct":rate(wins,bets),
        "player_vs_banker_complement_pct":rate(losses,bets),
        "flat_one_unit_player_net":wins-losses,
        "flat_one_unit_player_roi_pct":rate(wins-losses,bets),
        "maximum_consecutive_losing_actual_bets":max_loss,
        "maximum_consecutive_winning_actual_bets":max_win,
        "completed_loss_runs":{
            "histogram":{str(k):loss_runs[k] for k in range(1,max_loss+1)},
            "groups":{str(th):sum(v for k,v in loss_runs.items() if k>=th)+int(loss_run>=th)
                      for th in (2,3,4,5,6,8,10,12,15,20)},
            "unfinished_trailing_losses":loss_run,
        },
        "completed_win_runs":{
            "histogram":{str(k):win_runs[k] for k in range(1,max_win+1)},
            "unfinished_trailing_wins":win_run,
        },
        "next_actual_bet_player_wins_after_player_win":{
            "samples":win_following_win_n,"wins":win_after_win,
            "win_rate_pct":rate(win_after_win,win_following_win_n)},
        "next_actual_bet_player_wins_after_player_loss":{
            "samples":loss_followed_n,"wins":next_wins_after_loss,
            "win_rate_pct":rate(next_wins_after_loss,loss_followed_n)},
        "per_100k_effective_hands":segments,
        "notes":"Ties excluded. A non-signal B/P hand leaves placed-bet winning/losing streak unchanged. Only player-on-single-pat is counted, NOT combined 8-mode source arbitration. 1:1 player payout. Empirical sample does not guarantee future gains. No existing software changed."
    }
    print("B133_SINGLEPAT_PLAYER_1M_RESULT "+json.dumps(result,ensure_ascii=False,sort_keys=True),flush=True)

if __name__=="__main__":main()
