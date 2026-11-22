"""B132 read-only identical-shoe 1M A/B, standalone 3-bead vs unified seven.

Use frozen original B132 recognizers. Compare:
- pure 三珠路 stream vs all seven (single largest configured stake);
- loss-run distributions and next-bet win rate after exactly 3/4 losing bets;
- whether added modes win between a pure three-bead loss and its next win.

Outcome is drawn after signals (no lookahead). Ties create no new B/P bar.
Skipped hands do NOT count as wins nor reset any consecutive-loss streak.
No data/profile/ledger files are touched.
"""
import json
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from four_entry_120 import FourEntryTracker
from seven_entry_132 import choose_seven_entry
from audit_132_seven_winrate_1m import (
    fresh_shoe, draw_baccarat, SEED, VALID_HANDS, FOUR_EXAMPLE, GRAPH_EXAMPLE
)

class Stream:
    def __init__(self):
        self.bets=self.wins=self.losses=self.cur=self.max_loss=0
        self.closed=Counter()
        self.wins_without_prior_loss=0
        self.exact_probe={3:[0,0],4:[0,0],5:[0,0],6:[0,0]}
        self.atleast_probe={3:[0,0],4:[0,0],5:[0,0]}
        self.milestones=Counter()

    def bet(self,banker_won):
        current=self.cur
        if current in self.exact_probe:
            self.exact_probe[current][0]+=1
            self.exact_probe[current][1]+=int(banker_won)
        for n in self.atleast_probe:
            if current>=n:
                self.atleast_probe[n][0]+=1
                self.atleast_probe[n][1]+=int(banker_won)
        self.bets+=1
        if banker_won:
            self.wins+=1
            if self.cur:
                self.closed[self.cur]+=1
            else:
                self.wins_without_prior_loss+=1
            self.cur=0
        else:
            self.losses+=1
            self.cur+=1
            self.max_loss=max(self.cur,self.max_loss)
            if self.cur in (3,4,5,6,7,8,10,12,15,20,22,24):
                self.milestones[self.cur]+=1

    def summary(self):
        runs=sum(self.closed.values())
        d={
            "bets":self.bets, "wins":self.wins, "losses":self.losses,
            "win_rate_pct":round(self.wins/self.bets*100,4),
            "maximum_consecutive_losses":self.max_loss,
            "loss_runs_ended_by_win":runs,
            "loss_run_histogram":{str(k):self.closed[k] for k in sorted(self.closed)},
            "loss_run_bands":{},
            "next_actual_bet_after_exactly_k_losses":{
                str(k):{"observations":v[0],"wins":v[1],
                        "win_rate_pct":round(100*v[1]/v[0],4) if v[0] else None}
                for k,v in self.exact_probe.items()},
            "next_actual_bet_after_at_least_k_losses":{
                str(k):{"observations":v[0],"wins":v[1],
                        "win_rate_pct":round(100*v[1]/v[0],4) if v[0] else None}
                for k,v in self.atleast_probe.items()},
            "streaks_reaching_k":{str(k):v for k,v in sorted(self.milestones.items())},
            "trailing_loss_count":self.cur,
        }
        for name,lo,hi in [("1–3",1,3),("4–6",4,6),("7–9",7,9),("10+",10,10000)]:
            count=sum(n for k,n in self.closed.items() if lo<=k<=hi)
            d["loss_run_bands"][name]={"count":count,"percent":round(count/runs*100,4) if runs else None}
        assert self.wins+self.losses==self.bets
        assert sum(self.closed.values())+self.wins_without_prior_loss==self.wins
        assert sum(k*v for k,v in self.closed.items())+self.cur==self.losses
        return d


