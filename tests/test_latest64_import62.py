"""v63 first-launch copies v62 history and stake settings without modifying 62."""
import hashlib, tempfile, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/"core")]
from desktop_app import boot
from startup_transfer import find_previous
from edition import NAME, PROFILE
from rebate_log import RebateLog

assert NAME=="只打庄81858-68"
assert PROFILE=="ZhiDaZhuang81858-B-64"

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

with tempfile.TemporaryDirectory(prefix="zdb63-transfer-") as td:
    parent=Path(td)
    old=parent/"ZhiDaZhuang81858-B-62"
    new=parent/"ZhiDaZhuang81858-B-64"
    source=boot(old,auto_import=False)
    try:
        source.set_initial("45000")
        source.set_six_model_stakes(["40","80","150"])
        source.append_virtual("120")
        for result,amount in [("B","15"),("P","20"),("B","40"),
                              ("P","0.1"),("P","12"),("B","10")]:
            source.record(result,amount)
        source.record(None,cash="-200.25")
        source.record(None,cash="100")
        source.record(None,cash="-150")
        before=source.snapshot()
        original_db=source.ledger.path
        source.close(False)
        source.workspace.audit.close()
        original_hash=digest(original_db)
        previous=find_previous(new)
        assert previous and previous["source"]==str(old/"active.json"),previous
        target=boot(new,auto_import=True)
        try:
            after=target.snapshot()
            assert after["state"]==before["state"]
            assert after["virtual"]==before["virtual"]
            assert after["funds"]==before["funds"]
            assert after["six_model"]["count"]==before["six_model"]["count"]==6
            assert after["three_bead_road"]["symbols"]==before["three_bead_road"]["symbols"]=="BPBPPB"
            assert after["six_model"]["stakes"]==["40","80","150"]
            assert target.ledger.path.resolve()!=original_db.resolve()
            assert digest(original_db)==original_hash
            log = RebateLog(new)
            log.add("200.25")
            log.add("150")
            assert RebateLog(new).total() == 35025
            record_id = log.rows()[0][0]
            log.update(record_id, '75.50')
            assert log.total() == 27575
            log.delete(record_id)
            assert log.total() == 20025
            assert RebateLog(old).total() == 0
            unchanged = target.snapshot()
            for key in ("funds", "state", "virtual", "six_model"):
                assert unchanged[key] == after[key], key
            target.record("P","0")
            assert target.snapshot()["state"]["S"]==7
            assert digest(original_db)==original_hash
            print("LATEST63_SAFE_COPY_62_IMMUTABLE_AND_SETTINGS_PASSED")
        finally:
            target.close(False)
            target.workspace.audit.close()
    finally:
        if not source.closed:
            source.close(False)
            source.workspace.audit.close()
