"""Read preserved synthetic schema2 fixture; migrate only an isolated restored copy."""
from pathlib import Path
from decimal import Decimal
import json,sys,time,sqlite3
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'core'))
from app_controller import Controller
from upgrade_core import logical_fingerprint
from backup_core import file_sha256
profile=Path(sys.argv[1]).resolve();source=profile/'records.sqlite'
db=sqlite3.connect(source.as_uri()+'?mode=ro',uri=True)
assert db.execute('PRAGMA user_version').fetchone()[0]==2
assert db.execute('SELECT COUNT(*) FROM events').fetchone()[0]==3000000 and db.execute('SELECT COUNT(*) FROM batches').fetchone()[0]==1200
db.close()
report={'status':'running','scope':'isolated restoration of the preserved synthetic archive; not actual casino data','windows10_client':False,'timings':{}}
output=ROOT/'delivery_reports/preserved-3m-schema3-migration.json'
def save():output.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
save();original=file_sha256(source);before=logical_fingerprint(source)
try:
 started=time.perf_counter();c=Controller(profile);report['timings']['safe_schema3_migration_and_boundary_backup']=time.perf_counter()-started;save()
 after=logical_fingerprint(c.ledger.path);assert all(after.get(k)==v for k,v in before.items())
 view=c.snapshot();assert view['state']['S']==3000000 and view['state']['J']==3000000 and view['state']['K']==3000000
 assert Decimal(view['funds'])==285002000 and Decimal(view['virtual']['target'])==100 and Decimal(view['virtual']['assets'])==285001900
 assert c.ledger.store.db.execute('SELECT COUNT(*) FROM batches').fetchone()[0]==1200
 check=c.self_check(True);assert check['status']=='passed';report['full_health']=check
 c.close(False);assert file_sha256(source)==original
 report.update(status='passed',original_sha256=original,original_unchanged=True,all_prior_tables_identical=True,record_count=3000000,batches=1200,real_assets=view['funds'],virtual_assets=view['virtual']['assets'],virtual_target=view['virtual']['target'],checks=['safe schema2 to3 migration','every original table fingerprint unchanged','all3m/1200 and exact real/virtual assets','full health verification','original independent database byte-identical'],limits=['Linux migration check; native Windows generated 3m workload separately tested'])
 save();print('preserved 3m schema3 migration passed',flush=True)
except BaseException as error:report.update(status='failed',error=repr(error));save();raise
