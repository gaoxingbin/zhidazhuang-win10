# 235：对照电脑版241「时薪及口数」：每小时口数、结束计时回合（clock）、时薪阶段（wage.segments）与综合时薪。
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
    m=c.snapshot(100,'庄')['modification']
    return dict(clock=[[r['number'],r['count'],r['rate'],r['ended'],None if r['time'] is None else [r['time']['hours'],r['time']['minutes'],r['time']['hours_decimal']]] for r in m['clock']],
      wages=[[w['after'],w['rate'],w['count'],w['profit'],w['hours'],w['hourly']] for w in m['wages']],
      total=[m['wage_total'][k] for k in ('count','profit','hours','hourly')])
ops=[];snaps=[]
for i in range(n):
    r=rnd.random()
    try:
        if r<0.02: op=['crate',rnd.choice(['60','45','72.5','','0','abc','030'])]; c.modification.set('clock.rate',op[1])
        elif r<0.035: op=['cend',rnd.choice(['60','50','',None])]; (c.modification.set('clock.rate',op[1]) if op[1] is not None else None); c.modification.finish_clock()
        elif r<0.05: op=['wage',rnd.choice(['60','80','60','33.3','0'])]; c.modification.set('wage.rate',op[1])
        elif r<0.06: op=['quick',rnd.random()<0.5,rnd.choice(['100','35.5'])]; c.adjust_quick_result(op[1],op[2])
        elif r<0.07: op=['tie']; c.record('T','0')
        else:
            res=lose if rnd.random()<0.5 else win
            op=['rec',res,rnd.choice(['15','30','40','0','0.2','25.5'])]; c.record(res,op[2])
    except ValueError as e: op=['skip',op,str(e)]
    ops.append(op); snaps.append(snap())
json.dump({'ops':ops,'snaps':snaps},sys.stdout,ensure_ascii=False)
