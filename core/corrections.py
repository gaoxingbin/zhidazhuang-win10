"""Versioned B/P/stake corrections; never update the active database in place."""
from pathlib import Path
import json,sqlite3,time,uuid
from backup_core import backup,restore,integrity,file_sha256
from file_guard import WriterLock
from ledger_engine import step,zero,numeric,decimal
from health_check import check_database
def correct_event(workspace,count,result,bet=None,reason='',hook=None):
    from upgrade_core import atomic_json
    if isinstance(count,bool) or not isinstance(count,int) or count<1:raise ValueError('请输入需要修改的全局口数')
    result=str(result).strip().upper()
    if result not in ('B','P'):raise ValueError('修改后的结果须为B或P；本版本不删除有效记录')
    if bet is not None and (not numeric(bet) or decimal(bet)<0):raise ValueError('注额须为有效非负数')
    if integrity(workspace.active_path())>=3:
        from history_edit import prepare_edit,finish_edit
        connection=sqlite3.connect(workspace.active_path())
        try:row=connection.execute('SELECT id FROM events WHERE global_count=? AND valid=1',(count,)).fetchone()
        finally:connection.close()
        if row is None:raise ValueError('该口不存在')
        patch={'a':result}
        if bet is not None:patch['b']=bet
        plan=prepare_edit(workspace,{row[0]:patch},reason=reason,hook=hook)
        if plan['requires_confirmation']:
            finish_edit(workspace,plan['ticket'],approve=False)
            raise ValueError('回合归属将变化，请使用选中口更正并确认虚拟追加归属预览')
        return finish_edit(workspace,plan['ticket'],hook=hook)
    hook=hook or (lambda phase:None)
    with workspace.profile_lock():
        source=workspace.active_path()
        with WriterLock(source):
            connection=sqlite3.connect(source.as_uri()+'?mode=ro',uri=True)
            try:original=connection.execute('SELECT id,payload FROM events WHERE valid=1 AND global_count=?',(count,)).fetchone()
            finally:connection.close()
            if original is None:raise ValueError('该口记录不存在')
            event_id,raw=original;replacement=json.loads(raw);replacement['a']=result
            probe=sqlite3.connect(source.as_uri()+'?mode=ro',uri=True)
            try:
                if probe.execute("SELECT 1 FROM sqlite_master WHERE name='virtual_entries'").fetchone() and probe.execute('SELECT 1 FROM virtual_entries LIMIT 1').fetchone():
                    raise ValueError('已有虚拟追加流水，错口更正的跨回合归属重算尚未验收；已停止修改，全部历史保留')
            finally:probe.close()
            if bet is not None:replacement['b']=bet
            if bet==0:replacement['_rules']='20261020'
            original_hash=file_sha256(source);pointer=json.loads(workspace.pointer.read_text(encoding='utf-8'))
            operation=str(time.time_ns())+'-'+uuid.uuid4().hex
            archive=workspace.root/'backups'/('before-correction-'+operation+'.zip')
            candidate=workspace.root/'databases'/('corrected-'+operation)/'records.sqlite'
            backup(source,archive,workspace.audit);restore(archive,candidate,audit=workspace.audit)
            status_file=workspace.root/'upgrades'/('correction-'+operation)/'status.json'
            status={'status':'prepared','old_pointer':pointer,'old_sha256':original_hash,'backup':str(archive.relative_to(workspace.root)),'candidate':str(candidate.relative_to(workspace.root)),'operation':'correct_event'}
            atomic_json(status_file,status)
            try:
                hook('after_backup');db=sqlite3.connect(candidate)
                try:
                    initial=db.execute("SELECT value FROM configuration WHERE key='initial'").fetchone()[0]
                    prior=db.execute('SELECT state FROM events WHERE id<? ORDER BY id DESC LIMIT 1',(event_id,)).fetchone()
                    previous=json.loads(prior[0]) if prior else zero()
                    db.execute('PRAGMA synchronous=FULL');db.execute('BEGIN IMMEDIATE')
                    updates=[];replayed=0
                    for eid,payload,old_state,old_valid,global_count in db.execute('SELECT id,payload,state,valid,global_count FROM events WHERE id>=? ORDER BY id',(event_id,)):
                        payload=replacement if eid==event_id else json.loads(payload)
                        row=json.loads(old_state).get('_input_row')
                        if row is None:raise ValueError('旧记录缺少输入行信息，不猜测改写历史')
                        if row==11:previous['AE']=0
                        computed,valid=step(previous,payload,row,initial);computed['_input_row']=row
                        if int(valid)!=old_valid or computed['S']!=global_count:raise ValueError('修改改变有效口数，不符合当前安全修改范围')
                        updates.append((json.dumps(payload,ensure_ascii=False,sort_keys=True,allow_nan=False),json.dumps(computed,ensure_ascii=False,sort_keys=True,allow_nan=False),eid))
                        previous=computed;replayed+=1
                        if len(updates)==500:db.executemany('UPDATE events SET payload=?,state=? WHERE id=?',updates);updates=[]
                    if updates:db.executemany('UPDATE events SET payload=?,state=? WHERE id=?',updates)
                    db.execute('UPDATE batches SET closing_state=(SELECT state FROM events WHERE id=batches.closing_event)')
                    db.execute('CREATE TABLE IF NOT EXISTS correction_history(operation TEXT PRIMARY KEY,event_id INTEGER,old_payload TEXT,new_payload TEXT,reason TEXT,old_database_sha256 TEXT)')
                    db.execute('INSERT INTO correction_history VALUES(?,?,?,?,?,?)',(operation,event_id,raw,json.dumps(replacement,ensure_ascii=False,sort_keys=True),reason,original_hash))
                    # Automatic backup names include configuration: a new
                    # history revision must never collide with a pre-edit file.
                    db.execute("INSERT OR REPLACE INTO configuration VALUES('history.revision',?)",(operation,))
                    db.commit()
                    if db.execute('PRAGMA wal_checkpoint(TRUNCATE)').fetchone()[0]:raise RuntimeError('更正库检查点未完成')
                finally:db.close()
                verification=check_database(candidate,True)
                if verification['status']!='passed' or file_sha256(source)!=original_hash:raise ValueError('修改后核对失败或旧库变化，停止切换')
                hook('after_replay');status['status']='activating';atomic_json(status_file,status)
                workspace._point(candidate,integrity(candidate));hook('after_activation')
                status['status']='completed';atomic_json(status_file,status)
                workspace.audit.record('history_correction_completed',candidate,global_count=count,replayed_events=replayed,source_sha256=original_hash)
                return {'status':'completed','database':str(candidate),'original_database':str(source),'safety_backup':str(archive),'replayed_events':replayed,'verification':verification}
            except BaseException:
                atomic_json(workspace.pointer,pointer);status['status']='rolled_back';atomic_json(status_file,status);raise
