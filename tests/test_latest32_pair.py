"""B/P proportional caps, signed settlement, configuration-only edits and upgrade preservation."""
import sys,tempfile,json
from pathlib import Path
from decimal import Decimal as D
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT),str(ROOT/'core')]
import edition
from desktop_app import boot
from b9_plan import dynamic
for direction in ('B','P'):
 edition.DIRECTION=direction;lose='P' if direction=='B' else 'B'
 for stake in ('7.50','15','30','45','50','60','70'):
  with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as root:
   c=boot(root);c.modification.set_b9(True,stake)
   for _ in range(120):c.record(lose,stake)
   before=c.snapshot();v=before['modification']['current'];cap=(D(200)*D(stake)/15).quantize(D('.01'))
   assert all(D(str(x))<=cap for x in v['dynamic'])
   assert len(v['b9']['rows'])==10
   raw=list(c.ledger.store.db.execute('SELECT id,payload,state,valid FROM events ORDER BY id'))
   cash=before['funds'];c.modification.set_b9(True,'60')
   assert c.snapshot()['funds']==cash
   assert all(D(str(x))<=800 for x in c.snapshot()['modification']['current']['dynamic'])
   assert list(c.ledger.store.db.execute('SELECT id,payload,state,valid FROM events ORDER BY id'))==raw
   c.close(False);c.workspace.audit.close();c=boot(root)
   assert c.snapshot()['modification']['current']['b9']['stake']=='60'
   c.close(False);c.workspace.audit.close()
 # Existing ledger gains no historical virtual entries on first activation.
 with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as root:
  c=boot(root);c.modification.set_b9(False,'15')
  for _ in range(35):c.record(lose,'15')
  old=c.snapshot()['modification']['current']
  c.modification.set_b9(True,'30');now=c.snapshot()['modification']['current']
  for key in ('real','target','auto_target','average_exact'):assert now[key]==old[key]
  for _ in range(5):c.record(lose,'15')
  assert [r['node'] for r in c.snapshot()['modification']['current']['b9']['rows']]==[40]
  c.close(False);c.workspace.audit.close()
print('LATEST32_B6_PAIR_SCALE_REOPEN_UPGRADE_PASSED')
