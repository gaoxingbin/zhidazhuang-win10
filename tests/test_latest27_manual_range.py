"""Read-only B/P range and persistent manual capital-cycle boundaries."""
import tempfile,sys
from pathlib import Path
from decimal import Decimal as D
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'core')]
from interval_selection import summarize,report
from desktop_app import boot

rows=[dict(id=1,count=5,profit='-100'),dict(id=2,count=6,profit='47.50'),dict(id=3,count=7,profit='-20'),dict(id=4,count=8,profit='50.00')]
s=summarize(rows)
assert (s['start'],s['end'],s['count'])==(5,8,4)
assert (s['profit'],s['win_total'],s['win_average'])==(D('-22.50'),D('97.50'),D('48.75'))
assert (s['loss_total'],s['loss_average'],s['mean'])==(D(-120),D(-60),D('-5.625'))
assert '区间真实净盈亏：-22.50' in report(s)
assert '平均每赢一口：+48.75' in report(s)
assert '平均每输一口：-60.00' in report(s)
nonconsecutive=summarize(rows[::2])
assert not nonconsecutive['is_contiguous'] and nonconsecutive['count']==2
assert summarize([rows[1]])['win_average']==D('47.50')
assert summarize([rows[0]])['win_average'] is None
for direction in ('B','P'):
    with tempfile.TemporaryDirectory(prefix='manual-money-81858-') as root:
        controller=boot(root)
        try:
            adverse='P' if direction=='B' else 'B'
            # The persisted direction follows this edition, independent of UI symbol swap.
            # Test using installed B/P strategy as created; both behave symmetrically.
            real_direction=controller.modification.settings()['direction']
            adverse='P' if real_direction=='B' else 'B'
            for _ in range(6):controller.record(adverse,'100')
            controller.append_virtual('1000')
            before=controller.snapshot()
            assert D(before['modification']['current']['max_assets'])==600
            assert D(before['modification']['current']['money_goal'])>=1000
            real_balance=before['funds']
            original_state=before['state']
            controller.finish_money_round()
            after=controller.snapshot()
            assert after['state']==original_state and after['funds']==real_balance
            c=after['modification']['current']
            assert D(c['max_assets'])==0 and D(c['money_profit'])==0 and D(c['money_goal'])==0
            assert c['money_hands']==0 and c['money_rounds'][-1]['type']=='manual'
            assert D(c['money_rounds'][-1]['max_assets'])==600
            assert D(c['money_rounds'][-1]['unrecovered_goal'])>0
            assert after['state']['S']==6 and after['state']['F']==before['state']['F']
            assert controller.modification.db.execute('SELECT count(*) FROM money_manual_closures').fetchone()[0]==1
            try:controller.finish_money_round()
            except ValueError:pass
            else:raise AssertionError('Must not close the same hand twice')
            controller.record(adverse,'20')
            second=controller.snapshot()['modification']['current']
            assert D(second['max_assets'])==20
            assert second['money_hands']==1
            assert D(second['money_rounds'][-1]['max_assets'])==600
            controller.close(False)
            controller.workspace.audit.close() # release Windows audit file lock before reopening
            controller=boot(root)
            restored=controller.snapshot()['modification']['current']
            assert restored['money_hands']==1 and D(restored['max_assets'])==20
            assert restored['money_rounds'][-1]['type']=='manual'
            assert controller.self_check(True)['status']=='passed'
        finally:
            if not controller.closed:controller.close(False)
            controller.workspace.audit.close()
print('LATEST27_MANUAL_MONEY_CYCLE_AND_BP_RANGE_PASSED')
