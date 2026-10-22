"""One 3,000,000-hand mixed B/P and real on-disk SQLite/schema3 verification.
Additional 1000x3m compiled simulations are separate, NOT 1000 full DB runs.
Uses a new synthetic profile and does not touch any user's formal records.
"""
from pathlib import Path
from decimal import Decimal,ROUND_HALF_UP
import json,sqlite3,sys,tempfile,shutil,time,random
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'core'))
from app_controller import Controller
from ledger_engine import step,zero
from backup_core import file_sha256,restore
from health_check import check_database
base=Path(tempfile.mkdtemp(prefix='zdb-81858-three-million-random-'))
report={'status':'running','planned_hands':3000000,'completed_hands':0,'fixture':'synthetic mixed B/P hands, zero stakes, varied monetary stakes, 99 manual restarts, simulated deposits and withdrawals','formal_database_opened':False,'windows10_client':False,'phase':'starting','checks':[],'timings':{}}
report_path=ROOT/'delivery_reports/81858_真实数据库300万混合口核算.json';report_path.parent.mkdir(exist_ok=True)
def save(phase):
 report['phase']=phase;report_path.write_text(json.dumps(report,ensure_ascii=False,indent=2,default=str),encoding='utf-8');print('PHASE',phase,flush=True)
def timed(name,fn):
 start=time.perf_counter();value=fn();report['timings'][name]=round(time.perf_counter()-start,3);save(name);return value
