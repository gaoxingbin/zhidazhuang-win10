"""Capital-cycle average peaks, final tiers, persisted closures and shared boundaries."""
import tempfile,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT),str(ROOT/'core')]
import desktop_app,edition
from desktop_app import boot
for direction in ('B','P'):
 edition.DIRECTION=direction
 with tempfile.TemporaryDirectory() as root:
  c=boot(root)
  with c.modification.db:c.modification.db.execute("UPDATE modification_settings SET value=? WHERE key='direction'",(direction,))
  c.modification.cache=None;c.modification.replay=None
  lose='P' if direction=='B' else 'B';win=direction
  for i,v in enumerate((15,100,250,300),1):c.controls.set_tier('current',i,v)
  c.record(lose,'130');v=c.snapshot()['modification']['current'];assert v['money_average_peak']==130,v
  c.record(lose,'170');assert c.snapshot()['modification']['current']['money_average_peak']==150
  for i,v in enumerate((50,300,800,1500),1):c.controls.set_tier('current',i,v)
  before=c.snapshot();c.finish_money_round();v=c.snapshot()['modification']['current'];r=v['money_rounds'][-1]
  assert r['max_weighted_average']==150,r
  assert list(map(int,r['tiers']))==[50,300,800,1500],r
  assert v['money_average_peak'] is None and v['money_hands']==0
  assert c.snapshot()['state']==before['state']
  for i,v in enumerate((20,40,80,160),1):c.controls.set_tier('current',i,v)
  assert c.snapshot()['modification']['current']['money_rounds'][-1]==r
  c.record(lose,'10');c.record(win,'1000')
  v=c.snapshot()['modification']['current'];assert v['money_rounds'][-1]['type']=='automatic',v
  assert v['money_rounds'][-1]['max_weighted_average'] is not None
  saved=v['money_rounds'];c.close(False);c.workspace.audit.close();c=boot(root)
  assert c.snapshot()['modification']['current']['money_rounds']==saved
  assert c.self_check(True)['status']=='passed'
  c.close(False);c.workspace.audit.close()
print('MONEY_AVERAGE_PEAK_BOTH_DIRECTIONS_PASSED')
