"""Independent virtual target ledger; never writes real events or chart values."""
from decimal import Decimal
from pathlib import Path
import json,sqlite3,time,uuid
from backup_core import backup,restore,integrity,file_sha256
from file_guard import WriterLock
from ledger_engine import zero,funds

BASELINE_SHA256='9a6eb633ee5be38d5fbdb6bef917e07ed5f187d9db9584a155189aaa4d7ac654'

def enable(workspace,hook=None):
    from upgrade_core import atomic_json,logical_fingerprint
    hook=hook or (lambda phase:None)
    with workspace.profile_lock():
        source=workspace.active_path()
        with WriterLock(source):
            version=integrity(source)
            if version==2:return {'status':'already_current'}
            if version not in (0,1):raise ValueError('不支持的功能数据库版本')
            operation=uuid.uuid4().hex;pointer=json.loads(workspace.pointer.read_text(encoding='utf-8'));digest=file_sha256(source)
            before=logical_fingerprint(source)
            archive=workspace.root/'backups'/('before-virtual-'+operation+'.zip')
            candidate=workspace.root/'databases'/('virtual2-'+operation)/'records.sqlite'
            backup(source,archive,workspace.audit);restore(archive,candidate,audit=workspace.audit)
            if logical_fingerprint(candidate)!=before:raise ValueError('迁移前恢复验证失败')
            status={'status':'prepared','old_pointer':pointer,'old_sha256':digest,'backup':str(archive.relative_to(workspace.root)),'candidate':str(candidate.relative_to(workspace.root))}
            status_file=workspace.root/'upgrades'/('virtual-'+operation)/'status.json';atomic_json(status_file,status)
            try:
                hook('after_backup');db=sqlite3.connect(candidate)
                try:
                    db.executescript('''
                    CREATE TABLE virtual_sessions(id INTEGER PRIMARY KEY,real_round INTEGER NOT NULL,anchor_event INTEGER NOT NULL,created_ns INTEGER NOT NULL);
                    CREATE TABLE virtual_entries(request_id TEXT PRIMARY KEY,session_id INTEGER NOT NULL REFERENCES virtual_sessions(id),amount TEXT NOT NULL,created_ns INTEGER NOT NULL);
                    CREATE INDEX virtual_entries_session ON virtual_entries(session_id);
                    CREATE TABLE virtual_metadata(key TEXT PRIMARY KEY,value TEXT NOT NULL);
                    ''')
                    origin=db.execute("SELECT value FROM configuration WHERE key='initial'").fetchone()[0]
                    db.executemany('INSERT INTO virtual_metadata VALUES(?,?)',[('baseline_sha256',BASELINE_SHA256),('initial_origin',origin)])
                    db.execute('PRAGMA user_version=2');db.commit()
                finally:db.close()
                after=logical_fingerprint(candidate)
                if any(after.get(k)!=v for k,v in before.items()) or file_sha256(source)!=digest:raise ValueError('迁移改变原历史，拒绝切换')
                hook('after_migration');status['status']='activating';atomic_json(status_file,status)
                workspace._point(candidate,2);hook('after_activation')
                status['status']='completed';atomic_json(status_file,status)
                workspace.audit.record('virtual_schema2_enabled',candidate,original_sha256=digest)
                return {'status':'completed','original_database':str(source),'database':str(candidate),'backup':str(archive)}
            except BaseException:
                atomic_json(workspace.pointer,pointer);status['status']='rolled_back';atomic_json(status_file,status);raise

