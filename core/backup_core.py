"""Development backup core, Python 3.8+, standard library. Not a Windows app."""
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import tempfile
import zipfile
import time
from audit_log import AuditLog
from file_guard import WriterLock
from storage_space import require_backup_space
from file_stamp import file_stamp

def _verify_copy(path, expected_size, expected_hash):
    if path.stat().st_size != expected_size or file_sha256(path) != expected_hash:
        raise ValueError('中间文件与源文件不一致，停止发布')

def file_sha256(path):
    digest=hashlib.sha256()
    with open(path,'rb') as source:
        while True:
            block=source.read(1024*1024)
            if not block:break
            digest.update(block)
    return digest.hexdigest()

def integrity(path):
    db = sqlite3.connect(Path(path).resolve().as_uri()+'?mode=ro', uri=True)
    try:
        result = [row[0] for row in db.execute('PRAGMA integrity_check')]
        if result != ['ok']: raise ValueError('数据库完整性检查失败')
        return db.execute('PRAGMA user_version').fetchone()[0]
    finally: db.close()

def _sync_directory(path):
    if os.name=='nt':return False
    descriptor=os.open(str(path),os.O_RDONLY|getattr(os,'O_DIRECTORY',0))
    try:os.fsync(descriptor)
    finally:os.close(descriptor)
    return True

def publish_new(temp, target, audit=None, guard=None):
    """Publish a complete immutable file atomically, refusing any overwrite.

    A unique staging file is written and fsynced before the destination exists.
    Hard-link publication requires a supporting local filesystem. Unsupported
    filesystems fail explicitly instead of falling back to a partial visible copy.
    """
    target=Path(target)
    audit=audit or AuditLog()
    audit.record('publish_begin',target,source=str(Path(temp).resolve()))
    target.parent.mkdir(parents=True,exist_ok=True)
    stage_root=target.parent/'.rsync-tmp'
    stage_root.mkdir(exist_ok=True)
    staged=None
    published=False
    try:
        digest=hashlib.sha256()
        copied=0
        with tempfile.NamedTemporaryFile(dir=stage_root,delete=False) as destination:
            staged=Path(destination.name)
            with open(temp,'rb') as source:
                initial=file_stamp(source)
                audit.record('source_read_begin',temp)
                while True:
                    block=source.read(1024*1024)
                    if not block:break
                    destination.write(block)
                    digest.update(block)
                    copied+=len(block)
                final=file_stamp(source)
                with open(temp,'rb') as current_handle:
                    current=file_stamp(current_handle)
                if copied!=initial[2] or initial!=final or initial!=current:
                    audit.record('source_changed_rejected',temp,expected_bytes=initial[2],copied_bytes=copied,initial_stamp=initial,final_stamp=final,path_stamp=current)
                    raise ValueError('发布来源在复制期间变化或变短，停止发布')
            destination.flush();os.fsync(destination.fileno())
        _verify_copy(staged,copied,digest.hexdigest())
        audit.record('staged_verified',staged,sha256=digest.hexdigest(),source=str(Path(temp).resolve()),copied_bytes=copied)
        if guard is not None:guard()
        if os.name=='nt':
            # Same-volume, no-replace rename supports exFAT/FAT removable media.
            # Do not use REPLACE_EXISTING or COPY_ALLOWED.
            import ctypes
            from ctypes import wintypes
            move=ctypes.WinDLL('kernel32',use_last_error=True).MoveFileExW
            move.argtypes=[wintypes.LPCWSTR,wintypes.LPCWSTR,wintypes.DWORD];move.restype=wintypes.BOOL
            if not move(str(staged),str(target),0x8):raise ctypes.WinError(ctypes.get_last_error())
        else:os.link(staged,target)
        published=True
        try:directory_synced=_sync_directory(target.parent)
        except OSError as error:raise RuntimeError('完整文件已发布，但目录同步失败；保留文件并停止报告保存成功') from error
        audit.record('published',target,sha256=digest.hexdigest(),directory_synced=directory_synced)
    except Exception as error:
        try:audit.record('publish_failed',target,published=published,error=repr(error))
        except Exception:pass
        if isinstance(error,FileExistsError):raise ValueError('目标已存在，拒绝覆盖') from error
        raise
    finally:
        if staged is not None:staged.unlink(missing_ok=True)

