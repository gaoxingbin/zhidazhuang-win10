"""Append-only storage prototype. Accounting rules remain in the upstream engine."""
import json
from pathlib import Path
import sqlite3
import hashlib
from file_guard import WriterLock
from audit_log import AuditLog,hash_file
from version_policy import record_limit

class Store:
    def __init__(self,path,audit=None):
        self._writer_lock=WriterLock(path)
        try:
            self.audit=audit or AuditLog()
            self.path=Path(path).resolve()
            self.audit.record('store_open_begin',self.path)
            self._initialize(path)
            self.audit.record('store_opened',self.path)
        except BaseException:
            if hasattr(self,'db'):self.db.close()
            self._writer_lock.close()
            raise

    def _initialize(self,path):
        existing=Path(path)
        if existing.exists():
            if not existing.is_file() or existing.stat().st_size==0:
                raise ValueError('现有数据库为空或不是普通文件，停止打开并保留现场')
            probe=None
            try:
                probe=sqlite3.connect(existing.resolve().as_uri()+'?mode=ro',uri=True)
                if probe.execute('PRAGMA quick_check').fetchall()!=[('ok',)]:
                    raise ValueError('现有数据库完整性检查未通过，停止写入')
            except sqlite3.DatabaseError as exc:
                raise ValueError('现有数据库不可验证，停止写入并保留原文件') from exc
            finally:
                if probe is not None:probe.close()
        self.db=sqlite3.connect(path)
        self.limit=record_limit(self.db)
        self.db.execute('PRAGMA foreign_keys=ON')
        self.db.execute('PRAGMA journal_mode=WAL')
        self.db.execute('PRAGMA synchronous=FULL')
        self.db.executescript('''
        CREATE TABLE IF NOT EXISTS events(
            id INTEGER PRIMARY KEY, request_id TEXT NOT NULL UNIQUE,
            payload TEXT NOT NULL, state TEXT NOT NULL,
            global_count INTEGER NOT NULL, valid INTEGER NOT NULL CHECK(valid IN (0,1)));
        CREATE TABLE IF NOT EXISTS batches(
            batch_no INTEGER PRIMARY KEY, first_count INTEGER NOT NULL,
            last_count INTEGER NOT NULL, closing_event INTEGER NOT NULL REFERENCES events(id),
            closing_state TEXT NOT NULL);
        CREATE INDEX IF NOT EXISTS events_count_index ON events(global_count,id);
        ''')
        self.db.commit()
        info=self.path.stat();self._file_identity=(info.st_dev,info.st_ino);self._minimum_size=info.st_size

    def _check_main_file(self):
        try:info=self.path.stat()
        except FileNotFoundError:raise RuntimeError('活动数据库文件丢失，停止写入并保留恢复现场')
        if (info.st_dev,info.st_ino)!=self._file_identity or info.st_size<self._minimum_size:
            self.audit.record('database_identity_or_truncation_rejected',self.path,expected_identity=self._file_identity,expected_minimum_size=self._minimum_size)
            raise RuntimeError('活动数据库被替换或变短，停止写入；请从已验证备份恢复到新目录')
        self._minimum_size=info.st_size

    def close(self):
        # SQLite close can leave WAL checkpoint errors implicit. Require an
        # explicit successful checkpoint before treating the main file as closed.
        checkpoint_ok=False
        try:
            self._check_main_file()
            if self.db.in_transaction:self.db.rollback()
            checkpoint=self.db.execute('PRAGMA wal_checkpoint(TRUNCATE)').fetchone()
            if checkpoint and checkpoint[0]!=0:
                raise RuntimeError('WAL尚未完整落盘，不能把主库作为独立完整文件')
            checkpoint_ok=True
        finally:
            try:
                self.db.close()
                if checkpoint_ok:self.audit.record('store_closed_checkpointed',self.path,sha256=hash_file(self.path))
            finally:self._writer_lock.close()

    def append(self,request_id,payload,state,valid):
        if not isinstance(request_id,str) or not request_id.strip(): raise ValueError('缺少唯一提交编号')
        if not isinstance(valid,bool): raise ValueError('有效标记必须为布尔值')
        count=state.get('S')
        if isinstance(count,bool) or not isinstance(count,int) or count<0:
            raise ValueError('全局口数须为非负整数')
        if count>self.limit:raise ValueError('已达到当前版本300万口容量，历史数据保留，请等待经验证的升级版本')
        p=json.dumps(payload,ensure_ascii=False,sort_keys=True,allow_nan=False)
        s=json.dumps(state,ensure_ascii=False,sort_keys=True,allow_nan=False)
        self._check_main_file()
        self.audit.record('transaction_begin',self.path,request_id=request_id,global_count=count,state_sha256=hashlib.sha256(s.encode()).hexdigest())
        self.db.execute('BEGIN IMMEDIATE')
        try:
            existing=self.db.execute('SELECT id,payload,state,valid FROM events WHERE request_id=?',(request_id,)).fetchone()
            if existing:
                if existing[1:]!=(p,s,int(valid)): raise ValueError('重复编号对应不同内容')
                self.db.commit();return existing[0]
            last=self.db.execute('SELECT global_count FROM events ORDER BY id DESC LIMIT 1').fetchone()
            prior=last[0] if last else 0
            if count!=prior+int(valid): raise ValueError('全局口数不连续')
            cursor=self.db.execute('INSERT INTO events(request_id,payload,state,global_count,valid) VALUES(?,?,?,?,?)',(request_id,p,s,count,int(valid)))
            event_id=cursor.lastrowid
            if valid and count%2500==0:
                batch=count//2500
                self.db.execute('INSERT INTO batches VALUES(?,?,?,?,?)',(batch,count-2499,count,event_id,s))
            self.db.commit()
            self._check_main_file()
            try:self.audit.record('transaction_committed',self.path,request_id=request_id,global_count=count,state_sha256=hashlib.sha256(s.encode()).hexdigest())
            except Exception as error:raise RuntimeError('记录已提交，但审计写入失败；请使用同一提交编号核对，不要重复记账') from error
            return event_id
        except BaseException:
            self.db.rollback();raise

    def status(self):
        row=self.db.execute('SELECT id,global_count,state FROM events ORDER BY id DESC LIMIT 1').fetchone()
        if not row:return {'events':0,'count':0,'next_batch':1,'next_row':11,'state':None}
        return {'events':row[0],'count':row[1],'next_batch':row[1]//2500+1,
                'next_row':row[1]%2500+11,'state':json.loads(row[2])}

    def page(self,start=1,limit=100):
        if start<1 or not 1<=limit<=2500: raise ValueError('查询范围不合法')
        return [{'id':r[0],'payload':json.loads(r[1]),'state':json.loads(r[2])}
                for r in self.db.execute('SELECT id,payload,state FROM events WHERE id>=? ORDER BY id LIMIT ?',(start,limit))]