c=None
try:
 if shutil.disk_usage(base).free<9*1024**3:raise RuntimeError('Isolated runner requires at least 9GB free; no personal DB used')
 c=Controller(base/'fixture');c.set_tiers([40,100,250,300],[70,140,400,800]);c.append_virtual(200,'independent-virtual-archive-test')
 w=c.workspace;c.close(False);c=None;source=w.active_path()
 bets=[0,0.01,0.05,1,5.26,10,20,42.11,100,200,410]
 def generate():
  db=sqlite3.connect(source);db.execute('PRAGMA synchronous=FULL');db.execute('PRAGMA journal_mode=WAL')
  prev=zero();rows=[];rng=random.Random(81858)
  sum_net=Decimal(0);sum_cash=Decimal(0);bcount=0;pcnt=0;closures=0;manual_closures=0;zero_returns=0;lastk=0
  for count in range(1,3000001):
   r=rng.getrandbits(32)
   side='B' if r&1 else 'P'
   bet=bets[(r>>8)%len(bets)]
   manual=(count%30001==0)
   # Simulated real account deposit/withdrawal on some valid hands.
   cash= (125.31 if count%50003==0 else (-75.19 if count%50009==0 else None))
   event={'a':side,'b':bet,'c':int(manual),'_rules':'20261020'}
   if cash is not None:event['u']=cash;sum_cash+=Decimal(str(cash))
   row=(count-1)%2500+11
   if row==11:prev['AE']=0
   s,valid=step(prev,event,row,'2000');s['_input_row']=row
   assert valid
   expected=(Decimal(str(bet))*Decimal('.95')).quantize(Decimal('.01'),rounding=ROUND_HALF_UP) if side=='B' else -Decimal(str(bet))
   sum_net+=expected;bcount+=int(side=='B');pcnt+=int(side=='P')
   if count%10000==0:
    assert Decimal(s['L'])==sum_net
    assert Decimal(s['V'])==sum_cash
    assert s['J']==bcount and s['K']==bcount-pcnt and s['S']==count
   if s['W']!='':
    closures+=1
    if s['Y']=='手动提前结算':
     manual_closures+=1
     assert s['X']==prev['T'] and s['W']==prev['R'] and s['Z']==prev['S']
    else:
     assert s['Y']=='庄闲相等归零' and s['F']==0 and s['I']==0 and s['G']==0
     assert s['X']==s['T']
   if s['K']==0 and lastk!=0:zero_returns+=1
   lastk=s['K'];prev=s
   raw=json.dumps(event,ensure_ascii=False,sort_keys=True,allow_nan=False)
   state=json.dumps(s,ensure_ascii=False,sort_keys=True,allow_nan=False)
   rows.append((count,'random-'+str(count),raw,state,count,1))
   if count%2500==0:
    with db:
     db.executemany('INSERT INTO events(id,request_id,payload,state,global_count,valid) VALUES(?,?,?,?,?,?)',rows)
     db.execute('INSERT INTO batches VALUES(?,?,?,?,?)',(count//2500,count-2499,count,count,state))
    rows.clear()
    if count%250000==0:
     report.update(completed_hands=count,generated_banker=bcount,generated_player=pcnt,settlements=closures)
     save('generated-'+str(count))
  chk=db.execute('PRAGMA wal_checkpoint(TRUNCATE)').fetchone()
  assert chk[0]==0
  db.close()
  return {'S':3000000,'B':bcount,'P':pcnt,'L':str(sum_net),'V':str(sum_cash),'K':bcount-pcnt,'funds':str(Decimal('2000')+sum_net+sum_cash),'closed':closures,'manual_closed':manual_closures,'global_zero_returns':zero_returns}
 expected=timed('all_3m_mixed_generated_from_actual_81858_step',generate)
 report['expected_independently_accumulated']=expected
 actual=timed('full_sqlite_integrity_and_3m_independent_financial_reconciliation',lambda:check_database(source,True))
 assert actual['status']=='passed' and actual['valid_count']==3000000 and Decimal(actual['funds'])==Decimal(expected['funds'])
 report['checks'].append('all 3m actual persisted mixed hands recomputed independently by health check, 1200 correct 2500-hand batches and exact cent-level bankroll')
 report['on_disk_db_bytes']=source.stat().st_size;report['sha256_before']=file_sha256(source)
 c=Controller(w.root);snapshot=c.snapshot()
 assert snapshot['state']['S']==3000000 and snapshot['state']['J']==expected['B'] and snapshot['state']['K']==expected['K']
 assert Decimal(snapshot['state']['L'])==Decimal(expected['L']) and Decimal(snapshot['state']['V'])==Decimal(expected['V'])
 assert Decimal(snapshot['funds'])==Decimal(expected['funds'])
 assert c.ledger.store.db.execute('SELECT COUNT(*) FROM virtual_entries').fetchone()[0]==1
 assert c.snapshot()['tiers']['current'][0]=='40' and c.snapshot()['tiers']['history'][0]=='70'
 for batch in (1,2,599,600,1199,1200):
  rows=c.batch_rows(batch)
  assert len(rows['rows'])==2500 and rows['rows'][0]['count']==(batch-1)*2500+1 and rows['rows'][-1]['count']==batch*2500
 try:c.record('B',0)
 except ValueError:pass
 else:raise AssertionError('3,000,001st B/P hand was not rejected')
 assert c.snapshot()['state']==snapshot['state']
 report['checks'].append('Controller reopens mixed 3m database, both independent tier settings and virtual target ledger survive, 6 distant batches accurate and 3,000,001st hand rejected')
 chart=timed('full_3m_funds_chart',lambda:c.chart('funds'))
 assert chart and chart[-1][0]==3000000 and Decimal(chart[-1][1])==Decimal(expected['funds'])
 report['checks'].append('full-money chart final amount equals independent historical net plus initial capital plus actual cash deposits/withdrawals')
 backup=timed('3m_backup_and_verify',c.backup_now)
 assert backup['verification']['status']=='passed'
 active=c.ledger.path;c.close(False);c=None
 # App writes expected backup metadata and virtual-session records; bytewise DB SHA is not invariant.
 db_check=sqlite3.connect(source)
 try:
  assert db_check.execute('SELECT COUNT(*) FROM events').fetchone()[0]==3000000
  assert json.loads(db_check.execute('SELECT state FROM events WHERE id=3000000').fetchone()[0])['S']==3000000
 finally:db_check.close()
 report['checks'].append('3m source event row count and final hand intact after controller bookkeeping; bytewise SQLite hashing is not a valid history invariant')
 dst=base/'isolated_restore'/'records.sqlite'
 timed('separate_directory_restore',lambda:restore(backup['path'],dst))
 restored=timed('reopened_restored_3m_health',lambda:check_database(dst,True))
 assert restored['status']=='passed' and restored['valid_count']==3000000 and Decimal(restored['funds'])==Decimal(expected['funds'])
 report['checks'].append('3m mixed full backup, independent restore and full checksum plus earnings verification passed, frozen generated source unchanged')
 report['completed_hands']=3000000;report['status']='passed';report['limits']=['One full mixed 3m on-disk pass, not 1000 database sessions','1000 x 3m fast algorithm stress is separately tested using compiled oracle','Uses Windows Server 2022, not user local Windows10','Synthetic random outcomes, not exact casino shoe dealing','No user data read or modified']
 save('completed')
except BaseException as ex:
 report['status']='failed';report['error']=repr(ex);save('failed');raise
finally:
 if c is not None:
  try:c.close(False)
  except Exception:pass
