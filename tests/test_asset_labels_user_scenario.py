"""Synthetic acceptance for user-confirmed three-account making-profit contract."""
from pathlib import Path
from decimal import Decimal
import sys,tempfile

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'core'))
from app_controller import Controller

source=(ROOT/'desktop_app.py').read_text(encoding='utf-8')
assert "'本回合账户资产 '+view['funds']" in source
assert "'初始账户资产 '+v['initial']" in source
assert "'虚拟做盘资产 '+v['assets']" in source
assert "\\n做盘实盈亏 " not in source

with tempfile.TemporaryDirectory(prefix='zdb-3accounts-new-labels-') as t:
    c=Controller(Path(t)/'test_only')
    try:
        for _ in range(20): c.record('P','20')
        s=c.snapshot()
        assert s['state']['S']==20 and s['state']['F']==-20
        assert Decimal(s['funds'])==Decimal('1600')
        assert Decimal(s['virtual']['assets'])==Decimal('1600')
        c.append_virtual('400')
        s=c.snapshot()
        assert Decimal(s['funds'])==Decimal('1600')
        assert Decimal(s['virtual']['target'])==Decimal('400')
        assert Decimal(s['virtual']['assets'])==Decimal('1200')
        assert Decimal(s['virtual']['profit'])==Decimal('-800')
        # Winning on banker pays 95%: 42.11 stake produces exactly 40.00 net.
        for _ in range(19): c.record('B','42.11')
        s=c.snapshot()
        assert s['state']['F']==-1 and Decimal(s['funds'])==Decimal('2360')
        assert Decimal(s['virtual']['target'])==Decimal('400')
        assert Decimal(s['virtual']['profit'])==Decimal('-40')
        assert Decimal(s['virtual']['assets'])==Decimal('1960')
        c.record('B','42.11')
        s=c.snapshot()
        assert s['state']['S']==40 and s['state']['F']==0
        assert Decimal(s['funds'])==Decimal('2400')
        assert Decimal(s['virtual']['assets'])==Decimal('2000')
        assert Decimal(s['virtual']['target'])==0
        assert len(c.virtual.rows())==1
        assert Decimal(c.virtual.rows()[0]['amount'])==Decimal('400')
        assert c.self_check(True)['status']=='passed'
        print('PASS: 20 player losses, add virtual 400, win 800 net as banker, real 2400, virtual 2000, virtual entry archived, new display labels')
    finally:
        c.close(False)
