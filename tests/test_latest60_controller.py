"""60 integration: one historical ledger, no duplicate money, pause/recovery."""
from pathlib import Path
import sys,tempfile
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/"core")]
from desktop_app import boot

with tempfile.TemporaryDirectory(prefix="zdb-60-integration-") as folder:
    path=Path(folder)/"ZhiDaZhuang81858-B-60"
    c=boot(path,auto_import=False)
    try:
        for char in "BPP":c.record(char,"0")
        s=c.snapshot()
        assert s["state"]["S"]==3
        assert s["six_model"]["pattern"]=="BPP"
        assert s["six_model"]["stake"]=="10"
        # Model reads the single source of record rather than writing extra rows.
        c.record("P","10")
        after=c.snapshot()
        assert after["state"]["S"]==4
        assert after["six_model"]["tier_index"]==1
        assert after["six_model"]["bets"]==1
        for char in "BBB":c.record(char,"0")
        paused=c.snapshot()["six_model"]
        assert paused["active"] is False
        assert paused["tier_index"]==1
        for char in "P"*20:c.record(char,"0")
        assert c.snapshot()["six_model"]["tier_index"]==1
        for char in "BPP":c.record(char,"0")
        resumed=c.snapshot()["six_model"]
        assert resumed["active"] and resumed["pattern"]=="BPP"
        assert resumed["stake"]=="20"
        c.record("P","20")
        assert c.snapshot()["six_model"]["tier_index"]==2
        count=c.snapshot()["state"]["S"]
        assert count==31 and c.ledger.store.db.execute("SELECT COUNT(*) FROM events WHERE valid=1").fetchone()[0]==count
        c.set_six_model_stakes(["5","13","45"])
        assert c.snapshot()["six_model"]["stakes"]==["5","13","45"]
        assert c.snapshot()["six_model"]["tier_index"]==2
        assert c.snapshot()["state"]["S"]==count
        # Rebuild from original history on reopen; tier and settings survive.
        before=c.snapshot()["six_model"]
        c.close(False)
        c.workspace.audit.close()
        c=boot(path,auto_import=False)
        after=c.snapshot()["six_model"]
        assert after["tier_index"]==before["tier_index"]
        assert after["count"]==before["count"]
        assert after["model_net"]==before["model_net"]
        assert after["stakes"]==before["stakes"]
        assert after["bets"]==before["bets"]
        print("SIX_MODEL_60_CONTROLLER_LINKAGE_PASSED")
    finally:
        if not c.closed:c.close(False)
        c.workspace.audit.close()
