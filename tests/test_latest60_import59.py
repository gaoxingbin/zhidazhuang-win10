"""60: first-launch continuation copies 59 ledger, never mutates its original bytes."""
from pathlib import Path
import hashlib, tempfile, json, sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/"core")]
from desktop_app import boot
from startup_transfer import find_previous


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


with tempfile.TemporaryDirectory(prefix="zdb-60-migration-") as folder:
    parent=Path(folder)
    old=parent/"ZhiDaZhuang81858-B-59"
    new=parent/"ZhiDaZhuang81858-B-60"
    source=boot(old,auto_import=False)
    try:
        source.set_initial("45000")
        source.append_virtual("120")
        for result,amount in (("B","15"),("P","20"),("B","40"),
                               ("P","0.1"),("P","12"),("B","10")):
            source.record(result,amount)
        snap=source.snapshot()
        old_path=source.ledger.path
        source.close(False)
        source.workspace.audit.close()
        old_sha=digest(old_path)
        candidate=find_previous(new)
        assert candidate is not None
        assert candidate["source"]==str(old/"active.json")
        target=boot(new,auto_import=True)
        try:
            now=target.snapshot()
            assert now["state"]==snap["state"]
            assert now["funds"]==snap["funds"]
            assert now["virtual"]==snap["virtual"]
            assert now["state"]["S"]==6
            assert target.ledger.path.resolve()!=old_path.resolve()
            assert digest(old_path)==old_sha
            assert target.startup_import_result["count"]==6
            assert now["six_model"]["count"]==6
            # New 60 records do not alter saved 59 data; no silent sync-back.
            target.record("P","0")
            assert target.snapshot()["state"]["S"]==7
            assert digest(old_path)==old_sha
            print("LATEST60_COPY_59_AND_PRESERVE_SOURCE_PASSED")
        finally:
            target.close(False)
            target.workspace.audit.close()
    finally:
        if not source.closed:
            source.close(False)
            source.workspace.audit.close()
