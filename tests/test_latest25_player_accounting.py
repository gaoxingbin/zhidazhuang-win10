"""The latest 25-edition Player UI changes presentation only, never historical data."""
import csv
import sys
import tempfile
from decimal import Decimal as D
from pathlib import Path
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'core')]
from desktop_app import boot
from result_symbols import actual_result

with tempfile.TemporaryDirectory(prefix='81858-25-Bwin-',ignore_cleanup_errors=True) as directory:
    with patch('edition.DIRECTION','P'):
        app=boot(directory)
    try:
        balance=D(2000)
        for visible, stake, expected_raw in [('B','15','P'),('P','15','B'),('B','0.10','P'),('P','0.10','B')]:
            raw=actual_result(visible,'P')
            assert raw==expected_raw
            state=app.record(raw,stake)['state']
            assert state['E']==expected_raw
            balance+=D(stake) if visible=='B' else -D(stake)
            assert D(app.snapshot()['funds'])==balance,(visible,balance,app.snapshot()['funds'])
        path=Path(directory)/'player-export.csv'
        assert app.export(path,'history')==4
        with path.open(encoding='utf-8-sig',newline='') as handle:
            rows=list(csv.reader(handle))
        assert 'B=闲赢' in rows[0][2],rows[0]
        assert [r[2] for r in rows[1:]]==['B','P','B','P'],rows
        assert [D(r[3]) for r in rows[1:]]==[D('15'),D('-15'),D('.1'),D('-.1')],rows
        assert app.self_check(True)['status']=='passed'
        stored=[r[0] for r in app.ledger.store.db.execute("SELECT json_extract(payload,'$.a') FROM events ORDER BY id")]
        assert stored==['P','B','P','B'],stored
    finally:
        app.close(False)
        app.workspace.audit.close()
print('LATEST25_PLAYER_NO_COMMISSION_CANONICAL_HISTORY_PASSED')
