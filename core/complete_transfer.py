"""Whole-database transfer; never merges or recalculates the source ledger."""
from contextlib import ExitStack
from pathlib import Path
import json, sqlite3, tempfile, time, uuid
from backup_core import backup, restore, verify_archive, file_sha256
from file_guard import WriterLock
from health_check import check_database
from storage_policy import local_data_directory
from upgrade_core import logical_fingerprint, atomic_json


def edition_directory():
    # A separate profile protects the still-in-use 0.5.1 database.
    return local_data_directory().with_name('ZhiDaZhuang16-Compact-v0522')


def legacy_source():
    """Find the newest SAME-DIRECTION old profile, without using another account.

    Older 41 builds could use the shared ZhiDaZhuang16 path. Check direction
    before selecting it; an unknown/mismatched account requires manual choice.
    """
    from edition import DIRECTION
    base = local_data_directory()
    prefix = 'ZhiDaZhuang81858-B' if DIRECTION == 'B' else 'ZhiDaXian81858-P'
    roots = [base.with_name(prefix + '-58'), base.with_name(prefix + '-57'), base.with_name(prefix + '-56'), base.with_name(prefix + '-55'), base.with_name(prefix + '-54'), base.with_name(prefix + '-53'), base.with_name(prefix + '-52'), base.with_name(prefix + '-51'), base.with_name(prefix + '-50'), base.with_name(prefix + '-49'), base.with_name(prefix + '-48'), base.with_name(prefix + '-47'), base.with_name(prefix + '-46'), base.with_name(prefix + '-45'), base.with_name(prefix + '-44'), base.with_name(prefix + '-43'), base.with_name(prefix + '-42'), base.with_name(prefix + '-41'), base.with_name(prefix + '-40'),
             base.with_name(prefix + '-39'), base,
             base.with_name('ZhiDaZhuang16-Compact-v0521'),
             base.with_name('ZhiDaZhuang16-Compact-v052'),
             base.with_name('ZhiDaZhuang16-Import0511')]
    for root in roots:
        for candidate in (root / 'active.json', root / 'records.sqlite'):
            if not candidate.is_file():
                continue
            try:
                database, _ = resolve_database(candidate)
                connection = sqlite3.connect(database.resolve().as_uri() + '?mode=ro', uri=True)
                try:
                    row = connection.execute(
                        "SELECT value FROM modification_settings WHERE key='direction'"
                    ).fetchone()
                finally:
                    connection.close()
                if row and row[0] == DIRECTION:
                    return candidate
            except (OSError, ValueError, KeyError, sqlite3.Error, json.JSONDecodeError):
                # Never guess which edition owns an unreadable legacy account.
                continue
    return None

def resolve_database(selection):
    path = Path(selection).resolve()
    if path.is_dir():
        path = path / 'active.json'
    if path.name == 'active.json':
        pointer = json.loads(path.read_text(encoding='utf-8'))
        if pointer.get('format') != 1:
            raise ValueError('旧版数据配置格式无效')
        root = path.parent.resolve()
        database = (root / pointer['database']).resolve()
        if root not in database.parents:
            raise ValueError('旧版数据路径超出数据目录')
        return database, root
    return path, None


def complete_fingerprint(path):
    result = logical_fingerprint(path)
    db = sqlite3.connect(Path(path).resolve().as_uri() + '?mode=ro', uri=True)
    try:
        result['_schema_version'] = db.execute('PRAGMA user_version').fetchone()[0]
        # The original upgrade fingerprint deliberately omits this table.
        result['_application_metadata'] = db.execute('SELECT * FROM application_metadata ORDER BY key').fetchall() if db.execute("SELECT 1 FROM sqlite_master WHERE name='application_metadata'").fetchone() else None
        result['_database_objects'] = db.execute("SELECT type,name,tbl_name,sql FROM sqlite_master ORDER BY type,name").fetchall()
        result['_sequences'] = db.execute('SELECT * FROM sqlite_sequence ORDER BY name').fetchall() if db.execute("SELECT 1 FROM sqlite_master WHERE name='sqlite_sequence'").fetchone() else None
        return result
    finally:
        db.close()


def import_complete(workspace, selection, hook=None):
    """Call only after closing the target Controller; source must be closed too.

    ZIPs are immutable, self-contained backups. A raw DB/profile is snapshotted
    with SQLite's backup API (including committed WAL), under the legacy locks.
    All tables/settings/schema are checked before publishing the new pointer.
    """
    hook = hook or (lambda phase: None)
    selection = Path(selection).resolve()
    report = {}
    with tempfile.TemporaryDirectory(prefix='zdb-complete-import-') as temporary:
        temp = Path(temporary)
        if selection.suffix.lower() == '.zip':
            archive = temp / 'selected.zip'
            # Copy once: verification and restore consume the same selected bytes.
            with selection.open('rb') as source, archive.open('xb') as target:
                import shutil
                shutil.copyfileobj(source, target, 1024 * 1024)
            verify_archive(archive, lambda path: check_database(path, True), audit=workspace.audit)
        else:
            database, source_root = resolve_database(selection)
            if not database.is_file():
                raise ValueError('找不到旧版数据库；请选择完整备份或旧版active.json')
            if database == workspace.active_path():
                return {'status': 'already_current', 'database': str(database)}
            with ExitStack() as locks:
                if source_root is not None:
                    locks.enter_context(WriterLock(source_root / '.profile-operation'))
                    if resolve_database(selection)[0] != database:
                        raise ValueError('旧版数据在选择后已切换，请关闭旧版后重试')
                locks.enter_context(WriterLock(database))
                original_hash = file_sha256(database)
                archive = temp / 'source.zip'
                backup(database, archive, audit=workspace.audit)
                if file_sha256(database) != original_hash:
                    raise ValueError('旧版数据仍在变化，请关闭旧版后重试')
                report['source_sha256'] = original_hash
        snapshot = temp / 'snapshot.sqlite'
        restore(archive, snapshot, audit=workspace.audit)
        verification = check_database(snapshot, True)
        if verification['status'] != 'passed':
            raise ValueError('导入文件全量核对未通过，现有数据保持不变')
        expected = complete_fingerprint(snapshot)
        if complete_fingerprint(workspace.active_path()) == expected:
            return {'status': 'already_current', 'verification': verification, 'database': str(workspace.active_path())}
        hook('source_verified')
        def verify_candidate(candidate):
            if complete_fingerprint(candidate) != expected:
                raise ValueError('导入前后完整数据不一致，停止切换')
        outcome = workspace.restore_backup(archive,hook,candidate_validator=verify_candidate)
        report.update(outcome, verification=verification, table_fingerprint=expected)
        return report


