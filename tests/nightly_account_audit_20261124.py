"""Direction-aware synthetic real/virtual account audit; no user data."""
import sys,tempfile,json
from pathlib import Path
from decimal import Decimal as D
sys.path[:0]=[str(Path.cwd()),str(Path.cwd()/'core')]
from desktop_app import boot
from edition import NAME,DIRECTION
loss='P' if DIRECTION=='B' else 'B'
with tempfile.TemporaryDirectory(prefix='81858-account-audit-',ignore_cleanup_errors=True) as folder:
    c=boot(folder)
    c.modification.set_b9(False,'15') # explicitly exercise the retained legacy fixture
    c.modification.set('current.goal','2000')
    for _ in range(10):c.record(loss,'50')
    v=c.snapshot();m=v['modification']['current']
    assert D(v['funds'])==D('1500'),v['funds']
    assert D(m['real'])==D('-500')
    assert D(m['auto_target'])==D('60')
    assert m['average']=='56'
    original_funds=v['funds']
    c.append_virtual('50')
    v=c.snapshot();m=v['modification']['current']
    assert D(v['funds'])==D(original_funds)
    assert D(m['manual_target'])==D('50')
    assert m['average']=='61'
    c.reset_virtual()
    v=c.snapshot();m=v['modification']['current']
    assert D(v['funds'])==D(original_funds)
    assert D(m['real_for_average'])==D('-500')
    assert m['average']=='56'
    c.record(DIRECTION,'100')
    v=c.snapshot()
    expected=D('1595') if DIRECTION=='B' else D('1600')
    assert D(v['funds'])==expected,(v['funds'],expected)
    c.close(False)
print(json.dumps({'edition':NAME,'status':'passed','checks':['ten losses settle real cash correctly','automatic and manual virtual targets update weighted loss without changing real cash','virtual-only restart preserves actual losses and real cash','banker95/player100 winning payout preserved']},ensure_ascii=False))
