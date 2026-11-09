"""40 observations: funding boundaries, selected-tier capacity, durable settings and replay."""
from pathlib import Path
import sys,tempfile,json,importlib.util,random
from decimal import Decimal as D
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT),str(ROOT/'core')]
from modification_one import Summary,net
from count_dynamic import selected_view
from desktop_app import boot
# A favorable peak must never conceal a smaller adverse peak.
for direction in ['B','P']:
 s=Summary(direction=direction);s.virtual(D('10000'))
 win=direction;lose='P' if direction=='B' else 'B'
 for result in [win]*10+[lose]*13:s.record(result,net(result,'15',direction))
 assert s.money_max_downwind==-3 and s.money_max_upwind==10
 s.close_money('manual');row=s.money_rounds[-1]
 assert (row['max_downwind'],row['max_upwind'],row['hands'],row['type'])==(3,10,23,'manual')
 assert s.money_max_downwind==s.money_max_upwind==0 and s.view()['money_hands']==0
 s.record(lose,-D('15'));assert s.money_max_downwind==-1 and s.view()['money_hands']==1
s=Summary();s.virtual(D('50'));s.record('P',-D('10'));s.record('B',D('60'))
assert s.money_rounds[-1]['type']=='automatic' and s.money_rounds[-1]['max_downwind']==1
# Capacity uses the selected dynamic amount and exact cents after virtual additions.
for choice in ['count:90:0','count:40:0','amount:80:0','amount:80:12']:
 s=Summary(dynamic_choice=choice);s.reserve_budget=D('45000');s.virtual(D('10000'))
 peak=None
 for i in range(30):
  s.record('P',-D('15.25'));v=s.view()
  expected=selected_view(v['count_dynamic'],v['dynamic'],choice,v['reserve']['remaining'])['capacity']
  if expected is not None:peak=max(expected,peak if peak is not None else expected)
  assert s.money_max_capacity==peak
 if peak is not None:
  basis=s.money_max_capacity_details
  assert peak==int(D(basis['remaining'])//D(basis['stake'])) and basis['choice']==choice
 s.close_money('manual');assert s.money_rounds[-1]['max_capacity']==peak
# SQLite: selector history, reopening, backup restore and history corrections.
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as root:
 c=boot(root)
 try:
  c.modification.set_reserve_budget('45000');c.modification.set('dynamic.choice','amount:80:0')
  for _ in range(25):c.record('P' if __import__('edition').DIRECTION=='B' else 'B','15.25')
  before=c.snapshot();raw=list(c.ledger.store.db.execute('SELECT id,payload,state,valid FROM events ORDER BY id'))
  c.modification.set('dynamic.choice','amount:80:12');after=c.snapshot()
  assert before['funds']==after['funds'] and raw==list(c.ledger.store.db.execute('SELECT id,payload,state,valid FROM events ORDER BY id'))
  for _ in range(3):c.record('P' if __import__('edition').DIRECTION=='B' else 'B','15.25')
  c.finish_money_round();closed=c.snapshot()['modification']['current']['money_rounds'][-1]
  assert closed['hands']==28 and closed['max_downwind']==28 and closed['max_capacity'] is not None
  c.modification.set('dynamic.choice','count:40:0')
  assert c.snapshot()['modification']['current']['money_rounds'][-1]==closed,'Later tier changes cannot rewrite closed peaks'
  c.modification.cache=None;c.modification.replay=None
  assert c.snapshot()['modification']['current']['money_rounds'][-1]==closed
  c.close(False);c.workspace.audit.close();c=boot(root)
  assert c.snapshot()['modification']['current']['money_rounds'][-1]==closed
  archive=c.backup_now();assert archive['verification']['status']=='passed'
  c.close(False);c.workspace.restore_backup(archive['path']);c.workspace.audit.close();c=boot(root)
  assert c.snapshot()['modification']['current']['money_rounds'][-1]==closed
  assert c.ledger.store.db.execute('SELECT COUNT(*) FROM dynamic_choice_changes').fetchone()[0]>=3
 finally:
  if not c.closed:c.close(False)
  c.workspace.audit.close()
# Upgrade from 38: never invent previously unrecorded selected-tier history.
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as root:
 c=boot(root)
 try:
  for _ in range(25):c.record('P' if __import__('edition').DIRECTION=='B' else 'B','15')
  c.ledger.store.db.execute('DROP TABLE dynamic_choice_changes');c.ledger.store.db.commit()
  c.close(False);c.workspace.audit.close();c=boot(root)
  v=c.snapshot()['modification']['current'];assert v['money_capacity_partial'] is True
  assert v['money_max_capacity'] is None,'Unknown budget must not create a fictional capacity'
  c.modification.set_reserve_budget('45000');c.modification.set('dynamic.choice','amount:80:0')
  v=c.snapshot()['modification']['current'];assert v['money_max_capacity'] is not None and v['money_capacity_partial']
  c.finish_money_round();assert c.snapshot()['modification']['current']['money_rounds'][-1]['capacity_partial']
 finally:
  if not c.closed:c.close(False)
  c.workspace.audit.close()
print('LATEST40_FUNDING_STATISTICS_REPLAY_BACKUP_AND_UPGRADE_PASSED')
