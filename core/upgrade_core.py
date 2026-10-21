"""Staged, per-user database upgrades. Existing database files stay untouched."""
from pathlib import Path
import hashlib,json,os,sqlite3,tempfile,time,uuid
from audit_log import AuditLog
from backup_core import backup,restore,integrity,file_sha256,_sync_directory
from file_guard import WriterLock
from storage_policy import local_data_directory
from version_policy import APP_VERSION,RELEASE_RECORD_LIMIT,SUPPORTED_SCHEMA
from application_core import Ledger

def atomic_json(path,data):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    staging=None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent,prefix='.pending-',delete=False) as handle:
            staging=Path(handle.name)
            handle.write(json.dumps(data,ensure_ascii=False,sort_keys=True).encode());handle.flush();os.fsync(handle.fileno())
        os.replace(staging,path);_sync_directory(path.parent)
    finally:
        if staging is not None:staging.unlink(missing_ok=True)

def logical_fingerprint(path):
    """Stream all existing tables, including archives/settings; no row sampling."""
    connection=sqlite3.connect(Path(path).resolve().as_uri()+'?mode=ro',uri=True)
    try:
        tables=[r[0] for r in connection.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' AND name!='application_metadata' ORDER BY name")]
        output={}
        for table in tables:
            quoted='"'+table.replace('"','""')+'"'
            schema=connection.execute('SELECT sql FROM sqlite_master WHERE name=?',(table,)).fetchone()[0]
            columns=connection.execute('PRAGMA table_info('+quoted+')').fetchall()
            primary=[row[1] for row in sorted(columns,key=lambda row:row[5]) if row[5]]
            order=','.join('"'+name.replace('"','""')+'"' for name in primary) if primary else 'rowid'
            digest=hashlib.sha256();count=0
            for row in connection.execute('SELECT * FROM '+quoted+' ORDER BY '+order):
                for value in row:
                    if isinstance(value,bytes):kind=b'b';raw=value
                    else:kind=b'j';raw=json.dumps(value,ensure_ascii=False,allow_nan=False).encode()
                    digest.update(kind);digest.update(len(raw).to_bytes(8,'big'));digest.update(raw)
                digest.update(b'\n');count+=1
            output[table]={'rows':count,'sha256':digest.hexdigest(),'schema':schema}
        return output
    finally:connection.close()

class Workspace:
    def __init__(self,root=None):
        self.root=Path(root or local_data_directory()).resolve();self.root.mkdir(parents=True,exist_ok=True)
        self.audit=AuditLog(self.root/'audit')
        self.pointer=self.root/'active.json'
        with self.profile_lock():
            installation=self.root/'installation.json'
            if not installation.exists():atomic_json(installation,{'installation_id':uuid.uuid4().hex})
            self.installation_id=json.loads(installation.read_text(encoding='utf-8'))['installation_id']
            self._recover_pending()
            if not self.pointer.exists():
                legacy=self.root/'records.sqlite'
                if legacy.exists():
                    integrity(legacy);database=legacy
                else:
                    database=self.root/'databases'/uuid.uuid4().hex/'records.sqlite'
                    database.parent.mkdir(parents=True)
                    ledger=Ledger(database,audit=self.audit);ledger.close()
                self._point(database,integrity(database))

    def profile_lock(self):return WriterLock(self.root/'.profile-operation')

    def correct_event(self,count,result,bet=None,reason='',hook=None):
        from corrections import correct_event
        return correct_event(self,count,result,bet,reason,hook)

    def _inside(self,value):
        path=(self.root/value).resolve()
        if self.root not in path.parents:raise ValueError('配置中的数据库路径超出个人数据目录')
        return path

    def active_path(self):
        data=json.loads(self.pointer.read_text(encoding='utf-8'))
        if data.get('format')!=1:raise ValueError('活动数据库配置格式无效')
        path=self._inside(data['database'])
        if not path.is_file():raise ValueError('活动数据库不存在，停止创建空库以免掩盖历史数据丢失')
        return path

    def _point(self,database,schema):
        data={'format':1,'database':str(Path(database).resolve().relative_to(self.root)),
              'schema':schema,'app_version':APP_VERSION,'generation':uuid.uuid4().hex}
        atomic_json(self.pointer,data);return data

    def open_ledger(self):
        with self.profile_lock():
            path=self.active_path()
            db=sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)
            try:
                row=db.execute("SELECT value FROM configuration WHERE key='initial'").fetchone()
                initial=row[0] if row else '2000'
            finally:db.close()
            return Ledger(path,initial,audit=self.audit)

    def _recover_pending(self):
        directory=self.root/'upgrades'
        if not directory.exists():return
        for status_file in sorted(directory.glob('*/status.json')):
            status=json.loads(status_file.read_text(encoding='utf-8'))
            if status['status'] in ('completed','rolled_back'):continue
            old=self._inside(status['old_pointer']['database'])
            valid=old.is_file() and file_sha256(old)==status['old_sha256']
            if not valid:
                old=self.root/'databases'/('recovered-'+uuid.uuid4().hex)/'records.sqlite'
                archive=self._inside(status['backup'])
                restore(archive,old,audit=self.audit)
            integrity(old)
            self._point(old,status['old_pointer']['schema'])
            status['status']='rolled_back';status['recovery']='startup recovery before allowing any new recording'
            atomic_json(status_file,status)
            self.audit.record('upgrade_rolled_back_on_startup',old,sha256=file_sha256(old))

    def upgrade_to_current(self,hook=None):
        """Schema 0→1 only, still 3m. No current 5m/10m activation exists."""
        hook=hook or (lambda phase:None)
        with self.profile_lock():
            source=self.active_path()
            with WriterLock(source):
                schema=integrity(source)
                if schema>SUPPORTED_SCHEMA:raise ValueError('不支持较新数据库的降级写入')
                if schema in (1,2,SUPPORTED_SCHEMA):return {'status':'already_current','database':str(source)}
                if schema!=0:raise ValueError('没有经过验证的迁移路径')
                operation=str(time.time_ns())+'-'+uuid.uuid4().hex
                folder=self.root/'upgrades'/operation;folder.mkdir(parents=True)
                old_pointer=json.loads(self.pointer.read_text(encoding='utf-8'));old_hash=file_sha256(source)
                before=logical_fingerprint(source)
                archive=self.root/'backups'/('before-upgrade-'+operation+'.zip')
                candidate=self.root/'databases'/('schema1-'+operation)/'records.sqlite'
                hook('before_backup')
                manifest=backup(source,archive,audit=self.audit)
                restore(archive,candidate,audit=self.audit)
                if logical_fingerprint(candidate)!=before:raise ValueError('升级前备份恢复核对失败')
                status={'status':'prepared','old_pointer':old_pointer,'old_sha256':old_hash,
                        'backup':str(archive.relative_to(self.root)),'backup_manifest':manifest,
                        'candidate':str(candidate.relative_to(self.root)),'history_fingerprint':before}
                status_file=folder/'status.json';atomic_json(status_file,status)
                try:
                    hook('after_backup')
                    db=sqlite3.connect(candidate)
                    try:
                        db.execute('BEGIN IMMEDIATE')
                        db.execute('CREATE TABLE application_metadata(key TEXT PRIMARY KEY,value TEXT NOT NULL)')
                        db.executemany('INSERT INTO application_metadata VALUES(?,?)',[
                            ('record_limit',str(RELEASE_RECORD_LIMIT)),('app_version',APP_VERSION),('storage_model','append-only-2500')])
                        db.execute('PRAGMA user_version=1');db.commit()
                        checkpoint=db.execute('PRAGMA wal_checkpoint(TRUNCATE)').fetchone()
                        if checkpoint and checkpoint[0]:raise RuntimeError('迁移检查点未完成')
                    finally:db.close()
                    if integrity(candidate)!=1 or logical_fingerprint(candidate)!=before:raise ValueError('升级后历史、资金或个人设置不一致')
                    if file_sha256(source)!=old_hash:raise ValueError('升级期间原数据库发生变化，停止切换')
                    hook('after_migration')
                    status['status']='activating';atomic_json(status_file,status)
                    hook('before_activation')
                    self._point(candidate,1)
                    hook('after_activation')
                    status['status']='completed';status['candidate_sha256']=file_sha256(candidate)
                    atomic_json(status_file,status)
                    self.audit.record('upgrade_completed',candidate,sha256=status['candidate_sha256'],backup=str(archive))
                    return {'status':'completed','database':str(candidate),'backup':str(archive),'record_limit':RELEASE_RECORD_LIMIT,'history_fingerprint':before}
                except BaseException as error:
                    try:
                        atomic_json(self.pointer,old_pointer)
                        status['status']='rolled_back';status['error']=repr(error);atomic_json(status_file,status)
                        self.audit.record('upgrade_failed_rolled_back',source,sha256=old_hash,error=repr(error))
                    except BaseException as recovery_error:
                        raise RuntimeError('升级中断，旧库和备份均保留；启动恢复检查完成前禁止继续录入') from recovery_error
                    raise

    def restore_backup(self,archive,hook=None,candidate_validator=None):
        """Restore to a new file; preserve and verify the current database first."""
        from health_check import check_database
        hook=hook or (lambda phase:None)
        with self.profile_lock():
            source=self.active_path()
            with WriterLock(source):
                old_pointer=json.loads(self.pointer.read_text(encoding='utf-8'));old_hash=file_sha256(source)
                operation=str(time.time_ns())+'-'+uuid.uuid4().hex
                folder=self.root/'upgrades'/('restore-'+operation);folder.mkdir(parents=True)
                safety=self.root/'backups'/('before-restore-'+operation+'.zip')
                backup(source,safety,audit=self.audit)
                candidate=self.root/'databases'/('restored-'+operation)/'records.sqlite'
                manifest=restore(archive,candidate,audit=self.audit)
                verification=check_database(candidate,True)
                if verification['status']!='passed':raise ValueError('备份历史或资金核对失败，原活动库未切换')
                if candidate_validator is not None:candidate_validator(candidate)
                status={'status':'prepared','old_pointer':old_pointer,'old_sha256':old_hash,'backup':str(safety.relative_to(self.root)),'candidate':str(candidate.relative_to(self.root))}
                status_file=folder/'status.json';atomic_json(status_file,status)
                try:
                    hook('before_activation')
                    status['status']='activating';atomic_json(status_file,status)
                    self._point(candidate,manifest['schema_version']);hook('after_activation')
                    status['status']='completed';atomic_json(status_file,status)
                    self.audit.record('user_backup_restored',candidate,sha256=manifest['database_sha256'],original_backup=str(safety))
                    return {'status':'completed','database':str(candidate),'safety_backup':str(safety),'verification':verification}
                except BaseException:
                    atomic_json(self.pointer,old_pointer);status['status']='rolled_back';atomic_json(status_file,status);raise

