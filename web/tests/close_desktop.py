import sys, json, random
import os; R=os.environ.get('DESKTOP') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0]=[R,os.path.join(R,'core')]
from daily_close_log_102 import describe
from decimal import Decimal
rnd=random.Random(1); out=[]
for i in range(3000):
    def row(d): return dict(day='2026-11-%02d'%d, closed_at='x', balance=str(Decimal(rnd.randint(-10**6,10**7))/100), diff=rnd.randint(-30,30), money_round=rnd.choice([1,1,1,2]), weighted_average=rnd.choice([None,str(rnd.randint(1,300))]), note='')
    a,b=row(1),row(2); r=describe(b,a if rnd.random()<.95 else None)
    out.append(dict(a=a,b=b,first=r['previous_day'] is None,r={k:r[k] for k in ('balance_change','hand_change','per_hand','relation','explanation','previous_wind')}))
json.dump(out,sys.stdout,ensure_ascii=False)