class VirtualAccounts:
    def __init__(self,ledger):self.ledger=ledger;self.db=ledger.store.db
    def state(self):return self.ledger.store.status()['state'] or zero()
    def latest_id(self):return self.db.execute('SELECT COALESCE(MAX(id),0) FROM events').fetchone()[0]
    def round_number(self,s):return 1 if s['S']==0 else s['R']+int(s['F']==0)
    def session(self):
        s=self.state();number=self.round_number(s)
        last=self.db.execute('SELECT id,real_round,anchor_event FROM virtual_sessions ORDER BY id DESC LIMIT 1').fetchone()
        if last and last[1]==number:return last
        eid=self.latest_id()
        # If a new round already contains its first hand, its opening anchor
        # is the preceding event. No bets are imported or replayed here.
        anchor=eid if s['F']==0 else max(0,eid-1)
        if last is None and s['F']!=0:
            previous=self.db.execute("SELECT id FROM events WHERE json_extract(state,'$.R')!=? ORDER BY id DESC LIMIT 1",(s['R'],)).fetchone()
            anchor=previous[0] if previous else 0
        self.ledger.store._check_main_file()
        with self.db:
            self.db.execute('INSERT INTO virtual_sessions(real_round,anchor_event,created_ns) VALUES(?,?,?)',(number,anchor,time.time_ns()))
            self.db.execute("INSERT OR REPLACE INTO configuration VALUES('virtual.revision',?)",(uuid.uuid4().hex,))
        return self.db.execute('SELECT id,real_round,anchor_event FROM virtual_sessions ORDER BY id DESC LIMIT 1').fetchone()
    def reset(self):
        s=self.state()
        self.ledger.store._check_main_file()
        self.ledger.store.audit.record('virtual_session_reset_begin',self.ledger.path)
        with self.db:
            self.db.execute('INSERT INTO virtual_sessions(real_round,anchor_event,created_ns) VALUES(?,?,?)',(self.round_number(s),self.latest_id(),time.time_ns()))
            self.db.execute("INSERT OR REPLACE INTO configuration VALUES('virtual.revision',?)",(uuid.uuid4().hex,))
        return self.view()
    def append(self,value,request_id=None):
        value=Decimal(str(value))
        if not value.is_finite() or value<=0 or value!=value.quantize(Decimal('.01')):raise ValueError('追加利润须为正数且最多两位小数')
        session=self.session();request_id=request_id or uuid.uuid4().hex
        previous=self.db.execute('SELECT session_id,amount FROM virtual_entries WHERE request_id=?',(request_id,)).fetchone()
        if previous:
            if previous!=(session[0],str(value)):raise ValueError('虚拟追加提交编号冲突')
            return self.view()
        self.ledger.store._check_main_file()
        self.ledger.store.audit.record('virtual_target_append_begin',self.ledger.path,request_id=request_id,session_id=session[0])
        with self.db:
            self.db.execute('INSERT INTO virtual_entries VALUES(?,?,?,?)',(request_id,session[0],str(value),time.time_ns()))
            self.db.execute("INSERT OR REPLACE INTO configuration VALUES('virtual.revision',?)",(uuid.uuid4().hex,))
        return self.view()
    def view(self):
        session=self.session();s=self.state()
        entry=self.db.execute('SELECT state FROM events WHERE id=?',(session[2],)).fetchone()
        anchor=Decimal(json.loads(entry[0])['L']) if entry else Decimal(0)
        total=sum((Decimal(v) for v, in self.db.execute('SELECT amount FROM virtual_entries WHERE session_id=?',(session[0],))),Decimal(0))
        real=Decimal(s['L'])-anchor
        return {'session':session[0],'round':session[1],'anchor_event':session[2],'real_round_profit':str(real),'target':str(total),'profit':str(real-total),'assets':str(Decimal(funds(s,self.ledger.initial))-total),'real_assets':funds(s,self.ledger.initial),'initial':self.ledger.initial}
    def rows(self,limit=1000):
        if not isinstance(limit,int) or not 1<=limit<=10000:raise ValueError('查询范围无效')
        return [dict(zip(('request_id','session','amount','created_ns'),row)) for row in self.db.execute('SELECT request_id,session_id,amount,created_ns FROM virtual_entries ORDER BY created_ns DESC,request_id DESC LIMIT ?',(limit,))]
