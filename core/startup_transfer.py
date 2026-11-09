"""One-time, isolated-profile continuation using the verified complete importer."""
from pathlib import Path
import json,sqlite3
from complete_transfer import resolve_database,import_complete
from upgrade_core import atomic_json

def source_details(candidate,direction):
    database,_=resolve_database(candidate)
    db=sqlite3.connect(database.resolve().as_uri()+'?mode=ro',uri=True)
    try:
        row=db.execute("SELECT value FROM modification_settings WHERE key='direction'").fetchone()
        if not row or row[0]!=direction:return None
        count=db.execute('SELECT COUNT(*) FROM events WHERE valid=1').fetchone()[0]
        return {'source':str(candidate),'count':count} if count else None
    finally:db.close()

def find_previous(directory):
    from edition import PROFILE,DIRECTION
    prefix,_,version=PROFILE.rpartition('-')
    if not version.isdigit():return None
    candidates=[]
    for folder in Path(directory).parent.glob(prefix+'-*'):
        suffix=folder.name[len(prefix)+1:]
        if suffix.isdigit() and int(suffix)<int(version):candidates.append((int(suffix),folder))
    for _,folder in sorted(candidates,reverse=True):
        for candidate in (folder/'active.json',folder/'records.sqlite'):
            if not candidate.is_file():continue
            try:
                result=source_details(candidate,DIRECTION)
                if result:return result
            except (OSError,ValueError,KeyError,sqlite3.Error,json.JSONDecodeError):pass
    return None

def automatically_continue(controller,first_launch,reopen):
    workspace=controller.workspace
    marker=workspace.root/'startup-import.json'
    previous=json.loads(marker.read_text(encoding='utf-8')) if marker.exists() else {}
    if previous.get('status')=='done':return controller
    # Existing hands, cash entries or corrections always take precedence.
    if controller.ledger.store.db.execute('SELECT COUNT(*) FROM events').fetchone()[0]:
        atomic_json(marker,{'status':'done','reason':'existing_data'})
        return controller
    if not first_launch and previous.get('status')!='pending':return controller
    atomic_json(marker,{'status':'pending'})
    source=find_previous(workspace.root)
    if source is None:
        atomic_json(marker,{'status':'done','reason':'no_nonempty_source'})
        return controller
    controller.close(False)
    try:
        import_complete(workspace,source['source'])
        workspace.audit.close()
        replacement=reopen(workspace.root)
        if replacement.ledger.store.status()['count']!=source['count']:
            replacement.close(False);replacement.workspace.audit.close()
            raise ValueError('自动导入后的口数核对未通过，请从完整备份手动导入')
        atomic_json(marker,dict(source,status='done'))
        replacement.startup_import_result=source
        return replacement
    except Exception as error:
        workspace.audit.close()
        raise RuntimeError('自动接续旧版未完成；请保存并关闭旧版，再重新打开新版。旧数据保留。原因：'+str(error)) from error
