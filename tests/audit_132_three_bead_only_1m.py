"""Read-only 1,000,000-effective-hand 三珠路-only audit for 81858-B-132.

Uses the exact Baccarat cards/shuffling/dealing from the verified B132 1M
simulation, exact FourEntryTracker signal logic, and same random seed.
Seven-model max selection DOES NOT affect this isolated 三珠路 analysis.
All hypothetical bets are scored on the NEXT hand without lookahead.
Gaps with no 三珠路 signal and ties neither count as wins/losses nor reset a
consecutive-loss chain. No file/ledger/data writes.
"""
import json
import random
import sys
from collections import Counter
from decimal import Decimal
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from four_entry_120 import FourEntryTracker
from audit_132_seven_winrate_1m import (
    fresh_shoe, draw_baccarat, SEED, VALID_HANDS, COMMISSION,
)

MODEL="三珠路"
STAKE_STEPS=("40","80","160")
assert VALID_HANDS==1_000_000


def pct(n,den):
    return round(n*100/den,4) if den else None


def check():
    rng=random.Random(SEED)
    tracker=FourEntryTracker(STAKE_STEPS)
    cards=[]
    shoes=ties=hands=banker_outcomes=0
    bets=wins=losses=0
    current_losses=max_losses=0
    recovered=Counter()
    wins_without_prior_loss=0
    per_100k=[]
    block_bets=block_wins=0
    full_loss_segments=0
    while hands<VALID_HANDS:
        if len(cards)<=52:
            cards=fresh_shoe(rng)
            shoes+=1
        outcome=draw_baccarat(cards)
        if outcome=="T":
            ties+=1
            continue
        hands+=1
        banker_outcomes+=outcome=="B"
        preview=tracker.preview()
        active=MODEL in preview["models"]
        # This reflects a standalone 三珠路-only betting stream:
        # all other model signals are ignored, never change the stake tier.
        if active:
            bets+=1
            block_bets+=1
            if outcome=="B":
                wins+=1
                block_wins+=1
                if current_losses:
                    recovered[current_losses]+=1
                    full_loss_segments+=1
                else:
                    wins_without_prior_loss+=1
                current_losses=0
            else:
                losses+=1
                current_losses+=1
                max_losses=max(max_losses,current_losses)
            tracker.consume(outcome, preview["stake"],bet_source=MODEL)
        else:
            tracker.consume(outcome,0,bet_source="")
        assert tracker.count==hands,("incorrect K-line counter",hands,tracker.count)
        if hands % 100_000==0:
            per_100k.append({
                "group":hands//100_000,
                "hands":100_000,
                "bets":block_bets,
                "wins":block_wins,
                "losses":block_bets-block_wins,
                "win_rate_pct":pct(block_wins,block_bets)
            })
            if hands==100_000:
                assert (bets,wins,losses,max_losses)==(20_198,10_297,9_901,12),(
                    "first 100k mismatch",bets,wins,losses,max_losses)
                assert (ties,banker_outcomes)==(10_541,50_747),(
                    "first 100k cards mismatch",ties,banker_outcomes)
            print("THREE_BEAD_CHECKPOINT",json.dumps(per_100k[-1],ensure_ascii=False),flush=True)
            block_bets=block_wins=0

    # Cross-check against prior 1M seven-style run, which counted each
    # independent 三珠路 signal regardless of overlapping models.
    assert (bets,wins,losses,max_losses)==(202_016,102_521,99_495,22),(
        "1M 三珠路 mismatch",bets,wins,losses,max_losses)
    assert (banker_outcomes,ties)==(507_339,104_992),(
        "identical million-card shoe sequence not reproduced",banker_outcomes,ties)
    assert wins+losses==bets
    assert wins_without_prior_loss+sum(recovered.values())==wins
    assert sum(k*cnt for k,cnt in recovered.items())+current_losses==losses
    assert max(list(recovered)+[current_losses])==max_losses
    assert sum(b["bets"] for b in per_100k)==bets
    assert sum(b["wins"] for b in per_100k)==wins
    assert len(per_100k)==10
    recovered_count=sum(recovered.values())
    buckets=(("1–3",1,3),("4–6",4,6),("7–9",7,9),
             ("10–14",10,14),("15–19",15,19),("20+",20,None))
    grouped={}
    for label,start,end in buckets:
        count=sum(v for length,v in recovered.items()
                  if length>=start and (end is None or length<=end))
        grouped[label]={
            "count":count,
            "pct_among_recovered_streaks":pct(count,recovered_count)
        }
    thresholds={}
    for threshold in (2,3,4,5,6,7,8,9,10,12,15,18,20,22,25):
        thresholds[str(threshold)]=(
            sum(v for length,v in recovered.items() if length>=threshold)
            +int(current_losses>=threshold)
        )

    # Independent flat-stake expected return per one unit wager, not claiming
    # performance for manual or progressive stake amounts.
    one_unit_net=Decimal(wins)*COMMISSION-Decimal(losses)
    result={
        "status":"passed",
        "edition":"只打庄81858-132",
        "model":MODEL,
        "simulated_effective_bp_hands":hands,
        "physical_games_including_ties":hands+ties,
        "ties_excluded":ties,
        "shoe_count":shoes,
        "seed":SEED,
        "only_three_bead_bets":bets,
        "wins":wins,
        "losses":losses,
        "win_rate_pct":pct(wins,bets),
        "flat_one_unit_roi_pct":round(float(one_unit_net/Decimal(bets)*100),4),
        "maximum_consecutive_losses":max_losses,
        "maximum_recovered_loss_run":max(recovered,default=0),
        "unrecovered_tail_losses":current_losses,
        "wins_without_previous_loss":wins_without_prior_loss,
        "recovered_loss_run_count":recovered_count,
        "recovery_histogram":{str(i):recovered[i]
            for i in range(1,max_losses+1)},
        "recovery_bands":grouped,
        "loss_runs_at_least":thresholds,
        "per_100k_hands":per_100k,
        "method":"Excludes ties. Bet only when 三珠路 signals on previous completed B/P hand; every bet predicts Banker; no betting for other six models; nonbetting hands do not reset a losing streak. Each winning bet closes the previous losing run.",
        "historical_matches":"Confirmed 100k prefix and 1M independent 三珠路 hit/win totals of the earlier seven-style audit."
    }
    print("THREE_BEAD_1M_RESULT "+json.dumps(result,ensure_ascii=False,sort_keys=True),flush=True)
    return result


if __name__=="__main__":
    check()
