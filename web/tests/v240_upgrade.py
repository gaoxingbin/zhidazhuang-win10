# 230：旧账本升级对照。第一段用电脑版221（DESKTOP=仓库根目录）记录，第二段用电脑版240（DESKTOP=240代码）打开同一个数据夹接着记。
# 用法：python3 v240_upgrade.py 种子 方向 口数 数据夹 1|2
import sys,json,random,os
R=os.environ.get('DESKTOP'); sys.path[:0]=[R,os.path.join(R,'core')]
from app_controller import Controller
seed=int(sys.argv[1]); direction=sys.argv[2]; n=int(sys.argv[3]); root=sys.argv[4]; phase=sys.argv[5]
rnd=random.Random(seed*10+int(phase))
c=Controller(root)
if phase=='1':
    with c.ledger.store.db: c.ledger.store.db.execute("UPDATE modification_settings SET value=? WHERE key='direction'",(direction,))
    c.modification.cache=c.modification.replay=None
c.backup_now=lambda *a,**k:None
lose='P' if direction=='B' else 'B'; win=direction
def snap():
    m=c.snapshot(100,'庄')['modification']; cur=m['current']; his=m['history']
    return dict(S=c.snapshot(100,'庄')['state']['S'],avg=cur['average'],his=his['average'],auto=cur['auto_target'],hauto=his['auto_target'],on=cur.get('auto_enabled'),
                maxavg=cur['max_average'],rounds=[[r['number'],r['max_average']] for r in cur['money_rounds']],hrounds=[[r['number'],r['max_average']] for r in his['money_rounds']])
ops=[];snaps=[snap()] if phase=='2' else []
for i in range(n):
    r=rnd.random()
    try:
        if r<0.03: op=['virt',rnd.choice(['50','100','33.33'])]; c.append_virtual(op[1])
        elif r<0.04: op=['close']; c.finish_money_round()
        elif r<0.045 and phase=='2': op=['sw',rnd.random()<0.6]; c.set_auto_virtual_enabled(op[1])
        else:
            res=lose if rnd.random()<(0.56 if (i//300)%2==0 else 0.44) else win
            op=['rec',res,rnd.choice(['15','30','40','80','160','0.2','25.5']),False]; c.record(res,op[2],False)
    except ValueError as e: op=['skip',str(e)]
    ops.append(op)
    if phase=='2': snaps.append(snap())
c.close(False)
json.dump({'ops':ops,'snaps':snaps},sys.stdout)
