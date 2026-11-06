"""Both actual directions: proportional B9 targets/caps and 120-hand saved ledger."""
import sys,tempfile
from pathlib import Path
from decimal import Decimal as D
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT),str(ROOT/'core')]
from b9_plan import dynamic,nodes
from modification_one import Summary,net
from desktop_app import boot
from edition import DIRECTION
for side in ('B','P'):
 for stake,total,ceiling,cap in [('15','1100','130','200'),('30','2200','260','400'),('45','3300','390','600'),('50','3666.67','433.3333333333333333333333333','666.67'),('60','4400','520','800'),('70','5133.33','606.6666666666666666666666667','933.33')]:
  stake=D(stake);s=Summary(direction=side,b9_enabled=True,b9_stake=stake)
  assert sum((v for _,v in nodes(stake)),D(0))==D(total)
  assert all(D(str(x))==D(cap) for x in dynamic(D(1000000),stake))
  bad='P' if side=='B' else 'B'
  for _ in range(1000):s.record(bad,-stake)
  assert s.weighted_average()+D('1e-22')>=D(ceiling)
  assert max(D(str(x)) for x in s.view()['dynamic'])<=D(cap)
  assert len(s.b9_rows)==98
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as root:
 c=boot(root);bad='P' if DIRECTION=='B' else 'B'
 c.modification.set_b9(True,'60')
 for _ in range(120):c.record(bad,'60')
 snap=c.snapshot();v=snap['modification']['current'];h=snap['modification']['history']
 assert v['b9']['enabled'] and D(v['b9']['stake'])==60
 assert D(v['auto_target'])==D(h['auto_target'])
 assert D(v['average_exact'])>=520 and max(D(str(x)) for x in v['dynamic'])<=800
 assert D(snap['funds'])==D(2000)-120*60
 c.close(False);c.workspace.audit.close();c=boot(root)
 assert c.snapshot()['modification']['current']==v
 c.close(False);c.workspace.audit.close()
print('LATEST32_B6_SCALED_CAP_BOTH_DIRECTIONS_PASSED',DIRECTION)
