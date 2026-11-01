"""Single-writer automatic batch backup prototype. Committed records stay saved if backup fails."""
from pathlib import Path
import sqlite3,tempfile,uuid,hashlib,json
from application_core import Ledger
from backup_core import backup,restore

class AutomaticLedger:
    def __init__(self,path=None,backup_directory=None,initial='2000',audit=None):
        self.ledger=Ledger(path,initial,audit=audit)
        self._configure(backup_directory)

    @classmethod
    def attach(cls,ledger,backup_directory):
        result=cls.__new__(cls);result.ledger=ledger;result._configure(backup_directory);return result

    def _configure(self,backup_directory):
        self.path=self.ledger.path
        self.directory=Path(backup_directory).resolve() if backup_directory is not None else self.path.parent/'backups'
        db=self.ledger.store.db
        with db:
            db.execute("INSERT OR IGNORE INTO configuration VALUES('database_id',?)",(uuid.uuid4().hex,))
        self.identity=db.execute("SELECT value FROM configuration WHERE key='database_id'").fetchone()[0]
        self.last_backup={'status':'not_due'}

    def verify_existing(self,path,count,event_id):
        with tempfile.TemporaryDirectory() as folder:
            database=Path(folder)/'verify.sqlite'
            restore(path,database,audit=self.ledger.store.audit)
            connection=sqlite3.connect(database)
            try:
                identity=connection.execute("SELECT value FROM configuration WHERE key='database_id'").fetchone()
                latest=connection.execute('SELECT id,global_count FROM events ORDER BY id DESC LIMIT 1').fetchone()
                if identity!=(self.identity,) or latest!=(event_id,count):
                    raise ValueError('已有备份与当前批次不符')
            finally:connection.close()
            from upgrade_core import logical_fingerprint
            if logical_fingerprint(database)!=logical_fingerprint(self.path):raise ValueError('已有备份的历史或个人设置与当前数据库不同，拒绝当作成功备份')

    def ensure_due_backup(self):
        status=self.ledger.store.status()
        if status['count']==0 or status['count']%2500:
            self.last_backup={'status':'not_due'};return self.last_backup
        count=status['count'];event_id=status['events']
        # Clock/goal/wage and dated-period settings live outside configuration.
        # At a 2500-hand boundary, changing these after archiving must create a
        # new verified archive instead of colliding with the previous settings.
        # Keep event data out of this name: verify_existing still independently
        # compares every table and rejects a changed history under the same key.
        db=self.ledger.store.db
        settings={'configuration':db.execute('SELECT key,value FROM configuration ORDER BY key').fetchall()}
        for table,order in (('modification_settings','key'),('turnover_periods','id')):
            if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",(table,)).fetchone():
                settings[table]=db.execute('SELECT * FROM '+table+' ORDER BY '+order).fetchall()
        settings_hash=hashlib.sha256(json.dumps(settings,ensure_ascii=False).encode()).hexdigest()[:16]
        target=self.directory/(self.identity+'_'+str(count)+'_'+str(event_id)+'_'+settings_hash+'.zip')
        try:
            self.directory.mkdir(parents=True,exist_ok=True)
            if target.exists():self.verify_existing(target,count,event_id)
            else:
                backup(self.path,target,audit=self.ledger.store.audit)
                self.verify_existing(target,count,event_id)
            self.last_backup={'status':'saved','count':count,'file':str(target)}
        except Exception as exc:
            self.last_backup={'status':'failed','count':count,'error':str(exc),
                              'record_committed':True}
        return self.last_backup

    def record(self,request_id,event):
        state=self.ledger.record(request_id,event)
        self.ensure_due_backup()
        return {'state':state,'backup':self.last_backup}

    def close(self):self.ledger.close()
