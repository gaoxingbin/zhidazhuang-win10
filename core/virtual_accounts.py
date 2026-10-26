"""Independent virtual target ledger; never writes real events or chart values."""
from decimal import Decimal, InvalidOperation
from pathlib import Path
import json,sqlite3,time,uuid
from backup_core import backup,restore,integrity,file_sha256
from file_guard import WriterLock
from ledger_engine import zero,funds

BASELINE_SHA256='9a6eb633ee5be38d5fbdb6bef917e07ed5f187d9db9584a155189aaa4d7ac654'


def _virtual_money(raw, *, allow_zero=False, error='虚拟金额无效'):
    """Fail closed for direct callers before creating or editing any entries."""
    try:
        value = Decimal(str(raw).strip())
        if (not value.is_finite() or value > Decimal('1000000000')
                or (value < 0 if allow_zero else value <= 0)
                or value != value.quantize(Decimal('.01'))):
            raise ValueError(error)
    except (InvalidOperation, OverflowError, TypeError, ValueError) as exc:
        raise ValueError(error) from exc
    return value

def enable(workspace,hook=None):
    from upgrade_core import atomic_json,logical_fingerprint
    hook=hook or (lambda phase:None)
    with workspace.profile_lock():
        source=workspace.active_path()
        with WriterLock(source):
            version=integrity(source)
            if version==3:return {'status':'already_current'}
            if version not in (0,1,2):raise ValueError('不支持的功能数据库版本')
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
                    if version<2:db.executescript('''
                    CREATE TABLE virtual_sessions(id INTEGER PRIMARY KEY,real_round INTEGER NOT NULL,anchor_event INTEGER NOT NULL,created_ns INTEGER NOT NULL);
                    CREATE TABLE virtual_entries(request_id TEXT PRIMARY KEY,session_id INTEGER NOT NULL REFERENCES virtual_sessions(id),amount TEXT NOT NULL,created_ns INTEGER NOT NULL);
                    CREATE INDEX virtual_entries_session ON virtual_entries(session_id);
                    CREATE TABLE virtual_metadata(key TEXT PRIMARY KEY,value TEXT NOT NULL);
                    ''')
                    origin=db.execute("SELECT value FROM configuration WHERE key='initial'").fetchone()[0]
                    db.executemany('INSERT OR IGNORE INTO virtual_metadata VALUES(?,?)',[('baseline_sha256',BASELINE_SHA256),('initial_origin',origin)])
                    db.execute('CREATE TABLE virtual_provenance(session_id INTEGER PRIMARY KEY,origin_round INTEGER NOT NULL,origin_anchor INTEGER NOT NULL,kind TEXT NOT NULL)')
                    previous_round=None
                    for sid,r,a in db.execute('SELECT id,real_round,anchor_event FROM virtual_sessions ORDER BY id').fetchall():
                        db.execute('INSERT INTO virtual_provenance VALUES(?,?,?,?)',(sid,r,a,'manual' if previous_round==r else 'auto'));previous_round=r
                    db.execute('CREATE TABLE virtual_entry_anchors(request_id TEXT PRIMARY KEY,event_id INTEGER NOT NULL)')
                    db.execute('CREATE INDEX virtual_session_round_lookup ON virtual_sessions(real_round,created_ns,id)')
                    db.execute('CREATE INDEX virtual_entries_time_lookup ON virtual_entries(created_ns,request_id)')
                    db.execute('PRAGMA user_version=3');db.commit()
                finally:db.close()
                after=logical_fingerprint(candidate)
                if any(after.get(k)!=v for k,v in before.items()) or file_sha256(source)!=digest:raise ValueError('迁移改变原历史，拒绝切换')
                hook('after_migration');status['status']='activating';atomic_json(status_file,status)
                workspace._point(candidate,3);hook('after_activation')
                status['status']='completed';atomic_json(status_file,status)
                workspace.audit.record('virtual_schema3_enabled',candidate,original_sha256=digest)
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
        last=self.db.execute('SELECT id,real_round,anchor_event FROM virtual_sessions WHERE real_round=? ORDER BY created_ns DESC,id DESC LIMIT 1',(number,)).fetchone()
        if last:return last
        eid=self.latest_id()
        # If a new round already contains its first hand, its opening anchor
        # is the preceding event. No bets are imported or replayed here.
        anchor=eid if s['F']==0 else max(0,eid-1)
        if s['F']!=0:
            previous=self.db.execute("SELECT id FROM events WHERE json_extract(state,'$.R')!=? ORDER BY id DESC LIMIT 1",(s['R'],)).fetchone()
            anchor=previous[0] if previous else 0
        self.ledger.store._check_main_file()
        with self.db:
            self.db.execute('INSERT INTO virtual_sessions(real_round,anchor_event,created_ns) VALUES(?,?,?)',(number,anchor,time.time_ns()))
            sid=self.db.execute('SELECT last_insert_rowid()').fetchone()[0]
            self.db.execute('INSERT INTO virtual_provenance VALUES(?,?,?,?)',(sid,number,anchor,'auto'))
            self.db.execute("INSERT OR REPLACE INTO configuration VALUES('virtual.revision',?)",(uuid.uuid4().hex,))
        return self.db.execute('SELECT id,real_round,anchor_event FROM virtual_sessions ORDER BY id DESC LIMIT 1').fetchone()
    def reset(self):
        s=self.state()
        self.ledger.store._check_main_file()
        self.ledger.store.audit.record('virtual_session_reset_begin',self.ledger.path)
        with self.db:
            self.db.execute('INSERT INTO virtual_sessions(real_round,anchor_event,created_ns) VALUES(?,?,?)',(self.round_number(s),self.latest_id(),time.time_ns()))
            sid=self.db.execute('SELECT last_insert_rowid()').fetchone()[0]
            self.db.execute('INSERT INTO virtual_provenance VALUES(?,?,?,?)',(sid,self.round_number(s),self.latest_id(),'manual'))
            self.db.execute("INSERT OR REPLACE INTO configuration VALUES('virtual.revision',?)",(uuid.uuid4().hex,))
        return self.view()
    def append(self,value,request_id=None):
        value=_virtual_money(value,error='追加利润须为正数且最多两位小数')
        # Resolve a retry before choosing the *current* round. The same
        # request may be replayed after a B=P reset or a process restart:
        # it must never create a second entry or move the original entry.
        # None requests a fresh generated ID; an explicitly supplied blank
        # or non-string ID is invalid. Coalescing falsey values to a UUID
        # would silently turn a retry into an additional virtual entry.
        if request_id is None:
            request_id=uuid.uuid4().hex
        if not isinstance(request_id,str) or not request_id.strip():
            raise ValueError('虚拟追加提交编号无效')
        previous=self.db.execute('SELECT amount FROM virtual_entries WHERE request_id=?',(request_id,)).fetchone()
        if previous:
            if Decimal(previous[0])!=value:raise ValueError('虚拟追加提交编号冲突')
            return self.view()
        session=self.session()
        self.ledger.store._check_main_file()
        self.ledger.store.audit.record('virtual_target_append_begin',self.ledger.path,request_id=request_id,session_id=session[0])
        with self.db:
            self.db.execute('INSERT INTO virtual_entries VALUES(?,?,?,?)',(request_id,session[0],str(value),time.time_ns()))
            self.db.execute('INSERT INTO virtual_entry_anchors VALUES(?,?)',(request_id,self.latest_id()))
            self.db.execute("INSERT OR REPLACE INTO configuration VALUES('virtual.revision',?)",(uuid.uuid4().hex,))
        return self.view()
    def _edit_rows(self,changes):
        """Correct virtual entries transactionally without touching actual B/P events."""
        if not changes:return self.view()
        self.ledger.store._check_main_file()
        rows=[]
        for request_id,new_value in changes:
            old=self.db.execute('SELECT amount FROM virtual_entries WHERE request_id=?',(request_id,)).fetchone()
            if not old:raise ValueError('该虚拟追加记录已不存在，请刷新历史再操作')
            if new_value is not None:
                value=_virtual_money(new_value,error='虚拟追加金额须为正数，最多两位小数；清零请选删除')
                new_value=str(value)
            rows.append((request_id,old[0],new_value))
        if len({r[0] for r in rows})!=len(rows):raise ValueError('同一笔虚拟追加不能重复修改')
        self.ledger.store.audit.record('virtual_target_correction_start',self.ledger.path,changes=rows)
        with self.db:
            for rid,old,new in rows:
                if new is None:
                    self.db.execute('DELETE FROM virtual_entry_anchors WHERE request_id=?',(rid,))
                    self.db.execute('DELETE FROM virtual_entries WHERE request_id=?',(rid,))
                else:self.db.execute('UPDATE virtual_entries SET amount=? WHERE request_id=?',(new,rid))
            self.db.execute("INSERT OR REPLACE INTO configuration VALUES('virtual.revision',?)",(uuid.uuid4().hex,))
        self.ledger.store.audit.record('virtual_target_correction_finished',self.ledger.path,changes=rows)
        return self.view()

    def revise(self,request_id,value=None):
        if not isinstance(request_id,str) or not request_id:raise ValueError('请选择有效的追加记录')
        return self._edit_rows([(request_id,value)])

    def set_total(self,total):
        """Set the effective current target, not add another profit entry."""
        target=_virtual_money(total,allow_zero=True,error='本回合虚拟追加总额须为非负数，最多两位小数')
        session=self.session()
        before=self.view()
        old_total=Decimal(str(before['target']))
        if old_total==target:return before
        # A manual virtual reset changes which entries count toward this target.
        manual=self.db.execute("SELECT MAX(s.created_ns) FROM virtual_sessions s JOIN virtual_provenance p ON p.session_id=s.id WHERE s.real_round=? AND p.kind='manual'",(session[1],)).fetchone()[0]
        lower=manual or 0
        entries=self.db.execute('SELECT v.request_id,v.amount FROM virtual_entries v JOIN virtual_sessions s ON s.id=v.session_id WHERE s.real_round=? AND s.created_ns>=? ORDER BY v.created_ns DESC,v.request_id DESC',(session[1],lower)).fetchall()
        if not entries:
            if target==0:return before
            return self.append(str(target))
        # Keep earlier entries intact wherever possible: change the most
        # recent entry first, then move backwards only when reducing to zero.
        delta=target-old_total
        changes=[]
        if delta>0:
            rid,val=entries[0]
            changes=[(rid,Decimal(val)+delta)]
        else:
            remaining=-delta
            for rid,val in entries:
                if remaining<=0:break
                value=Decimal(val)
                cut=min(value,remaining)
                replacement=value-cut
                changes.append((rid,replacement if replacement>0 else None))
                remaining-=cut
            if remaining!=0:raise ValueError('虚拟追加调整金额超过有效历史')
        return self._edit_rows(changes)

    def view(self):
        session=self.session();s=self.state()
        manual=self.db.execute("SELECT MAX(s.created_ns) FROM virtual_sessions s JOIN virtual_provenance p ON p.session_id=s.id WHERE s.real_round=? AND p.kind='manual'",(session[1],)).fetchone()[0]
        lower=manual or 0
        base=self.db.execute('SELECT MIN(anchor_event) FROM virtual_sessions WHERE real_round=? AND created_ns>=?',(session[1],lower)).fetchone()[0]
        entry=self.db.execute('SELECT state FROM events WHERE id=?',(base,)).fetchone()
        anchor=Decimal(json.loads(entry[0])['L']) if entry else Decimal(0)
        total=sum((Decimal(v) for v, in self.db.execute('SELECT v.amount FROM virtual_entries v JOIN virtual_sessions s ON s.id=v.session_id WHERE s.real_round=? AND s.created_ns>=?',(session[1],lower))),Decimal(0))
        real=Decimal(s['L'])-anchor
        return {'session':session[0],'round':session[1],'anchor_event':base,'real_round_profit':str(real),'target':str(total),'profit':str(real-total),'assets':str(Decimal(self.ledger.initial)+real-total),'real_assets':funds(s,self.ledger.initial),'initial':self.ledger.initial}
    def rows(self,limit=1000,offset=0):
        if not isinstance(limit,int) or not 1<=limit<=10000 or type(offset)!=int or offset<0:raise ValueError('查询范围无效')
        return [dict(zip(('request_id','session','amount','created_ns','round','original_round'),row)) for row in self.db.execute('SELECT v.request_id,v.session_id,v.amount,v.created_ns,s.real_round,p.origin_round FROM virtual_entries v JOIN virtual_sessions s ON s.id=v.session_id JOIN virtual_provenance p ON p.session_id=s.id ORDER BY v.created_ns DESC,v.request_id DESC LIMIT ? OFFSET ?',(limit,offset))]
