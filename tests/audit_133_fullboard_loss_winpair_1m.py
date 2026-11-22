"""B133 READ-ONLY full-board three-bead 1M eight-deck Baccarat audit.

Tests the actual production 133 FullBoard.signal() on EVERY settled B/P
hand with the same seeded eight-deck baccarat shoe as the earlier 30k and
B132 1M audits, and the original FourEntryTracker state in 30k prefix.
This tests ONLY the eighth mode: the seven other signals do not alter
the selection. A signal means NEXT settled non-tie hand is a Banker bet.
Gaps with no signal do NOT reset consecutive placed-bet loss/win chains.
Never changes live ledgers, money or released code.
"""
import json
import random
import sys
from collections import Counter
from decimal import Decimal
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from all_board_three_133 import NAME, signal, SIX
from four_entry_120 import FourEntryTracker
from six_model_61 import PATTERNS

SEED = 81858132100
TOTAL_BP_HANDS = 1000000
FOUR_STAKES = ("40", "80", "160")
COMMISSION = Decimal("0.95")

def fresh_shoe(rng):
    shoe = ([0]*16 + [v for v in range(1,10) for _ in range(4)]) * 8
    assert len(shoe)==416
    rng.shuffle(shoe)
    return shoe

def draw_baccarat(cards):
    p1=cards.pop()
    b1=cards.pop()
    p2=cards.pop()
    b2=cards.pop()
    p=(p1+p2)%10
    b=(b1+b2)%10
    if p<8 and b<8:
        p3=None
        if p<=5:
            p3=cards.pop()
            p=(p+p3)%10
        if p3 is None:
            banker_draws=b<=5
        else:
            banker_draws=(b<=2 or (b==3 and p3!=8) or
                          (b==4 and 2<=p3<=7) or
                          (b==5 and 4<=p3<=7) or
                          (b==6 and 6<=p3<=7))
        if banker_draws:
            b=(b+cards.pop())%10
    return "B" if b>p else "P" if p>b else "T"

def pct(n,d):
    return round(100*n/d,4) if d else None

def snapshot(hands,bets,wins):
    return {"bp_hands":hands,"full_board_bets":bets,"wins":wins,
            "losses":bets-wins,"win_rate_pct":pct(wins,bets)}

