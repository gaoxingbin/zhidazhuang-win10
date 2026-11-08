"""Boundary examples, all six tiers, actual settlement and replay persistence."""
import sys,tempfile
from pathlib import Path
from decimal import Decimal as D
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT),str(ROOT/'core')]
from count_dynamic import advance,quotes,boundary,RATES
from modification_one import Summary,net
from desktop_app import boot
from edition import DIRECTION

edges={}
advance(edges,20,True)
assert [edges[r] for r in RATES]==[2,4,6,8,10,12]
advance(edges,21,True);assert edges[80]==4
advance(edges,22,True);assert edges[80]==4
advance(edges,23,True);assert edges[80]==5
advance(edges,22,False)
row=next(r for r in quotes(22,'1000',edges) if r['rate']==80)
assert row['boundary']==5 and row['remaining']==17
advance(edges,21,False);assert edges[80]==5
# Every loss recalculates, even below a previous peak.
advance(edges,22,True);assert edges[80]==4
advance(edges,0,False);assert not edges
assert quotes(0,'100',{})[0]['stake'] is None
assert quotes(4,'10',{80:4})[1]['status']=='需重设目标'
assert quotes(4,'0',{80:4})[1]['status']=='已追回'

for rate in RATES:
    s=Summary()
    for _ in range(20):s.record('P','-15')
    edge=boundary(20,rate)
    while -s.diff>edge:
        r=next(r for r in s.view()['count_dynamic'] if r['rate']==rate)
        stake=D(r['stake']);s.record('B',net('B',stake))
    assert s.view()['average_need']=='0.00' or D(s.view()['average_need'])<=0

with tempfile.TemporaryDirectory() as folder:
    c=boot(folder)
    for _ in range(23):c.record('P' if DIRECTION=='B' else 'B','15')
    c.record(DIRECTION,'15')
    v=c.snapshot()['modification']['current']
    assert next(r for r in v['count_dynamic'] if r['rate']==80)['boundary']==5
    original=v['dynamic']
    c.modification.set('dynamic.choice','amount:70:12')
    assert c.snapshot()['modification']['current']['dynamic']==original
    c.close(False);c.workspace.audit.close()
    c=boot(folder)
    assert c.snapshot()['modification']['current']['count_dynamic']==v['count_dynamic']
    assert c.snapshot()['modification']['settings']['dynamic.choice']=='amount:70:12'
    c.close(False);c.workspace.audit.close()
print('LATEST35_COUNT_DYNAMIC_PASSED')
