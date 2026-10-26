from pathlib import Path
import json
import sqlite3
import sys
import tempfile
sys.path[:0]=[str(Path(__file__).resolve().parents[1]),str(Path(__file__).resolve().parents[1]/'core')]
from app_controller import Controller
from turnover_periods import initialize,dated_report,new_period,export_daily
from backup_core import restore
from complete_transfer import import_complete

with tempfile.TemporaryDirectory() as temporary:
    home=Path(temporary);c=Controller(home/'profile')
    c.record('P',15)  # Legacy hand: do not invent its recording date.
    initialize(c.ledger.store.db)
    r=dated_report(c.ledger.path)
    assert r['unknown_total']=='15.00' and r['total']=='15.00'
    old=r['active'];c.record('P',20,request_id='dated-first');c.record('B',30,request_id='dated-second')
    db=c.ledger.store.db
    with db:
        db.execute("UPDATE turnover_stamps SET recorded_day='2026-01-01',recorded_utc='2026-01-01T23:59:59Z' WHERE request_id='dated-first'")
        db.execute("UPDATE turnover_stamps SET recorded_day='2026-01-03',recorded_utc='2026-01-03T00:00:01Z' WHERE request_id='dated-second'")
    baseline=c.snapshot()
    r=dated_report(c.ledger.path,old,'2026-01-01','2026-01-03')
    assert r['selected_total']=='50.00' and r['days']==3 and len(r['daily'])==2
    assert dated_report(c.ledger.path,start='2026-01-03',end='2026-01-03')['selected_total']=='30.00'
    assert c.snapshot()==baseline, 'report affected accounting'
    new=new_period(c,' 本周流水 ')
    assert next(p for p in dated_report(c.ledger.path)['periods'] if p['id']==new)['name']=='本周流水'
    before_invalid=list(c.ledger.store.db.iterdump())
    try:new_period(c,'长'*101)
    except ValueError:pass
    else:raise AssertionError('oversized name accepted')
    assert list(c.ledger.store.db.iterdump())==before_invalid
    assert c.snapshot()==baseline, 'period switch affected accounting'
    assert dated_report(c.ledger.path,'active')['selected_total']=='0.00'
    c.record('P',40,request_id='new-period');c.record('P',40,request_id='new-period')
    c.record(None,cash=100);c.append_virtual(500);c.record('T',999)
    r=dated_report(c.ledger.path,new)
    assert r['selected_total']=='40.00' and r['count']==1 and r['total']=='105.00'
    assert dated_report(c.ledger.path,old)['selected_total']=='50.00'
    assert db.execute("SELECT count(*) FROM turnover_stamps WHERE request_id='new-period'").fetchone()[0]==1
    # New hand and metadata roll back together on transaction failure.
    db.execute('BEGIN');db.execute("INSERT INTO events VALUES(999,'rollback','{}','{}',999,1)");db.rollback()
    assert not db.execute("SELECT 1 FROM turnover_stamps WHERE request_id='rollback'").fetchone()
    before=list(db.iterdump());initialize(db);assert before==list(db.iterdump())
    export=c.backup_now()
    # Locate verified archive using the controller's existing backup result.
    archives=list((home/'profile'/'backups').glob('*.zip'));assert archives
    csv=home/'日期流水.csv';dated_report(c.ledger.path,old,'2026-01-01','2026-01-03',destination=csv)
    assert '2026-01-01' in csv.read_text(encoding='utf-8-sig')
    daily_csv=home/'每日流水.csv'
    export_daily(c.ledger.path,daily_csv,old,'2026-01-01','2026-01-03')
    assert daily_csv.read_text(encoding='utf-8-sig').splitlines()==['日期,当天流水','2026-01-01,20.00','2026-01-03,30.00']
    try:export_daily(c.ledger.path,c.ledger.path)
    except ValueError:pass
    else:raise AssertionError('database overwrite accepted')
    source=c.ledger.path;c.close(False);c.workspace.audit.close()
    reopened=Controller(home/'profile');initialize(reopened.ledger.store.db)
    assert dated_report(reopened.ledger.path,new)['selected_total']=='40.00'
    # Restore the exact last full backup and compare dates/periods.
    archive=max(archives,key=lambda p:p.stat().st_mtime_ns)
    restored=home/'restored.sqlite';restore(archive,restored)
    assert dated_report(restored)['total']=='105.00'
    assert dated_report(restored,old,'2026-01-01','2026-01-03')['selected_total']=='50.00'
    reopened.close(False);reopened.workspace.audit.close()
    # Source remains unchanged and complete import carries independent metadata.
    target=Controller(home/'target');workspace=target.workspace;target.close(False)
    outcome=import_complete(workspace,archive)
    target=Controller(home/'target');initialize(target.ledger.store.db)
    assert dated_report(target.ledger.path,new)['selected_total']=='40.00'
    corrected_workspace=target.workspace
    original_stamp=target.ledger.store.db.execute("SELECT recorded_utc,recorded_day,period_id FROM turnover_stamps WHERE request_id='new-period'").fetchone()
    target.close(False)
    corrected_workspace.correct_event(4,'P',55,reason='流水随真实更正重算')
    target=Controller(home/'target');initialize(target.ledger.store.db)
    assert dated_report(target.ledger.path,new)['selected_total']=='55.00'
    assert target.ledger.store.db.execute("SELECT recorded_utc,recorded_day,period_id FROM turnover_stamps WHERE request_id='new-period'").fetchone()==original_stamp
    target.close(False);target.workspace.audit.close();corrected_workspace.audit.close();workspace.audit.close()
print('dated turnover: dates, inclusive range, unknown history, period isolation, atomic stamps, retry, backup/restore/import and accounting preservation passed')

