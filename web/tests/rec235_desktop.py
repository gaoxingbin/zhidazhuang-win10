# 235：对照电脑版241：庄闲回归50%/100%（三种排序）、区间真实盈亏、资金回合明细表全部字段。
import sys,json,random,tempfile,os
R=os.environ.get('DESKTOP') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0]=[R,os.path.join(R,'core')]
from app_controller import Controller
seed=int(sys.argv[1]); direction=sys.argv[2]; n=int(sys.argv[3]); every=int(sys.argv[4]) if len(sys.argv)>4 else 1
rnd=random.Random(seed)
c=Controller(tempfile.mkdtemp())
with c.ledger.store.db:
    c.ledger.store.db.execute("UPDATE modification_settings SET value=? WHERE key='direction'",(direction,))
c.modification.cache=c.modification.replay=None
c.backup_now=lambda *a,**k:None
lose='P' if direction=='B' else 'B'; win=direction
def j(x): return json.loads(json.dumps(x,default=str))
def snap(i):
    m=c.snapshot(100,'庄')['modification']; S=c.snapshot(100,'庄')['state']['S']
    a=rnd.randint(1,max(1,S)); b=rnd.randint(a,max(a,S+3))
    iv=c.modification.interval(a,b)
    from downwind_recovery import Downwind
    return dict(i=i,rec=j(m['recovery']['rows']),rate=m['recovery']['rate'],iv=j(iv),mr=j(m['current']['money_rounds']),hmr=j(m['history']['money_rounds']))
ops=[];snaps=[]
for i in range(n):
    r=rnd.random()
    try:
        if r<0.015: op=['cash',rnd.choice(['500','-300','120.5'])]; c.record(None,cash=op[1])
        elif r<0.03: op=['virt',rnd.choice(['50','100','33.33'])]; c.append_virtual(op[1])
        elif r<0.04: op=['close']; c.finish_money_round()
        elif r<0.05: op=['quick',rnd.random()<0.5,rnd.choice(['100','35.5'])]; c.adjust_quick_result(op[1],op[2])
        elif r<0.055: op=['rrate',rnd.choice(['100','60','45.5','0','x'])]; c.modification.set('recovery.rate',op[1])
        elif r<0.06: op=['tie']; c.record('T','0')
        else:
            res=lose if rnd.random()<(0.56 if (i//300)%2==0 else 0.44) else win
            op=['rec',res,rnd.choice(['15','30','40','80','0','0.2','25.5']),rnd.random()<0.01]; c.record(res,op[2],op[3])
    except ValueError as e: op=['skip',op,str(e)]
    ops.append(op)
    if i%every==every-1 or i==n-1: snaps.append(snap(i))
json.dump({'ops':ops,'snaps':snaps},sys.stdout,ensure_ascii=False)
