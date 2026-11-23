"""B133 full-board 1M winning-PAIR-gap and WW-episode-gap audit.

Read-only. Same seeded standard eight-deck shoe as validated full-board audit.
Three different measures to avoid conflating terms:
1) consecutive overlapping WW pair completions: WWW counts two WW.
2) distinct run episodes of >=2 consecutive *placed* winning bets:
   WWW counts one distinct episode. A loss between two episodes is required.
3) skipped B/P hands BETWEEN the two winning placed bets in one WW pair.

For gaps between confirmed completed pair events we count strictly
intervening effective B/P hands and separately intervening placed bets.
Ties are excluded. Non-signal B/P hands do NOT reset placed-bet win streak.
"""
import json
import random
import sys
from collections import Counter
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
sys.path.insert(0,str(Path(__file__).resolve().parent))
from all_board_three_133 import NAME, signal
from four_entry_120 import FourEntryTracker
from audit_133_fullboard_loss_winpair_1m import (
    SEED, TOTAL_BP_HANDS, FOUR_STAKES, fresh_shoe, draw_baccarat, pct
)

def histogram_bands(h):
    bounds=((0,0,"0"),(1,3,"1～3"),(4,6,"4～6"),(7,9,"7～9"),
            (10,19,"10～19"),(20,29,"20～29"),(30,49,"30～49"),
            (50,99,"50～99"),(100,100000,"100及以上"))
    return {label:{"count":sum(v for k,v in h.items() if lo<=k<=hi),
                   "percent":pct(sum(v for k,v in h.items() if lo<=k<=hi),
                                 sum(h.values()))}
            for lo,hi,label in bounds}

def thresholds(h):
    return {str(t):sum(v for k,v in h.items() if k>=t)
            for t in (1,2,3,5,10,15,20,30,40,50,60,80,100)}

