"""Synthetic acceptance for user-confirmed three-account making-profit contract."""
from pathlib import Path
from decimal import Decimal
import sys,tempfile

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'core'))
from app_controller import Controller

source=(ROOT/'desktop_app.py').read_text(encoding='utf-8')
assert "'本回合账户资产：'+view['funds']" in source
assert "初始账户资产：'+v['initial']" in source
assert "虚拟做盘资产：'+v['assets']" in source
assert "本回合虚拟追加：'+v['target']" in source
assert "账户回合实盈亏：'+str(s['I'])" in source
assert "做盘虚拟盈亏：'+v['profit']" in source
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
        # Dell scenario: 11 P losses of 20, 250 target, then edit / clear.
        # This is a SEPARATE synthetic DB, not user's actual eleven hands.
        with tempfile.TemporaryDirectory(prefix='zdb-dell-virtual-') as testfolder:
            other=Controller(Path(testfolder)/'fixtures')
            try:
                for i in range(11):other.record('P','20')
                old=other.append_virtual('250')
                ref=other.virtual.rows()[0]['request_id']
                assert Decimal(old['virtual']['profit'])==Decimal('-470')
                assert Decimal(old['virtual']['assets'])==Decimal('1530')
                assert Decimal(old['funds'])==Decimal('1780')
                assert Decimal(old['display']['current']['average'])==Decimal('-42.73')
                # The what-if totals: winning 100 banker = +95, losing = -100.
                next_view=other.snapshot(100,'庄')
                assert Decimal(next_view['strategy_state']['I'])+Decimal(next_view['display']['preview']['B9'])==Decimal('-375')
                assert Decimal(next_view['strategy_state']['I'])-Decimal('100')==Decimal('-570')
                other.set_virtual_total('600')
                updated=other.snapshot()
                assert Decimal(updated['virtual']['target'])==Decimal('600')
                assert Decimal(updated['virtual']['profit'])==Decimal('-820')
                assert Decimal(updated['virtual']['assets'])==Decimal('1180')
                assert Decimal(updated['funds'])==Decimal('1780')
                assert updated['state']['S']==11
                assert Decimal(updated['display']['current']['average'])==Decimal('-74.55')
                # Rewriting the total is NOT an extra 600 on top of existing 250.
                assert len(other.virtual.rows())==1 and other.virtual.rows()[0]['request_id']==ref
                cleared=other.set_virtual_total(0)
                assert Decimal(cleared['virtual']['target'])==0
                assert Decimal(cleared['virtual']['profit'])==Decimal('-220')
                assert Decimal(cleared['virtual']['assets'])==Decimal('1780')
                assert Decimal(cleared['display']['current']['average'])==Decimal('-20.00')
                assert Decimal(cleared['funds'])==Decimal('1780')
                assert len(other.virtual.rows())==0
                other.append_virtual('200')
                rid=other.virtual.rows()[0]['request_id']
                revised=other.revise_virtual(rid,'350')
                assert Decimal(revised['virtual']['target'])==Decimal('350')
                assert Decimal(revised['virtual']['assets'])==Decimal('1430')
                other.append_virtual('50')
                assert Decimal(other.snapshot()['virtual']['target'])==Decimal('400')
                all_ids=[v['request_id'] for v in other.virtual.rows()]
                deleted=other.remove_virtual_entries(all_ids)
                assert Decimal(deleted['virtual']['target'])==0
                assert Decimal(deleted['funds'])==Decimal('1780')
                assert deleted['state']['S']==11
            finally:
                other.close(False)
                other.workspace.audit.close()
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
        c.workspace.audit.close()
