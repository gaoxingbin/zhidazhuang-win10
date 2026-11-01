"""Regression: maximum real capital drawdown, not a virtual accounting balance."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'core')]
from decimal import Decimal as D
from modification_one import Summary,net

for direction in ('B','P'):
    adverse='P' if direction=='B' else 'B'
    s=Summary(direction=direction,goal=D(1000))
    s.virtual(4300)
    assert D(s.view()['max_assets'])==D(0)
    s.record(adverse,D(-100))
    assert D(s.view()['max_assets'])==D(100)
    s.record(direction,net(direction,D(50),direction))
    assert D(s.view()['max_assets'])==D(100)
    s.virtual(200)
    assert D(s.view()['max_assets'])==D(100),'Virtual additions are not real cash drawdown'
    s.record(adverse,D(-80))
    assert D(s.view()['max_assets'])==D(132.5 if direction=='B' else 130)
    # Reproduce user's 62 losing-hand example: max actual cash loss 3317,
    # irrespective of an additional fictitious target.
    scenario=Summary(direction=direction,goal=D(1000))
    for amount in [D('.10'),D(3286),D(25)]+[D('.10')]*59:
        scenario.record(adverse,-amount)
    assert scenario.count==62
    assert D(scenario.view()['max_assets'])==D(3317)
    scenario.virtual(3200)
    assert D(scenario.view()['max_assets'])==D(3317)
    scenario.record(direction,net(direction,D(349),direction))
    scenario.record(adverse,D('-.10'))
    assert D(scenario.view()['max_assets'])==D(3317),'Recovery cannot erase earlier peak'
    t=Summary(direction=direction)
    t.record(adverse,D(-100))
    t.virtual(5)
    t.record(direction,net(direction,D(200),direction))
    assert t.money_rounds[0]['max_assets']=='100'
    assert D(t.view()['max_assets'])==D(0),'New money round resets current maximum'
print('LATEST26_MAX_REAL_DRAWNDOWN_PASSED')
