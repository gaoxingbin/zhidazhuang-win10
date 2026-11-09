"""User's 277 example, thirteen multipliers, replay, and capacity without a cap."""
from pathlib import Path
from decimal import Decimal as D, ROUND_HALF_UP
import sys,tempfile
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'core')]
from b9_plan import dynamic
from modification_one import Summary
from count_dynamic import selected_view
from desktop_app import boot
from edition import DIRECTION

expected=[360,388,416,443,471,499,526,554,582,609,637,665,693]
for stake in (None,'15','30','60','200'):
    assert dynamic(D(277),stake)==expected
    assert dynamic(D(1000000),stake)[-1]==2500000
assert dynamic(None,'15')==[]
for direction in ('B','P'):
    for enabled in (False,True):
        summary=Summary(direction=direction,b9_enabled=enabled,b9_stake=D(15))
        summary.virtual(D(10000))
        for _ in range(29):summary.record('P' if direction=='B' else 'B',-D(15))
        view=summary.view();average=D(view['average_exact'])
        for i,amount in enumerate(view['dynamic'],13):
            assert amount==int((average*D(i)/10).quantize(D(1),rounding=ROUND_HALF_UP))
        assert min(view['dynamic'])>200
        choice=selected_view(view['count_dynamic'],view['dynamic'],'amount:80:12','45000')
        assert choice['capacity']==int(D(45000)//D(view['dynamic'][-1]))

with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as directory:
    c=boot(directory)
    try:
        c.modification.set_b9(True,'15');c.append_virtual('10000')
        for _ in range(29):c.record('P' if DIRECTION=='B' else 'B','15')
        before=c.snapshot();raw=list(c.ledger.store.db.execute('SELECT id,payload,state,valid FROM events ORDER BY id'))
        assert min(before['modification']['current']['dynamic'])>200
        for index in range(13):
            c.modification.set('dynamic.choice','amount:80:'+str(index))
            after=c.snapshot()
            assert after['funds']==before['funds']
            assert after['virtual']==before['virtual']
            assert raw==list(c.ledger.store.db.execute('SELECT id,payload,state,valid FROM events ORDER BY id'))
        saved=c.snapshot();c.close(False);c.workspace.audit.close();c=boot(directory)
        reopened=c.snapshot()
        for side in ('current','history'):
            assert reopened['modification'][side]['dynamic']==saved['modification'][side]['dynamic']
        assert reopened['funds']==before['funds']
    finally:
        if not c.closed:c.close(False)
        c.workspace.audit.close()
print('LATEST54_THIRTEEN_UNCAPPED_MULTIPLIERS_AND_REPLAY_PASSED',DIRECTION)