def simulate():
    assert set(PATTERNS)==SIX and len(SIX)==6
    rng=random.Random(SEED)
    cards=[]
    history=""
    original_tracker=FourEntryTracker(FOUR_STAKES)
    hands=0
    physical=0
    ties=0
    banker_outcomes=0
    checks=0
    wins=0
    losses=0
    pattern_bets=Counter()
    pattern_wins=Counter()
    max_losses=0
    max_wins=0
    loss_streak=0
    win_streak=0
    completed_losses=Counter()
    completed_wins=Counter()
    previous_bet_won=None
    wins_after_win=0
    prior_win_followed_by_bet=0
    loss_after_win=0
    wins_after_loss=0
    prior_loss_followed_by_bet=0
    ended_win_runs=0
    segment_bets=segment_wins=0
    checkpoints=[]
    while hands<TOTAL_BP_HANDS:
        if len(cards)<=52:
            cards=fresh_shoe(rng)
        result=draw_baccarat(cards)
        physical+=1
        if result=="T":
            ties+=1
            if hands<30000:
                # Tie does not change the rolling B/P state.
                before=original_tracker.preview()
                assert original_tracker.consume("T",0,bet_source="")==before
            continue
        hands+=1
        banker=result=="B"
        banker_outcomes+=int(banker)
        predicted=signal(history)
        checks+=1
        if hands<=30000:
            assert original_tracker.preview()["full_board_pattern"]==predicted,(hands,"state mismatch")
        if predicted:
            pattern_bets[predicted]+=1
            segment_bets+=1
            if banker:
                pattern_wins[predicted]+=1
                segment_wins+=1
                wins+=1
            else:
                losses+=1
            if previous_bet_won is True:
                prior_win_followed_by_bet+=1
                if banker:wins_after_win+=1
                else:loss_after_win+=1
            elif previous_bet_won is False:
                prior_loss_followed_by_bet+=1
                if banker:wins_after_loss+=1
            if banker:
                if loss_streak:
                    completed_losses[loss_streak]+=1
                    loss_streak=0
                win_streak+=1
                max_wins=max(max_wins,win_streak)
            else:
                if win_streak:
                    completed_wins[win_streak]+=1
                    win_streak=0
                loss_streak+=1
                max_losses=max(max_losses,loss_streak)
            previous_bet_won=banker
        history=(history+result)[-3:]
        if hands<=30000:
            original_tracker.consume(result,0,bet_source="")
            assert original_tracker.count==hands
        if hands in (10000,30000):
            assert (sum(pattern_bets.values()),sum(pattern_wins.values()),ties)==(
                (7435,3767,1007) if hands==10000 else (22254,11321,3131)
            ),("published prior B133 10k/30k prefix did not match",hands,
                sum(pattern_bets.values()),sum(pattern_wins.values()),ties)
            assert sum(pattern_bets.values())<=hands
            print("B133_FULLBOARD_PREFIX "+json.dumps(
                snapshot(hands,sum(pattern_bets.values()),sum(pattern_wins.values())),
                ensure_ascii=False),flush=True)
        if hands%100000==0:
            checkpoints.append({
                **snapshot(hands,segment_bets,segment_wins),
                "interval":hands//100000,
                "max_loss_to_date":max_losses,
                "max_win_to_date":max_wins
            })
            print("B133_FULLBOARD_CHECKPOINT "+json.dumps(checkpoints[-1],ensure_ascii=False),flush=True)
            segment_bets=segment_wins=0

    bets=sum(pattern_bets.values())
    assert wins==sum(pattern_wins.values())
    assert wins+losses==bets
    assert sum(k*v for k,v in completed_losses.items())+loss_streak==losses
    assert sum(k*v for k,v in completed_wins.items())+win_streak==wins
    assert prior_win_followed_by_bet+int(previous_bet_won is True)==wins
    assert prior_loss_followed_by_bet+int(previous_bet_won is False)==losses
    assert wins_after_win+loss_after_win==prior_win_followed_by_bet
    assert wins_after_loss==sum(completed_losses.values())
    assert wins_after_win==sum(max(0,k-1)*v for k,v in completed_wins.items())+max(0,win_streak-1)
    assert hands==1000000 and banker_outcomes==507339 and ties==104992
    assert len(checkpoints)==10
    assert sum(s["full_board_bets"] for s in checkpoints)==bets
    assert sum(s["wins"] for s in checkpoints)==wins

    def group(hist,lo,hi):
        return sum(v for n,v in hist.items() if lo<=n<=hi)

    lose_runs=sum(completed_losses.values())
    win_runs=sum(completed_wins.values())
    lose_hist={str(k):completed_losses[k] for k in range(1,max_losses+1)}
    win_hist={str(k):completed_wins[k] for k in range(1,max_wins+1)}
    report={
        "status":"passed",
        "edition":"只打庄81858-133",
        "mode":NAME,
        "shoe":"Eight-deck Baccarat; standard third-card rules, cut shoe when 52 cards remain",
        "seed":SEED,
        "effective_bp_hands":hands,
        "ties_excluded":ties,
        "physical_hands":physical,
        "rolling_pattern_checks":checks,
        "eligible_bets":bets,
        "wins":wins,
        "losses":losses,
        "win_rate_pct":pct(wins,bets),
        "banker_base_wins":banker_outcomes,
        "banker_base_rate_pct":pct(banker_outcomes,hands),
        "fixed_one_unit_bank_commission_roi_pct":round(float(
            (Decimal(wins)*COMMISSION-Decimal(losses))*100/Decimal(bets)),4),
        "six_patterns":{p:{"bets":pattern_bets[p],"wins":pattern_wins[p],
                           "win_rate_pct":pct(pattern_wins[p],pattern_bets[p])} for p in PATTERNS},
        "maximum_consecutive_losing_actual_bets":max_losses,
        "completed_loss_streaks_then_won":lose_runs,
        "unfinished_trailing_loss_streak":loss_streak,
        "loss_streak_histogram":lose_hist,
        "loss_streak_groups":{
            label:{"count":group(completed_losses,lo,hi),
                   "pct_of_completed_loss_runs":pct(group(completed_losses,lo,hi),lose_runs)}
            for label,lo,hi in (
                ("1–3",1,3),("4–6",4,6),("7–9",7,9),("10–14",10,14),
                ("15–19",15,19),("20+",20,10000))
        },
        "loss_streaks_reaching_at_least":{
            str(thresh):sum(v for n,v in completed_losses.items() if n>=thresh)
                        +int(loss_streak>=thresh)
            for thresh in (2,3,4,5,6,7,8,9,10,12,15,20,25,30)
        },
        "maximum_consecutive_winning_actual_bets":max_wins,
        "completed_win_streaks_then_lost":win_runs,
        "unfinished_trailing_win_streak":win_streak,
        "win_streak_histogram":win_hist,
        "exactly_two_wins_then_a_loss":completed_wins[2],
        "completed_win_streaks_reaching_at_least_two":{
            "count":sum(v for k,v in completed_wins.items() if k>=2),
            "percent":pct(sum(v for k,v in completed_wins.items() if k>=2),win_runs)
        },
        "P_next_bet_wins_given_previous_bet_won":{
            "next_bet_after_winning_bet_samples":prior_win_followed_by_bet,
            "next_bet_also_win":wins_after_win,
            "next_bet_loss":loss_after_win,
            "conditional_win_pct":pct(wins_after_win,prior_win_followed_by_bet),
            "basis":"Among actual full-board bets, excluding non-bet K-lines, next executed bet after a won bet (may not be next physical hand)"
        },
        "P_next_bet_wins_given_previous_bet_lost":{
            "next_bet_after_losing_bet_samples":prior_loss_followed_by_bet,
            "next_bet_win":wins_after_loss,
            "conditional_win_pct":pct(wins_after_loss,prior_loss_followed_by_bet)
        },
        "two_adjacent_win_pairs_overlapping":wins_after_win,
        "checkpoint_every_100k_bp_hands":checkpoints,
        "verified_prior_10k_30k_prefixes":True,
        "notes":"A finished loss run of n counts when a later win closes it. A win pair WW counts per adjacent executed bets; WWW contains two overlapping pairs. Ties and no-signal hands cannot interrupt a bet streak. Sample estimates are not guaranteed future probabilities. Staking ROI assumes one-unit flat Banker bets and 5% commission. No production code or real funds touched."
    }
    print("B133_FULLBOARD_1M_RESULT "+json.dumps(report,ensure_ascii=False,sort_keys=True),flush=True)


if __name__=="__main__":
    simulate()
