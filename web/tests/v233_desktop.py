# 233：对照电脑版241：预盈（本回合／历史分开）、B9 开关与起始注、B9 逐节点明细、虚拟追加管理（改单笔、删除、改手动总额）。
# 在 v240_desktop.py（230）的随机操作上再加这些操作。
# 电脑版代码位置：环境变量 DESKTOP（默认本仓库根目录）。随机记录并随时开关自动追加、手动虚拟追加、快速盈亏、存取款、结束资金回合、改自动追加。
import sys,json,random,tempfile,os
R=os.environ.get('DESKTOP') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0]=[R,os.path.join(R,'core')]
from app_controller import Controller
from decimal import Decimal as D
seed=int(sys.argv[1]); direction=sys.argv[2]; n=int(sys.argv[3])
rnd=random.Random(seed)
c=Controller(os.environ.get('OUTDIR') or tempfile.mkdtemp())
with c.ledger.store.db:
    c.ledger.store.db.execute("UPDATE modification_settings SET value=? WHERE key='direction'",(direction,))
c.modification.cache=c.modification.replay=None
c.backup_now=lambda *a,**k:None
lose='P' if direction=='B' else 'B'; win=direction
def s(x): return None if x is None else str(x)
def snap():
    v=c.snapshot(100,'庄'); m=v['modification']; cur=m['current']; his=m['history']
    return dict(S=v['state']['S'],funds=str(v['funds']),
      cur=dict(average=cur['average'],avgx=s(cur['average_exact']),dynamic=cur['dynamic'],auto=cur['auto_target'],manual=cur['manual_target'],target=cur['target'],
               ma=s(cur['manual_average']),aa=s(cur['auto_average']),on=cur['auto_enabled'],maxavg=cur['max_average'],mnum=cur['money_number'],mgoal=cur['money_goal'],
               rounds=[[r['number'],r['max_average'],r['hands']] for r in cur['money_rounds']],cd=[r['stake'] for r in cur['count_dynamic']]),
      his=dict(average=his['average'],avgx=s(his['average_exact']),dynamic=his['dynamic'],auto=his['auto_target'],target=his['target'],on=his['auto_enabled'],maxavg=his['max_average'],
               rounds=[[r['number'],r['max_average'],r['hands']] for r in his['money_rounds']]),
      cprofit=str(v['virtual']['combined_profit']),vman=str(v['virtual']['manual_added']),
      b9=[[r['count'],r['node'],str(r['addition']),str(D(r['before']).quantize(D('.01'))),None if r['target'] is None else str(D(r['target']).quantize(D('.01')))] for r in cur['b9']['rows']],
      b9on=cur['b9']['enabled'],dist=[[str(x) for x in (r['deficit'],r['addition'])] if isinstance(r,dict) else [str(x) for x in r][:2] for r in cur['distribution']],
      hdist=[[str(x) for x in (r['deficit'],r['addition'])] if isinstance(r,dict) else [str(x) for x in r][:2] for r in his['distribution']])
def rids(): return [r[0] for r in c.virtual.db.execute('SELECT request_id FROM virtual_entries ORDER BY created_ns,request_id')]
ops=[];snaps=[]
for i in range(n):
    r=rnd.random()
    try:
        if r<0.015: op=['cash',rnd.choice(['500','-300','120.5'])]; c.record(None,cash=op[1])
        elif r<0.03: op=['virt',rnd.choice(['50','100','33.33'])]; c.append_virtual(op[1])
        elif r<0.035: op=['close']; c.finish_money_round()
        elif r<0.045: op=['quick',rnd.random()<0.5,rnd.choice(['100','35.5'])]; c.adjust_quick_result(op[1],op[2])
        elif r<0.05: op=['auto',rnd.choice(['0','200','1500'])]; c.set_auto_virtual_total(op[1])
        elif r<0.058: op=['sw',rnd.random()<0.6]; c.set_auto_virtual_enabled(op[1])
        elif r<0.062: op=['goal',rnd.choice(['current','history']),rnd.choice(['1000','1500','600','2000.5'])]; c.modification.set(op[1]+'.goal',op[2])
        elif r<0.066: op=['b9',rnd.random()<0.6,rnd.choice(['15','30','7.5','100'])]; c.modification.set_b9(op[1],op[2])
        elif r<0.071:
            ids=rids()
            if not ids: raise ValueError('none')
            k=rnd.randrange(len(ids)); op=['rev',k,rnd.choice(['10','75.5','300'])]; c.revise_virtual(ids[k],op[2])
        elif r<0.075:
            ids=rids()
            if not ids: raise ValueError('none')
            ks=sorted(set(rnd.randrange(len(ids)) for _ in range(rnd.randint(1,2)))); op=['del',ks]; c.remove_virtual_entries([ids[k] for k in ks])
        elif r<0.08: op=['tot',rnd.choice(['0','80','250','1000.25'])]; c.set_virtual_total(op[2-1])
        else:
            res=lose if rnd.random()<(0.56 if (i//300)%2==0 else 0.44) else win
            stake=rnd.choice(['15','30','40','80','160','0','0.2','25.5','100'])
            op=['rec',res,stake,rnd.random()<0.01]; c.record(res,stake,op[3])
    except ValueError as e: op=['skip',str(e)]
    ops.append(op); snaps.append(snap())
json.dump({'ops':ops,'snaps':snaps},sys.stdout,ensure_ascii=False)
if os.environ.get('OUTDIR'): c.close(False)
