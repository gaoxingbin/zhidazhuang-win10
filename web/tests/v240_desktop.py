# 230：对照电脑版240（平均负只算真实输赢、虚拟利润自动追加开关）。
# 电脑版代码位置：环境变量 DESKTOP（默认本仓库根目录）。随机记录并随时开关自动追加、手动虚拟追加、快速盈亏、存取款、结束资金回合、改自动追加。
import sys,json,random,tempfile,os
R=os.environ.get('DESKTOP') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0]=[R,os.path.join(R,'core')]
from app_controller import Controller
seed=int(sys.argv[1]); direction=sys.argv[2]; n=int(sys.argv[3])
rnd=random.Random(seed)
c=Controller(tempfile.mkdtemp())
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
      cprofit=str(v['virtual']['combined_profit']))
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
        else:
            res=lose if rnd.random()<(0.56 if (i//300)%2==0 else 0.44) else win
            stake=rnd.choice(['15','30','40','80','160','0','0.2','25.5','100'])
            op=['rec',res,stake,rnd.random()<0.01]; c.record(res,stake,op[3])
    except ValueError as e: op=['skip',str(e)]
    ops.append(op); snaps.append(snap())
json.dump({'ops':ops,'snaps':snaps},sys.stdout,ensure_ascii=False)
