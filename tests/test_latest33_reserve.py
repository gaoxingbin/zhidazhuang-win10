"""Real funding-cycle capacity: virtual money, BP resets, cash and persistence are independent."""
import sys,tempfile,json
from pathlib import Path
from decimal import Decimal as D
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT),str(ROOT/'core')]
from available_stakes import available_stakes,budget_value
from modification_one import Summary
from desktop_app import boot
from edition import DIRECTION
assert available_stakes('45000','-6000',-100)=={'total':'45000.00','remaining':'39000.00','real_average':'60.00','capacity':650,'deficit':100,'real_loss':'6000.00'}
assert available_stakes('45000','-3000',-100)['real_average']=='30.00'
assert available_stakes(None,'-6000',-100)['capacity'] is None
for real,diff in [('0',0),('10',1),('-10',0),('-10',2)]:assert available_stakes('45000',real,diff)['capacity'] is None
assert available_stakes('500','-6000',-100)['remaining']=='0.00'
assert available_stakes('500','-6000',-100)['capacity']==0
# Never divide by a rounded displayed average: remaining10/real average1/3=30.
assert available_stakes('11','-1',-3)['capacity']==30
for invalid in ('-1','NaN','Infinity','1.001','1000000001'):
 try:budget_value(invalid)
 except ValueError:pass
 else:raise AssertionError(invalid)
for side in ('B','P'):
 s=Summary(direction=side,reserve_budget=D(45000));bad='P' if side=='B' else 'B'
 for _ in range(100):s.record(bad,'-60')
 before=s.view()['reserve'];assert before['capacity']==650
 s.virtual('9000');assert s.view()['reserve']==before
 # A BP-only restart is presentation state; funding cash and deficit are unchanged.
 s.diff=0;s.real=D(0);s.real_for_average=D(0);s.target=D(0);s.manual_target=D(0);s.auto_target=D(0);s.reached=set()
 assert s.view()['reserve']==before
 s.close_money('manual');assert s.view()['reserve']['total']=='39000.00' and s.money_diff==0
 assert s.view()['reserve']['capacity'] is None
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as root:
 c=boot(root);bad='P' if DIRECTION=='B' else 'B'
 try:
  c.modification.set_reserve_budget('45000')
  for _ in range(100):c.record(bad,'60')
  v=c.snapshot();r=v['modification']['current']['reserve'];assert r['capacity']==650 and r['real_average']=='60.00'
  signature=(v['funds'],v['state'],c.chart('funds'),list(c.ledger.store.db.execute('SELECT * FROM events')))
  c.append_virtual('1000');assert c.snapshot()['modification']['current']['reserve']==r
  c.modification.set_reserve_budget('46000');r2=c.snapshot()['modification']['current']['reserve'];assert r2['remaining']=='40000.00' and r2['capacity']==666
  now=c.snapshot();assert (now['funds'],now['state'],c.chart('funds'),list(c.ledger.store.db.execute('SELECT * FROM events')))==signature
  c.close(False);c.workspace.audit.close();c=boot(root);assert c.snapshot()['modification']['current']['reserve']==r2
  archive=c.backup_now();assert archive['verification']['status']=='passed'
  c.close(False);c.workspace.restore_backup(archive['path']);c.workspace.audit.close();c=boot(root);assert c.snapshot()['modification']['current']['reserve']==r2
  c.finish_money_round();n=c.snapshot()['modification']['current']['reserve'];assert n['total']=='40000.00' and n['capacity'] is None
 finally:
  if not c.closed:c.close(False)
  c.workspace.audit.close()
print('LATEST33_B7_REAL_LOSS_CAPACITY_PASSED',DIRECTION)
