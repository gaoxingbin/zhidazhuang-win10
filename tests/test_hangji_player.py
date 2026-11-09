"""Regression checks for the independent player-only 挂机打 edition."""
from decimal import Decimal
from pathlib import Path
import sqlite3
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/"core")]
from hangji_player import PlayerHangji
from ledger_engine import zero,step


def engine():
    db=sqlite3.connect(":memory:")
    db.execute("CREATE TABLE events(id INTEGER PRIMARY KEY,payload TEXT,state TEXT,valid INTEGER)")
    return PlayerHangji(db)


def ready(e):
    e.observe("B",20,1)
    v=e.view({"reached":[5,10,15,20],"dynamic":[130]})
    assert v["enabled"] and v["next_stake"]=="130",v


def check(e,mode,stake):
    v=e.view({"reached":[20],"dynamic":[130]})
    assert (v["mode"],v["next_stake"])==(mode,stake),v


# Do not activate before the 20-hand layout; don't infer a bet from the historical streak.
e=engine()
e.observe("P",19,1)
assert not e.view({"reached":[5,10,15],"dynamic":[130]})["enabled"]

# Single jump: P B P => predict B, stake 0.1; next B => predict P, dynamic.
e=engine();ready(e)
for r in "PBP":e.observe(r,20,1)
check(e,"jump","0.1")
e.observe("B",21,1);check(e,"jump","130")
e.observe("P",20,1);check(e,"jump","0.1")
e.observe("P",19,1);check(e,"dynamic","130") # two players break single jump

# A second consecutive player breaks single jump, but its own pre-hand 0.1 is untouched.
e=engine();ready(e)
for r in "PBPP":e.observe(r,20,1)
check(e,"dynamic","130")

# A second consecutive banker breaks the jump: small for the second B, waiting thereafter.
e=engine();ready(e)
for r in "PBPBB":e.observe(r,20,1)
check(e,"waiting","0.1")
e.observe("P",19,1);check(e,"dynamic","130")

# Four confirmed isolated players inside banker-heavy road => lock 0.1.
# A single player is confirmed only by the following banker, not by lookahead.
e=engine();ready(e)
for r in "BPBBPBBPBBP":e.observe(r,20,1)
assert e.single_count==3,e.single_count  # last P not yet confirmed
e.observe("B",21,1)
check(e,"locked","0.1")
for r in "BPBP":e.observe(r,20,1)
check(e,"locked","0.1")    # isolated P and P-B-P cannot override lock
e.observe("P",19,1)
check(e,"dynamic","130")   # second consecutive P unlocks, effective next hand

# No 0.5 or 5% commission on player win. Banker loses the full player stake.
state,valid=step(zero(),{"a":"P","b":100,"_rules":"20261020","_direction":"P"},11)
assert valid and Decimal(state["D"])==Decimal("100")
state,valid=step(state,{"a":"B","b":0.1,"_rules":"20261020","_direction":"P"},12)
assert valid and Decimal(state["D"])==Decimal("-0.1")

# Integration: actual controller must override edited stake only once layout is complete.
from app_controller import Controller
with tempfile.TemporaryDirectory(prefix="player-hangji-test-") as tmp:
    c=Controller(tmp)
    with c.ledger.store.db:
        c.ledger.store.db.execute("UPDATE modification_settings SET value='P' WHERE key='direction'")
    # Before 20, original manually specified stake is preserved.
    c.record("B","15")
    assert c.batch_rows()["rows"][-1]["bet"]==15
    for _ in range(19):c.record("B","15")
    first=c.snapshot()["hangji"]
    assert first["enabled"] and Decimal(first["next_stake"])>0,first
    c.record("B","999")
    last=c.batch_rows()["rows"][-1]
    assert Decimal(str(last["bet"]))==Decimal(first["next_stake"]),(last,first)
    nxt=c.snapshot()["hangji"]
    assert nxt["mode"]=="waiting" and nxt["next_stake"]=="0.1",nxt
    c.record("B","777")
    assert Decimal(str(c.batch_rows()["rows"][-1]["bet"]))==Decimal("0.1")
    c.close(False)
    c.workspace.audit.close()

print("PLAYER_59_HANGJI_THREE_MODES_LEDGER_PROTECTION_PASSED")
