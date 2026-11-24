"""Independent B143 funds-isolation audit. Temporary ledgers only; no production edits."""
import json, random, sys
from collections import Counter
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "core")]
from app_controller import Controller
from ledger_engine import step, zero, funds
from modification_one import Summary
from four_entry_120 import FourEntryTracker
from rolling_entry_143 import proposal, input_amount, ledger_source, STOP
from eight_entry_133 import EIGHT_NAMES
from casino_road_141 import PATTERNS, NAME as CASINO
from six_model_ui_63 import SixModelUI
D = Decimal
ON = dict.fromkeys(EIGHT_NAMES, True)
OFF = dict.fromkeys(EIGHT_NAMES, False)
GRAPH = {"拍拍连":"160","单拍连":"80","闲转庄":"40"}
INITIAL = "45000"
REF = "PPBPPBPPBBBPPBPPBPPBPPPBPBPPBB"
EXPECTED = set(EIGHT_NAMES) | {STOP} | {
    "赌场图形:%s:%s" % (s,p) for s,ps in PATTERNS.items() for p in ps}

def plan(n):
    rng = random.Random(81858143)
    road = "P"*65 + "B"*75 + REF + ("BBPP"*12) + ("PBP"*12)
    road += "".join(rng.choice("BP") for _ in range(n-len(road)))
    stakes = [0, 0.1, 15, 40, 80, 160, 0, 33, 220]
    return [(side, stakes[rng.randrange(len(stakes))], i%137==0 and i>0)
            for i,side in enumerate(road,1)]

def money(s):
    # Compare every financial/round field plus virtual goal ledger, but not
    # independently generated session UUIDs or backup paths.
    v = dict(s["virtual"])
    v.pop("session",None)
    return (s["state"],s["funds"],s["strategy_state"],s["modification"],
            v,s["tiers"],s["display"])

def select(state, i):
    amount = "80" if i%2 else "160"
    return proposal(state,GRAPH,"20",ON,None,amount,True)

def check_each_mode(state, seen):
    for mode in state["all_nineteen_models"]:
        if mode in seen:
            continue
        copy = dict(state)
        copy["breakthrough_signal"] = mode == STOP
        if mode.startswith(CASINO+":"):
            _,side,pattern = mode.split(":")
            copy["casino_rolling_matches"] = ((side,pattern),)
            p = proposal(copy,GRAPH,"80",OFF,None,"160",True)
            assert p and p["name"]==CASINO and p["direction"]==side and input_amount(p)=="160",mode
        elif mode == STOP:
            p = proposal(copy,GRAPH,"80",ON,None,"160",True)
            assert p and p["name"]==STOP and input_amount(p)=="0"
        else:
            p = proposal(copy,GRAPH,"80",dict(OFF,**{mode:True}),None,"160",False)
            assert p and p["name"]==mode, (mode,p,copy)
            expected = GRAPH.get(mode,"80" if mode=="全盘三珠路" else copy["stake"])
            assert input_amount(p)==str(expected),(mode,p,expected)
        seen.add(mode)

def core_audit():
    t=FourEntryTracker(("40","80","160"))
    a,b=zero(),zero()
    s0,s1=Summary(),Summary()
    for s in (s0,s1):
        s.b9_enabled=True
        s.reserve_budget=D(INITIAL)
    seen=set();hits=Counter();selected=Counter();total=D(0)
    zero_hands=0;overlap=0;stop_count=0;different_amount=0
    for i,(outcome,actual,manual) in enumerate(plan(10000),1):
        before=t.preview()
        check_each_mode(before,seen)
        hits.update(before["all_nineteen_models"])
        overlap+=len(before["all_nineteen_models"])>1
        p=select(before,i)
        if p:
            selected[p["name"]]+=1
            different_amount+=D(input_amount(p))!=D(str(actual))
            stop_count+=p["name"]==STOP
        event={"a":outcome,"b":actual,"c":int(manual),"_rules":"20261020","_direction":"B"}
        # Control has no source. Experiment uses the production selected source,
        # actual amount stays identical (not the suggested amount).
        with_hint=dict(event,_seven_source=ledger_source(p))
        for mode in before["all_nineteen_models"]:
            tagged=dict(event,_seven_source=mode if mode in EIGHT_NAMES else "")
            assert step(a,tagged,i+10,INITIAL)==step(a,event,i+10,INITIAL),(i,mode)
        a,valid_a=step(a,event,i+10,INITIAL)
        b,valid_b=step(b,with_hint,i+10,INITIAL)
        assert valid_a and valid_b and a==b,(i,"ledger")
        profit=D(str(actual))*(D(".95") if outcome=="B" else D(-1))
        profit=profit.quantize(D(".01"))
        total+=profit
        assert D(a["D"])==profit and D(funds(a,INITIAL))==D(INITIAL)+total,(i,"actual")
        s0.record(outcome,D(a["D"]))
        s1.record(outcome,D(b["D"]))
        assert s0==s1,(i,"capital and virtual summaries")
        t.consume(outcome,actual,bet_source=ledger_source(p))
        if i%113==0:
            frozen=t.preview()
            assert t.consume("T",0,bet_source="")==frozen
        zero_hands+=actual==0
    assert seen==EXPECTED,(seen,EXPECTED-seen)
    assert stop_count and overlap and different_amount and zero_hands
    assert t.bets>0
    print("CORE_AUDIT "+json.dumps(dict(status="passed",hands=10000,modes=len(seen),
        mode_hits=dict(hits),mismatched_suggestion_vs_actual=different_amount,
        overlaps=overlap,stop_hints=stop_count,zero_stake_hands=zero_hands,
        actual_profit=str(total),final_balance=funds(a,INITIAL),
        financial_field_mismatches=0,selected=dict(selected)),ensure_ascii=False),flush=True)

