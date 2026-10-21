"""Current release policy. Higher limits require a future tested release."""
# Latest Windows 10 user-installable candidate; production approval requires Dell checks.
APP_VERSION='0.5.1'
APP_NAME='只打庄300万口'
EXCEL_STANDARD='只打庄主版'
SUPPORTED_SCHEMA=3
RELEASE_RECORD_LIMIT=3_000_000

def record_limit(db):
    version=db.execute('PRAGMA user_version').fetchone()[0]
    if version>SUPPORTED_SCHEMA:raise ValueError('数据库版本较新，请使用相应版本程序，停止写入')
    exists=db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='application_metadata'").fetchone()
    row=db.execute("SELECT value FROM application_metadata WHERE key='record_limit'").fetchone() if exists else None
    limit=int(row[0]) if row else RELEASE_RECORD_LIMIT
    if limit<=0 or limit>RELEASE_RECORD_LIMIT:raise ValueError('数据库容量超出当前程序已验收范围，请使用对应升级版本')
    return limit

