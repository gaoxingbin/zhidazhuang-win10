import sys,tempfile
from pathlib import Path
from decimal import Decimal as D
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'core'),str(Path(__file__).resolve().parents[1])]
from desktop_app import boot
from profit_plan import plan,strategy
from dynamic_controls import interval
p=plan(2000)
assert p['start']==30 and p['tiers']==[30,200,400,500]
assert [r['extra'] for r in p['rows']]==[20,40,140,2000]
with tempfile.TemporaryDirectory() as root:
 c=boot(root);c.set_profit_goal(1000)
 for n,bet in [(5,15),(5,17),(5,19),(5,D('23.67'))]:
  for _ in range(n):v=c.record('P',str(bet))
 assert D(str(v['state']['I']))==D('-373.35'),v['state']
 data=v['display']['current']
 assert data['average']==74 and data['levels']==[90,120,150,230],data
 before=(v['state'],v['funds'])
 c.set_profit_goal(2000);v=c.snapshot()
 assert (v['state'],v['funds'])==before
 c.close(False)
 c=boot(root);assert c.profit_goal()=='2000';c.close(False)
state={'I':-D('10000'),'F':-20,'K':0,'L':0,'S':20,'_weighted':True}
assert interval(state,[15,100,200,250],True)['levels']==[600,750,1000,230]
print('PASS: proportional plan, 20-loss example, real-ledger invariance, persistence, uncapped four tiers')
