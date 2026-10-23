"""Turnover equals stored stakes, independent of outcomes and virtual targets."""
from pathlib import Path
import csv
import json
import sqlite3
import sys
import tempfile
sys.path[:0] = [str(Path(__file__).resolve().parents[1]), str(Path(__file__).resolve().parents[1]/'core')]
from app_controller import Controller
from turnover_report import report

with tempfile.TemporaryDirectory() as temporary:
    c = Controller(Path(temporary)/'profile')
    assert report(c.ledger.path)['total'] == '0.00'
    c.record('P', '100.10')
    c.record('B', '50.20')  # Commission affects profit, never turnover.
    c.record('P', '0')
    c.record('P', '0.1')
    c.append_virtual('800')
    c.record(None, cash='1000')
    c.record('T', '999')
    before = list(c.ledger.store.db.iterdump())
    result = report(c.ledger.path, page_size=2)
    assert result['total'] == '150.40' and result['count'] == 4
    assert result['positive_count'] == 3 and result['pages'] == 2
    assert result['rows'][0][3:] == ['100.10','100.10','100.10']
    assert report(c.ledger.path, 1, 2)['rows'][-1][3:] == ['0.10','0.10','150.40']
    assert list(c.ledger.store.db.iterdump()) == before, 'report modified database'
    c.record('B', '25.35', manual=True)
    result = report(c.ledger.path)
    assert result['total'] == '175.75' and result['round_total'] == '25.35'
    destination = Path(temporary)/'流水.csv'
    report(c.ledger.path, destination=destination)
    exported = list(csv.reader(destination.open(encoding='utf-8-sig', newline='')))
    assert len(exported) == 6 and exported[-1][-1] == '175.75'
    c.close(False)
    c.workspace.audit.close()
    c = Controller(Path(temporary)/'profile')
    assert report(c.ledger.path)['total'] == '175.75'
    c.close(False)
    c.workspace.audit.close()
    # More than one 2500-hand batch; pagination is independent of visual spacer rows.
    database = Path(temporary)/'many.sqlite'
    db = sqlite3.connect(database)
    db.execute('CREATE TABLE events(id INTEGER PRIMARY KEY,global_count,valid,payload,state)')
    with db:
        db.executemany('INSERT INTO events VALUES(?,?,?,?,?)',
            ((n,n,1,json.dumps({'a':'P','b':0.01}),json.dumps({'R':1})) for n in range(1,2502)))
    db.close()
    result = report(database, 12)
    assert result['total'] == '25.01' and len(result['rows']) == 101
    assert result['rows'][-1][-1] == '25.01'
    # Reading corrected/deleted histories derives fresh totals, never a stale cache.
    db = sqlite3.connect(database)
    with db:
        db.execute('DELETE FROM events WHERE id=2501')
        db.execute('UPDATE events SET payload=? WHERE id=1', (json.dumps({'a':'B','b':20}),))
    db.close()
    assert report(database)['total'] == '44.99'
print('turnover: exact decimal, zero/0.1, B/P, commission independence, virtual/cash exclusion, rounds, export, reopen, 2501 rows and corrections passed')
