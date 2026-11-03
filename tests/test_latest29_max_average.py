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
print('LATEST29_MAX_AVERAGE_PEAK_TIERS_REOPEN_PASSED')