def run():
    rng=random.Random(SEED)
    pure=FourEntryTracker(FOUR_EXAMPLE)
    combined=FourEntryTracker(FOUR_EXAMPLE)
    p=Stream()
    z=Stream()
    n=ties=bankers=0
    shoe=[]
    additional_bets=additional_wins=0
    merged_different_source_same_3bead=0
    # Whether one or more non-3bead wins was observed while a 3bead
    # LOSS sequence was pending and before its eventual 3bead win.
    auxiliary_success_during_pure_loss_runs=0
    pure_recovered_runs=0
    auxiliary_breakable_long_runs=0
    recoveries_after_at_least_4=0
    auxiliary_win_since_pure_loss=False
    auxiliary_win_after_pure_third_loss=False
    auxiliary_3to4_opportunities=0
    extra_wins_before_pure_win_total=0
    seg=[]
    sbp=swp=sbz=swz=0
    while n<VALID_HANDS:
        if len(shoe)<=52:
            shoe=fresh_shoe(rng)
        result=draw_baccarat(shoe)
        if result=="T":
            ties+=1
            continue
        n+=1
        banker=result=="B"
        bankers+=banker
        pp=pure.preview()
        zz=combined.preview()
        pure_signal="三珠路" in pp["models"]
        winner=choose_seven_entry(zz,GRAPH_EXAMPLE)
        merged_source=winner["name"] if winner else ""
        if pure_signal:
            before_pure_losses=p.cur
            if banker and before_pure_losses:
                pure_recovered_runs+=1
                if before_pure_losses>=4:
                    recoveries_after_at_least_4+=1
                if auxiliary_win_since_pure_loss:
                    auxiliary_success_during_pure_loss_runs+=1
                if before_pure_losses>=4 and auxiliary_win_after_pure_third_loss:
                    auxiliary_breakable_long_runs+=1
            if not banker and before_pure_losses==3:
                auxiliary_3to4_opportunities+=1
            p.bet(banker)
            sbp+=1
            swp+=int(banker)
            pure.consume(result,pp["stake"],bet_source="三珠路")
            # Fresh pure 3-bead loss group has no auxiliary winners yet.
            if not banker and before_pure_losses==0:
                auxiliary_win_since_pure_loss=False
                auxiliary_win_after_pure_third_loss=False
            if banker and before_pure_losses:
                auxiliary_win_since_pure_loss=False
                auxiliary_win_after_pure_third_loss=False
        else:
            pure.consume(result,0,bet_source="")
        if winner:
            z.bet(banker)
            sbz+=1
            swz+=int(banker)
            if merged_source!="三珠路":
                additional_bets+=1
                additional_wins+=int(banker)
                if pure_signal:
                    merged_different_source_same_3bead+=1
                elif banker and p.cur>0:
                    # Secondary source won on a hand with NO 3-bead signal:
                    # it occurred strictly BEFORE the next pure 3-bead win.
                    auxiliary_success_during_window = True
                    auxiliary_win_since_pure_loss=True
                    extra_wins_before_pure_win_total+=1
                    if p.cur>=3:
                        auxiliary_win_after_pure_third_loss=True
            combined.consume(result,winner["amount"],bet_source=merged_source)
        else:
            combined.consume(result,0,bet_source="")
        assert pure.count==combined.count==n
        if n%100000==0:
            seg.append({"segment":n//100000,
                "three_bead_bets":sbp,"three_bead_wins":swp,
                "three_bead_rate_pct":round(100*swp/sbp,4) if sbp else None,
                "seven_bets":sbz,"seven_wins":swz,
                "seven_rate_pct":round(100*swz/sbz,4) if sbz else None,
                "three_bead_max_losses_to_date":p.max_loss,
                "seven_max_losses_to_date":z.max_loss})
            print("COMPARE_CHECKPOINT",json.dumps(seg[-1],ensure_ascii=False),flush=True)
            sbp=swp=sbz=swz=0
    assert n==1000000
    assert (p.bets,p.wins,p.losses,p.max_loss)==(202016,102521,99495,22),("pure mismatch",p.summary())
    assert (z.bets,z.wins,z.losses,z.max_loss)==(324094,164392,159702,24),("merged mismatch",z.summary())
    assert ties==104992 and bankers==507339
    assert additional_bets==sum(1 for _ in [])+z.bets-184537
    assert len(seg)==10
    output={"status":"passed","edition":"只打庄81858-132",
        "effective_hands":n,"ties":ties,"seed":SEED,
        "three_bead_only":p.summary(),
        "seven_merged":z.summary(),
        "extra_six_source_bets_selected":additional_bets,
        "extra_six_source_wins":additional_wins,
        "extra_six_source_win_rate_pct":round(additional_wins/additional_bets*100,4),
        "merged_other_source_won_when_pure_3bead_was_not_triggered":extra_wins_before_pure_win_total,
        "pure_loss_runs_recovered":pure_recovered_runs,
        "pure_loss_runs_with_at_least_one_secondary_win_before_next_pure_win":auxiliary_success_during_pure_loss_runs,
        "pure_recovered_runs_with_4plus_losses":recoveries_after_at_least_4,
        "4plus_pure_loss_runs_with_secondary_win_after_third_loss_before_recovery":auxiliary_breakable_long_runs,
        "pure_losses_exactly_3_then_a_4th_loss":auxiliary_3to4_opportunities,
        "different_selected_source_when_pure_3bead_also_active":merged_different_source_same_3bead,
        "per_100000_hands":seg,
        "interpretation":"Auxiliary wins can occur between the pure 3-bead losses, but the actual seven-mode total streak can be longer because extra-mode bets also lose. No deterministic win after 3/4 losses. No bankroll changed."}
    print("THREE_VS_SEVEN_1M_COMPARISON "+json.dumps(output,ensure_ascii=False,sort_keys=True),flush=True)


if __name__=="__main__":
    run()