def ranked(h):
    arr=[]
    for k,v in sorted(h.items()):
        arr.extend([k]*v)
    if not arr:return {}
    n=len(arr)
    return {"mean":round(sum(k*v for k,v in h.items())/n,3),
            "median":arr[(n-1)//2],
            "p90":arr[(int(n*0.90)-1)],
            "p95":arr[(int(n*0.95)-1)],
            "p99":arr[(int(n*0.99)-1)],
            "max":arr[-1]}

def simulate():
    rng=random.Random(SEED)
    shoe=[]
    tracker=FourEntryTracker(FOUR_STAKES)
    last3=""
    bp=0; ties=0; bets=0; wins=0; max_loss=0; current_loss=0
    prev_won=False; prev_bet_bp=None
    win_run_length=0
    ww_pairs=0; episodes=0
    last_pair_bp=last_pair_bet=None
    last_episode_bp=last_episode_bet=None
    first_pair_bp=first_pair_bet=None
    first_episode_bp=first_episode_bet=None
    pair_gap_bp=Counter(); pair_gap_bets=Counter()
    episode_gap_bp=Counter(); episode_gap_bets=Counter()
    within_pair_skipped_bp=Counter()
    max_pair_bp={"gap":-1}; max_pair_bets={"gap":-1}
    max_episode_bp={"gap":-1}; max_episode_bets={"gap":-1}
    max_inside_pair={"gap":-1}
    pairs_100k=[]
    for_hands=100000
    while bp<TOTAL_BP_HANDS:
        if len(shoe)<=52:
            shoe=fresh_shoe(rng)
        result=draw_baccarat(shoe)
        if result=="T":
            ties+=1
            if bp<30000:
                old=tracker.preview()
                assert tracker.consume("T",0,bet_source="")==old
            continue
        bp+=1
        pattern=signal(last3)
        if bp<=30000:
            assert tracker.preview()["full_board_pattern"]==pattern,(bp,"tracker mismatch")
        if pattern:
            bets+=1
            won=result=="B"
            if won:
                wins+=1
                current_loss=0
                if prev_won:
                    ww_pairs+=1
                    # The two W's in the WW event are consecutive ACTUAL BETS,
                    # but may have 0+ unbet B/P hands between them.
                    skipped=bp-prev_bet_bp-1
                    within_pair_skipped_bp[skipped]+=1
                    if skipped>max_inside_pair["gap"]:
                        max_inside_pair={"gap":skipped,
                            "first_win_bp_hand":prev_bet_bp,"second_win_bp_hand":bp,
                            "pair_completion_bet_index":bets}
                    if first_pair_bp is None:
                        first_pair_bp=bp;first_pair_bet=bets
                    if last_pair_bp is not None:
                        g_bp=bp-last_pair_bp-1
                        g_bet=bets-last_pair_bet-1
                        pair_gap_bp[g_bp]+=1
                        pair_gap_bets[g_bet]+=1
                        if g_bp>max_pair_bp["gap"]:
                            max_pair_bp={"gap":g_bp,"earlier_pair_completion_bp_hand":last_pair_bp,
                                         "later_pair_completion_bp_hand":bp,
                                         "earlier_pair_completion_bet_index":last_pair_bet,
                                         "later_pair_completion_bet_index":bets,
                                         "intervening_placed_bets":g_bet}
                        if g_bet>max_pair_bets["gap"]:
                            max_pair_bets={"gap":g_bet,
                                          "earlier_pair_completion_bet_index":last_pair_bet,
                                          "later_pair_completion_bet_index":bets,
                                          "intervening_bp_hands":g_bp}
                    last_pair_bp=bp;last_pair_bet=bets
                    if win_run_length==1:
                        # Only the FIRST WW of a consecutive-winning episode.
                        # WWW and longer must NOT count as new independent episodes.
                        episodes+=1
                        if first_episode_bp is None:
                            first_episode_bp=bp;first_episode_bet=bets
                        if last_episode_bp is not None:
                            eg_bp=bp-last_episode_bp-1
                            eg_bet=bets-last_episode_bet-1
                            episode_gap_bp[eg_bp]+=1
                            episode_gap_bets[eg_bet]+=1
                            if eg_bp>max_episode_bp["gap"]:
                                max_episode_bp={"gap":eg_bp,
                                                "earlier_episode_second_win_bp_hand":last_episode_bp,
                                                "later_episode_second_win_bp_hand":bp,
                                                "intervening_placed_bets":eg_bet}
                            if eg_bet>max_episode_bets["gap"]:
                                max_episode_bets={"gap":eg_bet,
                                                  "earlier_episode_second_win_bet_index":last_episode_bet,
                                                  "later_episode_second_win_bet_index":bets,
                                                  "intervening_bp_hands":eg_bp}
                        last_episode_bp=bp;last_episode_bet=bets
                win_run_length+=1
            else:
                current_loss+=1
                max_loss=max(max_loss,current_loss)
                win_run_length=0
            prev_won=won
            prev_bet_bp=bp
        last3=(last3+result)[-3:]
        if bp<=30000:
            tracker.consume(result,0,bet_source="")
            assert tracker.count==bp
        if bp in (10000,30000):
            assert (bets,wins,ties)==(
                (7435,3767,1007) if bp==10000 else (22254,11321,3131)
            ),(bp,bets,wins,ties)
        if bp%100000==0:
            pairs_100k.append({"effective_bp_hands":bp,
                               "cumulative_ww_pairs":ww_pairs,
                               "cumulative_independent_ww_episodes":episodes,
                               "cumulative_bets":bets})
            print("B133_DOUBLEWIN_GAP_100K "+json.dumps(pairs_100k[-1]),flush=True)
    assert (bp,ties,bets,wins,max_loss)==(1000000,104992,742880,376862,20)
    assert ww_pairs==190976,(ww_pairs,190976)
    assert episodes==94116,(episodes,94116)
    assert sum(pair_gap_bp.values())==sum(pair_gap_bets.values())==ww_pairs-1
    assert sum(episode_gap_bp.values())==sum(episode_gap_bets.values())==episodes-1
    assert sum(within_pair_skipped_bp.values())==ww_pairs
    assert max_episode_bp["gap"]>=max_pair_bp["gap"]
    assert max_episode_bets["gap"]>=max_pair_bets["gap"]
    assert first_pair_bp is not None and last_pair_bp is not None
    assert first_episode_bp is not None and last_episode_bp is not None
    report={
        "status":"passed",
        "edition":"只打庄81858-133",
        "mode":NAME,
        "valid_bp_hands":bp,
        "ties_excluded":ties,
        "placed_bets":bets,"wins":wins,
        "win_rate_pct":pct(wins,bets),
        "win_after_win_pct":50.6754,
        "winning_pair_events_overlapping_WWW_counts_two":ww_pairs,
        "separate_two_or_more_win_episodes_WWW_counts_one":episodes,
        "pair_gaps_between_consecutive_WW_completions":{
            "count":ww_pairs-1,
            "units":"strictly intervening hands between WW pair-completion events",
            "actual_betting_hands":{
                "statistics":ranked(pair_gap_bets),
                "bands":histogram_bands(pair_gap_bets),
                "reached_at_least":thresholds(pair_gap_bets),
                "maximum_case":max_pair_bets,
            },
            "all_settled_BP_hands":{
                "statistics":ranked(pair_gap_bp),
                "bands":histogram_bands(pair_gap_bp),
                "reached_at_least":thresholds(pair_gap_bp),
                "maximum_case":max_pair_bp,
            },
            "first_WW_pair_completed_at_BP_hand":first_pair_bp,
            "first_WW_pair_completed_at_actual_bet_index":first_pair_bet,
            "last_WW_pair_completed_at_BP_hand":last_pair_bp,
            "last_WW_pair_completed_at_actual_bet_index":last_pair_bet,
            "pre_first_pair_non_WW_effective_hands":first_pair_bp-1,
            "post_last_pair_non_WW_effective_hands":bp-last_pair_bp,
            "pre_first_pair_non_WW_bets":first_pair_bet-1,
            "post_last_pair_non_WW_bets":bets-last_pair_bet,
        },
        "independent_WW_episodes_gap": {
            "count":episodes-1,
            "units":"first pair completion of each consecutive-win run, not overlap WWW",
            "actual_betting_hands":{
                "statistics":ranked(episode_gap_bets),
                "bands":histogram_bands(episode_gap_bets),
                "reached_at_least":thresholds(episode_gap_bets),
                "maximum_case":max_episode_bets,
            },
            "all_settled_BP_hands":{
                "statistics":ranked(episode_gap_bp),
                "bands":histogram_bands(episode_gap_bp),
                "reached_at_least":thresholds(episode_gap_bp),
                "maximum_case":max_episode_bp,
            },
        },
        "skipped_BP_hands_within_two_consecutive_winning_actual_bets":{
            "pairs":ww_pairs,
            "statistics":ranked(within_pair_skipped_bp),
            "bands":histogram_bands(within_pair_skipped_bp),
            "reached_at_least":thresholds(within_pair_skipped_bp),
            "maximum_case":max_inside_pair,
            "note":"Two consecutive placed winning bets can span multiple natural B/P hands if no six-formula signal in between. Zero means physically adjacent B/P hands."
        },
        "checks_at_each_100k":pairs_100k,
        "validated_10k_30k_prefix_and_1M_WW_published_counts":True,
        "note":"Within-pair skipped hands vs BETWEEN occurrences of WW are different statistics. 1M effective non-tie hands, same seed/shoes. Never guarantees subsequent timing. No production or real-money writes."
    }
    print("B133_DOUBLEWIN_GAP_1M_RESULT "+json.dumps(report,ensure_ascii=False,sort_keys=True),flush=True)

if __name__=="__main__":simulate()
