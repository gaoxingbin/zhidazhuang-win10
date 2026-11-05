"""Funding-cycle peak, final stake tiers, automatic/manual end and restart."""
import sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT),str(ROOT/'core')]
from desktop_app import boot
from modification_one import Summary,D
for side in ('B','P'):
 s=Summary(direction=side);s.money_tiers=['15','100','250','300']
 bad='P' if side=='B' else 'B'
 s.record(bad,'-130');assert s.money_max_average==130
 s.record(bad,'-170');assert s.money_max_average==150
 s.record(bad,'-1');assert s.money_max_average==150
 s.money_tiers=['50','300','800','1500'];s.close_money('manual')
 assert s.money_rounds[-1]['max_average']==150
 assert s.money_rounds[-1]['tiers']==['50','300','800','1500']
 assert s.money_max_average==0
 s.money_tiers=['20','40','60','80'];assert s.money_rounds[0]['tiers'][0]=='50'
 s=Summary(direction=side);s.record(bad,'-100');s.record(side,'200')
 assert s.money_rounds[0]['max_average']==100 and s.money_max_average==0
with tempfile.TemporaryDirectory() as root:
 c=boot(root)
 try:
  bad='P' if c.modification.settings()['direction']=='B' else 'B'
  c.set_tiers(['15','100','250','300'],['30','100','200','300'])
  c.record(bad,'130');c.record(bad,'170')
  assert c.snapshot()['modification']['current']['max_average']==150
  c.set_tiers(['50','300','800','1500'],['30','100','200','300'])
  c.finish_money_round()
  saved=c.snapshot()['modification']['current']['money_rounds'][0]
  assert saved['max_average']==150 and saved['tiers']==['50','300','800','1500']
  c.set_tiers(['20','40','60','80'],['30','100','200','300'])
  assert c.snapshot()['modification']['current']['money_rounds'][0]==saved
  c.modification.set('current.goal','9000')
  assert c.snapshot()['modification']['current']['money_rounds'][0]==saved
  c.close(False);c.workspace.audit.close();c=boot(root)
  assert c.snapshot()['modification']['current']['money_rounds'][0]==saved
  assert c.snapshot()['modification']['current']['max_average']==0
  c.record(bad,'100');assert c.snapshot()['modification']['current']['max_average']>0
 finally:
  if not c.closed:c.close(False)
  c.workspace.audit.close()
# The displayed average and recorded peak use the same ROUND_HALF_UP integer.
# An obsolete cached peak must not contaminate the current funding cycle.
for side in ('B','P'):
 with tempfile.TemporaryDirectory() as root:
  c=boot(root)
  try:
   bad='P' if side=='B' else 'B'
   if c.modification.settings()['direction']!=side:
    # The installed edition is configured with its own fixed direction.
    continue
   c.record(bad,'74.49')
   first=c.snapshot()['modification']['current']
   assert first['average']=='74' and first['max_average']==74
   c.record(bad,'74.51')
   second=c.snapshot()['modification']['current']
   assert second['average']=='75' and second['max_average']==75
   db=c.ledger.store.db
   with db:
    db.execute("UPDATE money_average_observed SET peak=7610 WHERE side='current' AND start_count=0")
   c.modification.cache=None
   c.modification.replay=None
   repaired=c.snapshot()['modification']['current']
   assert repaired['max_average']==75, 'PEAK_STALE_OBSERVATION: stale 7610 was reused'
   assert db.execute("SELECT peak FROM money_average_observed WHERE side='current' AND start_count=0").fetchone()[0]==75
   c.finish_money_round()
   history=c.snapshot()['modification']['current']
   assert history['money_rounds'][-1]['max_average']==75
   assert history['max_average']==0
   # A manual addition before the new funding cycle's first hand is not
   # itself a valid observed hand in that new funding cycle.
   c.append_virtual('1000')
   assert c.snapshot()['modification']['current']['max_average']==0
  finally:
   if not c.closed:c.close(False)
   c.workspace.audit.close()

print('LATEST29_MAX_AVERAGE_PEAK_TIERS_REOPEN_PASSED')
