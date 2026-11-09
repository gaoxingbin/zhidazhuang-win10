"""42 default profile and safe old-account detection, both B and P."""
from pathlib import Path
import tempfile,sqlite3
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'core')]
from edition import DIRECTION, PROFILE
from desktop_app import default_edition_directory
import complete_transfer

assert default_edition_directory().name == PROFILE
assert PROFILE.endswith("-42")
assert ("ZhiDaZhuang81858-B-" if DIRECTION=="B" else "ZhiDaXian81858-P-") in PROFILE

with tempfile.TemporaryDirectory(prefix="profile42-test-") as td:
    base=Path(td)/"ZhiDaZhuang16"
    complete_transfer.local_data_directory=lambda:base
    correct='ZhiDaZhuang81858-B-41' if DIRECTION=='B' else 'ZhiDaXian81858-P-41'
    wrong='ZhiDaXian81858-P-41' if DIRECTION=='B' else 'ZhiDaZhuang81858-B-41'
    for name,direction in ((wrong,'P' if DIRECTION=='B' else 'B'),
                           (correct,DIRECTION),
                           ("ZhiDaZhuang16",'P' if DIRECTION=='B' else 'B')):
        folder=Path(td)/name
        folder.mkdir()
        db=folder/"records.sqlite"
        conn=sqlite3.connect(db)
        conn.execute("CREATE TABLE modification_settings(key TEXT, value TEXT)")
        conn.execute("INSERT INTO modification_settings VALUES('direction',?)",(direction,))
        conn.commit()
        conn.close()
    chosen=complete_transfer.legacy_source()
    assert chosen == Path(td)/correct/"records.sqlite",(DIRECTION,chosen)
    # Never select a mismatched shared-root account just because the version matches.
    (Path(td)/correct/"records.sqlite").unlink()
    assert complete_transfer.legacy_source() is None
print("42_DIRECTION_SAFE_SEPARATE_PROFILE_AND_LEGACY_IMPORT_PASSED",DIRECTION)
