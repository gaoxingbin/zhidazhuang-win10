"""Schema2-to3 upgrade of synthetic 0.4.x-shaped records and failure rollback."""
from pathlib import Path
import json,sqlite3,sys,tempfile
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'core'))
from app_controller import Controller
from upgrade_core import Workspace,logical_fingerprint
from virtual_accounts import enable
from backup_core import file_sha256
base=Path(tempfile.mkdtemp(prefix='zdb-schema3-'));checks=[]
def legacy(name):
    c=Controller(base/name)
    c.set_initial(3000);c.set_tiers([10,40,100,200],[20,60,200,400])
    c.record('B',100);c.append_virtual(60);c.record('P',20);c.record('B',30)
    c.reset_virtual();c.append_virtual(50);c.record(None,cash=250)
    w=c.workspace;c.close(False)
    # Generated fixture only. Mimic exactly the tables available in schema2.
    db=sqlite3.connect(w.active_path())
    with db:
        # Windows clocks may give the reset session and its following entry
        # the same timestamp; migration/replay must keep reset-before-add.
        last=db.execute('SELECT id,created_ns FROM virtual_sessions ORDER BY id DESC LIMIT 1').fetchone()
        db.execute('UPDATE virtual_entries SET created_ns=? WHERE session_id=?',(last[1],last[0]))
        db.execute('DROP TABLE virtual_entry_anchors');db.execute('DROP TABLE virtual_provenance')
        db.execute('DROP INDEX virtual_session_round_lookup');db.execute('DROP INDEX virtual_entries_time_lookup');db.execute('PRAGMA user_version=2')
    db.close();w._point(w.active_path(),2)
    return w
w=legacy('success');old=w.active_path();digest=file_sha256(old);before=logical_fingerprint(old)
c=Controller(w.root);after=logical_fingerprint(c.ledger.path)
assert all(after.get(k)==v for k,v in before.items())
assert file_sha256(old)==digest and old!=c.ledger.path
assert c.snapshot()['virtual']['target']=='50' and c.snapshot()['virtual']['initial']=='3000'
assert len(c.virtual.rows())==2 and c.snapshot()['tiers']['history'][0]=='20'
assert c.self_check(True)['status']=='passed'
c.close(False);checks.append('schema2 source unchanged; real history, settings, targets and manual virtual sessions preserved')
for phase in ('after_backup','after_migration','after_activation'):
    w=legacy(phase);old=w.active_path();digest=file_sha256(old)
    def fail(p):
        if p==phase:raise OSError('injected '+p)
    try:enable(w,fail)
    except OSError:pass
    else:raise AssertionError('migration fault ignored')
    assert w.active_path()==old and file_sha256(old)==digest
    c=Controller(w.root);assert c.self_check(True)['status']=='passed' and len(c.virtual.rows())==2;c.close(False)
checks.append('three migration fault points preserve schema2 source and allow safe retry')
(ROOT/'统一整改旧版升级测试.json').write_text(json.dumps({'status':'passed','checks':checks,'limits':['generated schema2 fixture; installer cross-version test separate']},ensure_ascii=False,indent=2),encoding='utf-8')
print('unified schema3 migration passed',len(checks))

