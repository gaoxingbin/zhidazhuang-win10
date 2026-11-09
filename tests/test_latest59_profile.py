"""43 separate profiles and direction-safe 42->43 old-account selection."""
from pathlib import Path
import tempfile, sqlite3, sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/"core")]
from edition import DIRECTION, PROFILE
from desktop_app import default_edition_directory
import complete_transfer

assert default_edition_directory().name == PROFILE
assert PROFILE.endswith("-59")
assert ("ZhiDaZhuang81858-B-" if DIRECTION=="B" else "ZhiDaXian81858-P-") in PROFILE
with tempfile.TemporaryDirectory(prefix="profile59-test-") as td:
    base=Path(td)/"ZhiDaZhuang16"
    complete_transfer.local_data_directory=lambda:base
    prefix='ZhiDaZhuang81858-B-' if DIRECTION=='B' else 'ZhiDaXian81858-P-'
    other='ZhiDaXian81858-P-' if DIRECTION=='B' else 'ZhiDaZhuang81858-B-'
    for name,direction in (
        (other+'42','P' if DIRECTION=='B' else 'B'),
        (prefix+'58',DIRECTION),
        (prefix+'57',DIRECTION),
        (prefix+'56',DIRECTION),
        (prefix+'43',DIRECTION),
        (prefix+'42',DIRECTION),
        (prefix+'41',DIRECTION),
        ('ZhiDaZhuang16','P' if DIRECTION=='B' else 'B')
    ):
        folder=Path(td)/name; folder.mkdir()
        db=folder/"records.sqlite"
        con=sqlite3.connect(db)
        try:
            con.execute("CREATE TABLE modification_settings(key TEXT, value TEXT)")
            con.execute("INSERT INTO modification_settings VALUES('direction',?)",(direction,))
            con.commit()
        finally:
            con.close()
    assert complete_transfer.legacy_source() == Path(td)/(prefix+'58')/'records.sqlite'
    (Path(td)/(prefix+'58')/'records.sqlite').unlink()
    chosen=complete_transfer.legacy_source()
    assert chosen == Path(td)/(prefix+'57')/'records.sqlite', (DIRECTION,chosen)
    (Path(td)/(prefix+'57')/'records.sqlite').unlink()
    assert complete_transfer.legacy_source() == Path(td)/(prefix+'56')/'records.sqlite'
    (Path(td)/(prefix+'56')/'records.sqlite').unlink()
    chosen=complete_transfer.legacy_source()
    assert chosen == Path(td)/(prefix+'43')/"records.sqlite",(DIRECTION,chosen)
    # With 42 removed, the previous same-direction 41 is still supported.
    (Path(td)/(prefix+'43')/"records.sqlite").unlink()
    chosen=complete_transfer.legacy_source()
    assert chosen == Path(td)/(prefix+'42')/"records.sqlite",(DIRECTION,chosen)
    (Path(td)/(prefix+'42')/"records.sqlite").unlink()
    chosen=complete_transfer.legacy_source()
    assert chosen == Path(td)/(prefix+'41')/"records.sqlite",(DIRECTION,chosen)
    (Path(td)/(prefix+'41')/"records.sqlite").unlink()
    assert complete_transfer.legacy_source() is None
print("43_DIRECTION_SAFE_SEPARATE_PROFILE_AND_LEGACY_IMPORT_PASSED",DIRECTION)


