# 228：可动用注码对照。电脑版221随机记录（含快速盈亏、资金存取、虚拟追加、结束资金回合），中途设置/修改总资产，
# 每一步记下：可动用注码余额（总资产、剩余资产、真实平均输、可动用注数）、本回合最大可动用注码数及显示文字、已结束资金回合的最大可动用注数。
import sys,json,random,tempfile
import os; R=os.environ.get('DESKTOP') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0]=[R,os.path.join(R,'core')]
from app_controller import Controller
from statistics_display import capacity_text
from display_rounding import whole
seed=int(sys.argv[1]); direction=sys.argv[2]; n=int(sys.argv[3]); rnd=random.Random(seed)
c=Controller(tempfile.mkdtemp())
with c.ledger.store.db: c.ledger.store.db.execute("UPDATE modification_settings SET value=? WHERE key='direction'",(direction,))
c.modification.cache=c.modification.replay=None; c.backup_now=lambda *a,**k:None
lose='P' if direction=='B' else 'B'; win=direction
def side(m):
    r=m['reserve']
    return dict(total=r['total'],remaining=r['remaining'],avg=r['real_average'],cap=r['capacity'],avgw=whole(r['real_average']) if r['real_average'] else '—',
        maxcap=m['money_max_capacity'],partial=m['money_capacity_partial'],text=capacity_text(m['money_max_capacity'],m['money_max_capacity_details'],m['money_capacity_partial']),
        rounds=[[x['number'],x.get('max_capacity'),x.get('capacity_partial')] for x in m['money_rounds']])
ops=[];snaps=[]
for i in range(n):
    r=rnd.random()
    try:
        if r<0.03: op=['reserve',rnd.choice(['5000','800','12000.5','0','300'])]; c.modification.set_reserve_budget(op[1])
        elif r<0.05: op=['cash',rnd.choice(['500','-300'])]; c.record(None,cash=op[1])
        elif r<0.07: op=['virt',rnd.choice(['50','100','33.33'])]; c.append_virtual(op[1])
        elif r<0.08: op=['close']; c.finish_money_round()
        elif r<0.10: op=['quick',rnd.random()<0.5,rnd.choice(['100','35.5'])]; c.adjust_quick_result(op[1],op[2])
        else:
            res=lose if rnd.random()<(0.58 if (i//250)%2==0 else 0.42) else win
            op=['rec',res,rnd.choice(['15','30','40','80','0','0.2','25.5','100']),False]; c.record(res,op[2],False)
    except ValueError as e: op=['skip',str(e)]
    m=c.snapshot()['modification']; ops.append(op); snaps.append(dict(cur=side(m['current']),his=side(m['history'])))
json.dump({'ops':ops,'snaps':snaps},sys.stdout,ensure_ascii=False)