def _backup(source, destination, audit):
    source, destination = Path(source).resolve(), Path(destination).resolve()
    audit=audit or AuditLog()
    audit.record('backup_begin',source,destination=str(destination))
    if not source.is_file(): raise ValueError('源数据库不存在')
    if destination.exists(): raise ValueError('备份已存在，拒绝覆盖')
    destination.parent.mkdir(parents=True,exist_ok=True)
    audit.record('backup_space_checked',source,checks=require_backup_space(source,destination))
    # Raw SQLite snapshots must not be built in a potentially mirrored export
    # folder. Only a completed, verified immutable artifact is published there.
    with tempfile.TemporaryDirectory(prefix='zdb-backup-private-') as temporary:
        snapshot=Path(temporary)/'database.sqlite'
        src=sqlite3.connect(source.as_uri()+'?mode=ro',uri=True)
        dst=sqlite3.connect(snapshot)
        try: src.backup(dst)
        finally: dst.close();src.close()
        version=integrity(snapshot)
        digest=file_sha256(snapshot)
        manifest={'format':'zdb-sqlite-backup','version':1,'database_sha256':digest,
                  'database_size':snapshot.stat().st_size,'schema_version':version}
        archive=Path(temporary)/'backup.zip'
        # Level 1 changes only compression effort, not CRC/SHA or validation.
        with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
            z.write(snapshot,'database.sqlite')
            z.writestr('manifest.json',json.dumps(manifest,ensure_ascii=False))
        audit.record('snapshot_verified',snapshot,sha256=digest)
        publish_new(archive,destination,audit=audit)
        return manifest

def _extract_verified_archive(archive,snapshot,max_bytes):
        with zipfile.ZipFile(archive) as z:
            if sorted(z.namelist())!=['database.sqlite','manifest.json']:
                raise ValueError('备份文件清单不符')
            if z.getinfo('manifest.json').file_size>65536: raise ValueError('清单过大')
            manifest=json.loads(z.read('manifest.json'))
            if manifest.get('format')!='zdb-sqlite-backup' or manifest.get('version')!=1:
                raise ValueError('不支持的备份格式')
            size=z.getinfo('database.sqlite').file_size
            if size>max_bytes or size!=manifest.get('database_size'): raise ValueError('数据库大小不符或超限')
            digest=hashlib.sha256()
            count=0
            with z.open('database.sqlite') as src, snapshot.open('xb') as dst:
                while True:
                    block=src.read(1024*1024)
                    if not block: break
                    count+=len(block)
                    if count>max_bytes: raise ValueError('数据库超限')
                    digest.update(block);dst.write(block)
                dst.flush();os.fsync(dst.fileno())
            if count!=size or digest.hexdigest()!=manifest.get('database_sha256'):
                raise ValueError('数据库校验值不符')
        if integrity(snapshot)!=manifest.get('schema_version'): raise ValueError('数据库版本不符')
        return manifest

def _restore_locked(archive, destination, max_bytes, audit):
    archive, destination=Path(archive).resolve(),Path(destination).resolve()
    # A stale WAL/SHM/journal must never be combined with a restored database.
    if any(Path(str(destination)+suffix).exists() for suffix in ('','-wal','-shm','-journal')):
        raise ValueError('恢复目标或其附属文件已存在，拒绝覆盖')
    destination.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='zdb-restore-private-') as temporary:
        snapshot=Path(temporary)/'database.sqlite'
        manifest=_extract_verified_archive(archive,snapshot,max_bytes)
        def guard():
            if any(Path(str(destination)+suffix).exists() for suffix in ('','-wal','-shm','-journal')):
                raise ValueError('恢复发布前发现目标或附属文件，停止发布并保留现场')
        publish_new(snapshot,destination,audit=audit,guard=guard)
        return manifest

def restore(archive, destination, max_bytes=4*1024**3, audit=None):
    audit=audit or AuditLog()
    audit.record('restore_begin',destination,archive=str(Path(archive).resolve()))
    try:
        with WriterLock(destination):
            manifest=_restore_locked(archive,destination,max_bytes,audit)
            audit.record('restore_completed',destination,sha256=manifest['database_sha256'])
            return manifest
    except Exception as error:
        try:audit.record('restore_failed',destination,error=repr(error))
        except Exception:pass
        raise

def backup(source, destination, audit=None):
    audit=audit or AuditLog()
    try:
        manifest=_backup(source,destination,audit)
        audit.record('backup_completed',destination,sha256=file_sha256(destination))
        return manifest
    except Exception as error:
        try:audit.record('backup_failed',destination,error=repr(error))
        except Exception:pass
        raise

def verify_archive(archive,validator=None,max_bytes=4*1024**3,audit=None):
    """Restore privately and verify every byte without a second 1.3GB publish.

    Uses the exact restore extractor and refuses malformed manifests/CRC/SHA.
    No production pointer is changed. Actual user restores still use restore().
    """
    audit=audit or AuditLog();started=time.perf_counter()
    with tempfile.TemporaryDirectory(prefix='zdb-archive-verification-') as directory:
        snapshot=Path(directory)/'database.sqlite'
        extraction=time.perf_counter()
        manifest=_extract_verified_archive(archive,snapshot,max_bytes)
        extract_seconds=time.perf_counter()-extraction
        result=validator(snapshot) if validator else {'status':'passed'}
        if result.get('status')!='passed':raise ValueError('备份恢复后的业务核对未通过')
        audit.record('archive_restored_and_verified',archive,sha256=manifest['database_sha256'],database_size=manifest['database_size'])
        return {'manifest':manifest,'verification':result,'extract_seconds':extract_seconds,'seconds':time.perf_counter()-started}
