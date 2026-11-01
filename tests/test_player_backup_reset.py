"""Regression: player-side backups must not block manual virtual reset.

Run under both dynamically generated edition.py builds (B and P).  Use a
fresh isolated workspace, never a user database.
"""
from decimal import Decimal
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'core')]

from desktop_app import boot
from edition import DIRECTION
from health_check import check_database

assert DIRECTION in ('B', 'P')
other = 'P' if DIRECTION == 'B' else 'B'
with tempfile.TemporaryDirectory(prefix='81858-reset-regression-', ignore_cleanup_errors=True) as temp:
    app = boot(Path(temp) / 'profile')
    # Include both a winning event and losing events, then reach the 5-loss
    # automatic goal milestone (10 yuan with the default goal of 1000).
    app.record(DIRECTION, 15)
    app.record(other, 15)
    for _ in range(5):
        app.record(other, 15)
    original = app.snapshot()
    assert Decimal(original['virtual']['auto_added']) == 10
    assert Decimal(original['virtual']['manual_added']) == 0
    assert original['status']['count'] == 7
    app.append_virtual(100)
    before = app.snapshot()
    assert Decimal(before['virtual']['manual_added']) == 100
    assert Decimal(before['virtual']['combined_added']) == 110
    # This used to fail for the P edition: backup_now performs a full
    # restored-database business check using banker-only expected returns.
    check = check_database(app.ledger.path, full=True)
    assert check['status'] == 'passed', check
    archive = app.backup_now()
    assert archive['verification']['status'] == 'passed'
    app.set_virtual_total(0)
    after = app.snapshot()
    assert Decimal(after['virtual']['manual_added']) == 0
    assert Decimal(after['virtual']['auto_added']) == 10
    assert Decimal(after['virtual']['combined_added']) == 10
    for key in ('funds', 'state', 'status'):
        assert after[key] == before[key], (key, before[key], after[key])
    assert app.backup_now()['verification']['status'] == 'passed'
    app.close(False)
    app = boot(Path(temp) / 'profile')
    restored = app.snapshot()
    assert Decimal(restored['virtual']['manual_added']) == 0
    assert Decimal(restored['virtual']['auto_added']) == 10
    assert restored['state'] == before['state']
    assert check_database(app.ledger.path, full=True)['status'] == 'passed'
    app.close(False)

print('PASS: independent', DIRECTION, 'edition; manual 100 to zero; automatic 10 kept; backup, funds and B/P unchanged')