class Var:
    def __init__(self,v=""):self.value=v
    def set(self,v):self.value=v
    def get(self):return self.value

def ui_for(controller):
    ui=SixModelUI.__new__(SixModelUI)
    ui.app=SimpleNamespace(bet=Var(),direction=Var(),full_board_amount="20",
                           pattern_entry_ui=SimpleNamespace(values=GRAPH))
    ui.enabled=ON.copy();ui.casino_amount="160";ui.casino_enabled=True
    ui._last_signal_signature=None
    return ui

def controller_audit():
    with TemporaryDirectory(ignore_cleanup_errors=True) as root:
        a=Controller(Path(root)/"control")
        b=Controller(Path(root)/"experiment")
        try:
            for c in (a,b):
                c.set_initial(INITIAL)
                c.modification.set_b9(True,"15")
                c.modification.set_reserve_budget(INITIAL)
                c.append_virtual("100")
            a.set_six_model_stakes(("10","20","40"))
            b.set_six_model_stakes(("40","80","160"))
            ui=ui_for(b)
            av,bv=a.snapshot(),b.snapshot()
            assert money(av)==money(bv)
            total=D(0);overrides=0;zero_hands=0;stop_hints=0;manual_boundaries=0
            for i,(outcome,actual,manual) in enumerate(plan(1000),1):
                ui.casino_amount="80" if i%2 else "160"
                prior=money(bv)
                p=ui._sync_original_bet(bv["six_model"],bv["three_bead_road"])
                assert ui.app.bet.get()==input_amount(p),(i,"autofill")
                # Reading / displaying a suggestion cannot commit a hand.
                assert money(b.snapshot())==prior,(i,"hint changed real data")
                if p and p["name"]==STOP:
                    assert ui.app.bet.get()=="0";stop_hints+=1
                overrides+=D(ui.app.bet.get())!=D(str(actual))
                ui.app.bet.set(str(actual))
                ui._sync_original_bet(bv["six_model"],bv["three_bead_road"])
                assert ui.app.bet.get()==str(actual),(i,"manual override lost")
                av=a.record(outcome,str(actual),manual,bet_source="")
                bv=b.record(outcome,ui.app.bet.get(),manual,bet_source=ui.selected_source)
                total+=(D(str(actual))*(D(".95") if outcome=="B" else D(-1))).quantize(D(".01"))
                assert money(av)==money(bv),(i,"full controller money mismatch")
                assert D(bv["funds"])==D(INITIAL)+total,(i,"balance")
                assert av["state"]["S"]==bv["state"]["S"]==i
                zero_hands+=actual==0;manual_boundaries+=manual
                if i%113==0:
                    assert money(a.record("T","999"))==money(av)
                    assert money(b.record("T","999"))==money(bv)
                if i in (180,430):
                    av=a.append_virtual("75");bv=b.append_virtual("75")
                    assert money(av)==money(bv)
                if i==550:
                    av=a.reset_virtual();bv=b.reset_virtual()
                    assert money(av)==money(bv)
                if i==750:
                    av=a.finish_money_round();bv=b.finish_money_round()
                    assert money(av)==money(bv)
                if i in (250,500,1000):
                    for c,v in ((a,av),(b,bv)):
                        c._six_model_cache=None
                        assert money(c.snapshot())==money(v),(i,"replay")
            assert stop_hints and overrides and zero_hands
            assert a.batch_rows()==b.batch_rows()
            print("CONTROLLER_AUDIT "+json.dumps(dict(status="passed",hands=1000,
                ledgers=2,manual_amount_overrides=overrides,zero_stake_hands=zero_hands,
                stop_hints=stop_hints,manual_boundaries=manual_boundaries,
                actual_profit=str(total),final_balance=bv["funds"],financial_mismatches=0,
                full_ledger_rows_equal=True,virtual_add_reset_and_round_close_equal=True),ensure_ascii=False),flush=True)
        finally:
            for c in (a,b):
                c.close(False);c.workspace.audit.close()

if __name__=="__main__":
    core_audit()
    controller_audit()
    print("B143_FUND_ISOLATION_PASSED",flush=True)
