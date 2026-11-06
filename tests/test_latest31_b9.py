"""Independent B9 example, proportional boundaries and persistent ledger replay checks."""
import sys,tempfile,json
from pathlib import Path
from decimal import Decimal as D,ROUND_CEILING
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT),str(ROOT/'core')]
from b9_plan import target,addition,dynamic,nodes
from modification_one import Summary,net
from desktop_app import boot
# Both the first20 cumulative goal and the post100 goal scale from one stake.
for base,total in [('15','1100'),('30','2200'),('45','3300'),('50','3666.67'),('60','4400'),('70','5133.33')]:
 assert sum((v for _,v in nodes(base)),D(0))==D(total)
 assert all(v>=0 for _,v in nodes(base))
# Exact screenshot examples, including denominator != downwind node.
for n,a,want in [(30,80,'56.25'),(40,85,'150'),(50,96,'0'),(60,99,'210'),(70,110,'0'),(80,114,'180'),(90,120,'281.25'),(100,125,'500')]:
 assert addition(n,75,D(a)*n,n)==D(want),(n,addition(n,75,D(a)*n,n))
assert addition(30,75,D(80)*42,42)==D('78.75')
for stake in (D(15),D(30),D(45),D(50),D(60),D(70)):
 ratio=stake/15;ceiling=130*ratio
 for node in range(30,1010,10):
  expected=75*ratio+(ceiling-75*ratio)*D(node-20)/80 if node<=100 else ceiling
  assert abs(target(node,75*ratio,stake)-expected)<D('1e-22')
  for avg in (D(0),ceiling-1,ceiling,ceiling+1):
   denominator=node+42
   want=max(D(0),expected-avg)*denominator
   want=want.quantize(D('.01'),rounding=ROUND_CEILING)
   assert abs(addition(node,75*ratio,avg*denominator,denominator,stake)-want)<=D('.01')
 assert all(D(v)<=200*ratio+D('.005') for v in dynamic(D(500),stake))
assert addition(100,150,100*100,100)==0
assert addition(110,150,100*110,110)==3300
assert addition(1010,75,100*1010,1010)==30300
# Actual engine: early4 scaled stages, all nodes to1000, no repeat after retrace.
for stake in (D(15),D(30),D(45),D(50),D(60),D(70)):
 s=Summary(b9_enabled=True,b9_stake=stake)
 for n in range(1,1001):
  old_real=s.real_for_average;old_auto=s.auto_target
  s.record('P',-stake)
  assert s.real_for_average==old_real-stake
  if n>=30 and n%10==0:
   row=s.b9_rows[-1];den=D(row['denominator']);need=old_auto-old_real+stake
   # Oracle uses captured first20 actual loss and scaled first4 targets.
   t=D(row['baseline'])+(130*stake/15-D(row['baseline']))*D(n-20)/80 if n<=100 else 130*stake/15
   want=max(D(0),t*den-need).quantize(D('.01'),rounding=ROUND_CEILING)
   assert D(row['addition'])==want
   assert s.weighted_average()+D("1e-22")>=t,(stake,n,s.weighted_average(),t)
  assert D(str(s.view()['dynamic'][0]))<=D(200)*stake/15+D('.005')
 assert len(s.b9_rows)==98
 prior=len(s.b9_rows)
 for _ in range(5):s.record('B',net('B',stake))
 for _ in range(5):s.record('P',-stake)
 assert len(s.b9_rows)==prior
# Full SQLite integration: replay, reopen, virtual totals, cash history unchanged by configuration.
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as root:
 c=boot(root)
 c.modification.set_b9(True,'30')
 for _ in range(120):c.record('P','30')
 before=c.snapshot();db=c.ledger.store.db
 raw=list(db.execute('SELECT id,payload,state,valid FROM events ORDER BY id'))
 data=before['modification']['current'];rows=data['b9']['rows'];assert len(rows)==10
 assert data['b9']['rows'][-1]['node']==120
 assert D(data['average_exact'])>=260
 assert before['funds']==str(D(2000)-120*30)
 assert D(before['modification']['history']['auto_target'])==D(data['auto_target'])
 assert before['modification']['history']['distribution']==data['distribution']
 assert all(D(str(v))<=400 for v in before['modification']['history']['dynamic'])
 c.modification.cache=None;c.modification.replay=None
 assert c.snapshot()['modification']['current']==data
 c.close(False);c.workspace.audit.close();c=boot(root)
 assert c.snapshot()['modification']['current']==data
 curves={key:c.chart(key) for key in ('funds','history_profit','history_diff','round_profit')}
 archive=c.backup_now();assert archive['verification']['status']=='passed'
 c.close(False);c.workspace.restore_backup(archive['path']);c=boot(root)
 assert c.snapshot()['modification']['current']==data
 c.modification.set_b9(False,'15')
 assert {key:c.chart(key) for key in curves}==curves
 assert list(c.ledger.store.db.execute('SELECT id,payload,state,valid FROM events ORDER BY id'))==raw
 assert c.snapshot()['modification']['current']['b9']['rows']==rows
 c.close(False);c.workspace.audit.close()
# Upgrade an old ledger: no historical B9 charge, no cash/data edits, next new node only.
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as root:
 c=boot(root);c.modification.set_b9(False,'15');c.modification.set('current.goal','2000')
 for _ in range(35):c.record('P','15')
 old=c.snapshot()['modification']['current'];db=c.ledger.store.db
 raw=list(db.execute('SELECT * FROM events ORDER BY id'))
 with db:db.execute('DROP TABLE b9_changes')
 c.close(False);c.workspace.audit.close();c=boot(root)
 now=c.snapshot()['modification']['current']
 for key in ('real','target','manual_target','auto_target','average_exact','money_rounds'):
  assert now[key]==old[key],key
 assert now['b9']['rows']==[]
 assert D(now['b9']['stake'])==30
 assert list(c.ledger.store.db.execute('SELECT * FROM events ORDER BY id'))==raw
 for _ in range(5):c.record('P','15')
 assert [r['node'] for r in c.snapshot()['modification']['current']['b9']['rows']]==[40]
 c.close(False);c.workspace.audit.close()
print('LATEST31_B9_EXAMPLES_SCALING_1000_REPLAY_REOPEN_UPGRADE_PASSED')
