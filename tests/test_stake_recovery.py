"""Recovery examples, cent settlement, six independent endpoints and ledger replay."""
import sys, tempfile, random
from pathlib import Path
from decimal import Decimal as D, ROUND_HALF_UP
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT),str(ROOT/'core')]
from stake_recovery import Recovery, boundary, RATES
from desktop_app import boot

assert RATES==(90,80,70,60,50,40)
assert [boundary(n,80) for n in (20,21,22,23)]==[4,4,4,5]
assert boundary(25,90)==2  # 22.5 rounds UP to23, rather than banker's rounding.
r=Recovery();r.observe(19,True)
assert all(x['state']=='layout' for x in r.rows(19,1000))
r.observe(20,True)
assert [x['remaining'] for x in r.rows(20,1000)]==[18,16,14,12,10,8]
assert r.rows(20,1000)[1]['stake']=='65.79'
for n in (21,22,23):r.observe(n,True)
assert r.endpoints[80]==5
r.observe(22,False)
assert r.rows(22,1100)[1]['remaining']==17
r.observe(21,False)
assert r.rows(21,1000)[1]['remaining']==16
# A loss after a recovery uses the latest current deficit (not historical maximum).
r.observe(22,True);assert r.endpoints[80]==4
# A tie never invokes observe, and repeatedly reading quotes cannot mutate state.
before=(dict(r.endpoints),r.origin)
for _ in range(3):r.rows(22,1000)
assert before==(r.endpoints,r.origin)
assert r.rows(4,10)[1]['state']=='boundary'
assert r.rows(4,0)[1]['state']=='recovered'
r.observe(0,False);assert not r.endpoints

# Independently verify that each displayed wager pays at least need/remaining,
# and reaches zero at its fixed endpoint during an uninterrupted win sequence.
for rate in RATES:
 for start in (20,21,22,23,25,100):
  r=Recovery();r.observe(start,True);need=D('1000');end=r.endpoints[rate]
  for deficit in range(start,end,-1):
   row=next(x for x in r.rows(deficit,need) if x['rate']==rate)
   stake=D(row['stake']);net=(stake*D('.95')).quantize(D('.01'),rounding=ROUND_HALF_UP)
   assert net+D('.005')>=need/D(deficit-end)
   need-=net;r.observe(deficit-1,False)
  assert abs(need)<=D('.01'),(rate,start,need)

with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as directory:
 c=boot(directory);c.modification.set_b9(False,'15')
 for _ in range(23):c.record('P','15')
 for _ in range(2):c.record('B','15')
 snap=c.snapshot();quotes=snap['modification']['current']['stake_dynamic']
 assert quotes[1]['boundary']==5 and quotes[1]['remaining']==16
 raw=list(c.ledger.store.db.execute('SELECT id,payload,state,valid FROM events ORDER BY id'))
 funds=snap['funds'];old_dynamic=snap['modification']['current']['dynamic']
 # A tie and repeated snapshots preserve both kinds of hints and the real ledger.
 c.record('T','999');assert c.snapshot()['modification']['current']['stake_dynamic']==quotes
 assert c.snapshot()['funds']==funds
 assert c.snapshot()['modification']['current']['dynamic']==old_dynamic and len(old_dynamic)==13
 assert list(c.ledger.store.db.execute('SELECT id,payload,state,valid FROM events ORDER BY id'))==raw
 c.modification.cache=None;c.modification.replay=None
 assert c.snapshot()['modification']['current']['stake_dynamic']==quotes
 c.close(False);c.workspace.audit.close();c=boot(directory)
 assert c.snapshot()['modification']['current']['stake_dynamic']==quotes
 c.record('P','15')
 assert c.snapshot()['modification']['current']['stake_dynamic'][1]['boundary']==4
 # Deterministic mixed outcomes verify incremental replay equals full replay.
 rng=random.Random(81858)
 for i in range(400):
  c.record('B' if rng.random()<.49 else 'P',str(10+i%9))
 expected=c.snapshot()['modification']['current']['stake_dynamic']
 c.modification.cache=None;c.modification.replay=None
 assert c.snapshot()['modification']['current']['stake_dynamic']==expected
 c.close(False);c.workspace.audit.close()
print('PASS: six recovery tiers, round-half-up, win/loss boundaries, cents, ties, restart and mixed replay')
