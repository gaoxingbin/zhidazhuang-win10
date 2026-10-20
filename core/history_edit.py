"""Staged history revisions with stable event IDs and explicit virtual ownership review."""
from pathlib import Path
from decimal import Decimal
import json,sqlite3,time,uuid
from backup_core import backup,restore,file_sha256,integrity
from file_guard import WriterLock
from ledger_engine import step,zero
from health_check import check_database

def dump(value):return json.dumps(value,ensure_ascii=False,sort_keys=True,allow_nan=False)

def verify_replay(path):
    db=sqlite3.connect(Path(path).resolve().as_uri()+'?mode=ro',uri=True)
    try:
        initial=db.execute("SELECT value FROM configuration WHERE key='initial'").fetchone()[0]
        previous=zero();total=0
        for eid,payload,raw,flag,count in db.execute('SELECT id,payload,state,valid,global_count FROM events ORDER BY id'):
            state=json.loads(raw);row=state['_input_row']
            if row==11:previous['AE']=0
            computed,valid=step(previous,json.loads(payload),row,initial);computed['_input_row']=row
            if computed!=state or int(valid)!=flag or count!=computed['S']:raise ValueError('全历史逐字段重算不符：事件'+str(eid))
            previous=computed;total+=1
        return {'status':'passed','events':total,'state':previous}
    finally:db.close()

def prepare_edit(workspace,edits=None,deletes=(),reason='',hook=None):
    from upgrade_core import atomic_json,logical_fingerprint
    edits={eid:dict(patch) for eid,patch in (edits or {}).items()};deletes=set(deletes);hook=hook or (lambda phase:None)
    selected=set(edits)|deletes
    if not selected or any(type(x)!=int or x<1 for x in selected) or set(edits)&deletes:raise ValueError('请选择有效记录；修改和删除不能重叠')
    for eid,patch in edits.items():
        if not patch or set(patch)-{'a','b'}:raise ValueError('仅允许修改B/P或下注金额')
        if 'a' in patch and patch['a'] not in ('B','P'):raise ValueError('结果必须为B或P')
        if 'b' in patch:
            value=Decimal(str(patch['b']))
            if not value.is_finite() or value<0 or value>1000000000 or value!=value.quantize(Decimal('.01')):raise ValueError('注额须为非负数且最多两位小数')
            normalized=int(value) if value==value.to_integral_value() else float(value)
            if Decimal(str(normalized))!=value:raise ValueError('注额无法无损保存')
            patch['b']=normalized
    with workspace.profile_lock():
      source=workspace.active_path()
      with WriterLock(source):
        probe=sqlite3.connect(source.as_uri()+'?mode=ro',uri=True)
        try:
            for eid in selected:
                if not probe.execute('SELECT 1 FROM events WHERE id=? AND valid=1',(eid,)).fetchone():raise ValueError('选择的记录已变化，请重新查询')
        finally:probe.close()
        digest=file_sha256(source);pointer=json.loads(workspace.pointer.read_text(encoding='utf-8'))
        operation=str(time.time_ns())+'-'+uuid.uuid4().hex
        archive=workspace.root/'backups'/('before-history-edit-'+operation+'.zip')
        candidate=workspace.root/'databases'/('history-edit-'+operation)/'records.sqlite'
        backup(source,archive,workspace.audit);restore(archive,candidate,audit=workspace.audit)
        if logical_fingerprint(source)!=logical_fingerprint(candidate):raise ValueError('完整备份恢复比对失败，保留原库')
        status_file=workspace.root/'upgrades'/('history-edit-'+operation)/'status.json'
        status={'status':'prepared','old_pointer':pointer,'old_sha256':digest,'backup':str(archive.relative_to(workspace.root)),'candidate':str(candidate.relative_to(workspace.root)),'operation':'history_edit'}
        atomic_json(status_file,status)
        try:
            hook('after_backup');db=sqlite3.connect(candidate);boundary_changed=False;maps=[];entry_maps=[]
            try:
                initial=db.execute("SELECT value FROM configuration WHERE key='initial'").fetchone()[0]
                db.execute('PRAGMA synchronous=FULL');db.execute('BEGIN IMMEDIATE')
                db.execute('DELETE FROM batches')
                db.execute('CREATE TABLE IF NOT EXISTS replay_rounds(round INTEGER PRIMARY KEY,anchor_event INTEGER NOT NULL)')
                db.execute('DELETE FROM replay_rounds')
                db.execute('CREATE TABLE IF NOT EXISTS history_edit_audit(operation TEXT,event_id INTEGER,old_payload TEXT,new_payload TEXT,reason TEXT,source_sha256 TEXT,PRIMARY KEY(operation,event_id))')
                previous=zero();previous_id=0;replayed=0
                for eid,payload,raw,old_valid in db.execute('SELECT id,payload,state,valid FROM events ORDER BY id'):
                    old_state=json.loads(raw);event=json.loads(payload)
                    if eid in deletes:event=dict(event,a=None,b=None,c=0,_deleted=True)
                    if eid in edits:
                        event.update(edits[eid]);event['_rules']='20261020'
                    row=11 if previous['S']>0 and previous['S']%2500==0 and previous.get('E') in ('B','P') else previous.get('_input_row',10)+1
                    if row==11:previous['AE']=0
                    computed,valid=step(previous,event,row,initial);computed['_input_row']=row
                    if valid and (previous['S']==0 or computed['R']!=previous['R']):db.execute('INSERT INTO replay_rounds VALUES(?,?)',(computed['R'],previous_id))
                    boundary_changed=boundary_changed or computed['R']!=old_state['R'] or bool(computed['F']==0)!=bool(old_state['F']==0) or int(valid)!=old_valid
                    serialized=dump(computed)
                    db.execute('UPDATE events SET payload=?,state=?,valid=?,global_count=? WHERE id=?',(dump(event),serialized,int(valid),computed['S'],eid))
                    if valid and computed['S']%2500==0:
                        n=computed['S'];db.execute('INSERT INTO batches VALUES(?,?,?,?,?)',(n//2500,n-2499,n,eid,serialized))
                    if eid in selected:db.execute('INSERT INTO history_edit_audit VALUES(?,?,?,?,?,?)',(operation,eid,payload,dump(event),reason,digest))
                    previous=computed;previous_id=eid;replayed+=1
                has_virtual=db.execute("SELECT 1 FROM sqlite_master WHERE name='virtual_sessions'").fetchone()
                entry_count=0
                if has_virtual:
                    entry_count=db.execute('SELECT COUNT(*) FROM virtual_entries').fetchone()[0]
                    sessions=db.execute('SELECT s.id,s.real_round,s.anchor_event,p.kind FROM virtual_sessions s JOIN virtual_provenance p ON p.session_id=s.id ORDER BY s.id').fetchall()
                    for sid,old_round,old_anchor,kind in sessions:
                        item=db.execute('SELECT state FROM events WHERE id=?',(old_anchor,)).fetchone()
                        anchored=json.loads(item[0]) if item else zero()
                        number=1 if anchored['S']==0 else anchored['R']+int(anchored['F']==0)
                        if kind=='auto':
                            following=db.execute('SELECT state FROM events WHERE id>? AND valid=1 ORDER BY id LIMIT 1',(old_anchor,)).fetchone()
                            if following:number=json.loads(following[0])['R']
                        opening=db.execute('SELECT anchor_event FROM replay_rounds WHERE round=?',(number,)).fetchone()
                        anchor=old_anchor if kind=='manual' else opening[0] if opening else old_anchor
                        amount=db.execute('SELECT COUNT(*) FROM virtual_entries WHERE session_id=?',(sid,)).fetchone()
                        maps.append({'session':sid,'old_round':old_round,'new_round':number,'old_anchor':old_anchor,'new_anchor':anchor,'kind':kind,'entries':amount[0]})
                        db.execute('UPDATE virtual_sessions SET real_round=?,anchor_event=? WHERE id=?',(number,anchor,sid))
                    original_rounds={sid:r for sid,r,a,k in sessions}
                    for request,sid,value,created,anchor in db.execute('SELECT v.request_id,v.session_id,v.amount,v.created_ns,a.event_id FROM virtual_entries v LEFT JOIN virtual_entry_anchors a ON a.request_id=v.request_id').fetchall():
                        mapped=db.execute('SELECT real_round FROM virtual_sessions WHERE id=?',(sid,)).fetchone()[0]
                        destination=sid;number=mapped
                        if anchor is not None:
                            raw=db.execute('SELECT state FROM events WHERE id=?',(anchor,)).fetchone()
                            point=json.loads(raw[0]) if raw else zero()
                            number=1 if point['S']==0 else point['R']+int(point['F']==0)
                            if number!=mapped:
                                opening=db.execute('SELECT anchor_event FROM replay_rounds WHERE round=?',(number,)).fetchone()
                                base=opening[0] if opening else anchor
                                db.execute('INSERT INTO virtual_sessions(real_round,anchor_event,created_ns) VALUES(?,?,?)',(number,base,created))
                                destination=db.execute('SELECT last_insert_rowid()').fetchone()[0]
                                db.execute('INSERT INTO virtual_provenance VALUES(?,?,?,?)',(destination,original_rounds[sid],anchor,'auto'))
                                db.execute('UPDATE virtual_entries SET session_id=? WHERE request_id=?',(destination,request))
                        entry_maps.append({'request_id':request,'amount':value,'old_session':sid,'new_session':destination,'old_round':original_rounds[sid],'new_round':number,'anchor_event':anchor,'legacy_missing_anchor':anchor is None})
                    db.execute("INSERT OR REPLACE INTO configuration VALUES('virtual.revision',?)",(operation,))
                db.execute("INSERT OR REPLACE INTO configuration VALUES('history.revision',?)",(operation,));db.commit()
                if db.execute('PRAGMA wal_checkpoint(TRUNCATE)').fetchone()[0]:raise ValueError('候选库未完整保存')
            finally:db.close()
            full=check_database(candidate,True);replay=verify_replay(candidate)
            if full['status']!='passed' or file_sha256(source)!=digest:raise ValueError('全库核对未通过或原历史变化，拒绝切换')
            hook('after_replay')
            changed=any(x['old_round']!=x['new_round'] or x['old_anchor']!=x['new_anchor'] for x in maps)
            status.update(candidate_sha256=file_sha256(candidate),verification=full,replayed_events=replayed,virtual_mapping=maps,virtual_entry_mapping=entry_maps,requires_confirmation=bool(entry_count and (changed or boundary_changed)),entries_preserved=entry_count)
            atomic_json(status_file,status)
            return dict(status,ticket=str(status_file),database=str(candidate),original_database=str(source),safety_backup=str(archive))
        except BaseException:
            atomic_json(workspace.pointer,pointer);status['status']='rolled_back';atomic_json(status_file,status);raise

def finish_edit(workspace,ticket,approve=True,confirm_virtual=False,hook=None):
    from upgrade_core import atomic_json
    hook=hook or (lambda phase:None);ticket=Path(ticket).resolve()
    if workspace.root not in ticket.parents or ticket.name!='status.json':raise ValueError('更正凭据无效')
    with workspace.profile_lock():
      status=json.loads(ticket.read_text(encoding='utf-8'))
      if status['status']!='prepared':raise ValueError('更正已结束或重开后已安全取消，请重新选择')
      if not approve:status['status']='rolled_back';atomic_json(ticket,status);return {'status':'cancelled'}
      if status['requires_confirmation'] and not confirm_virtual:raise ValueError('回合归属发生变化，必须先确认逐笔追加的归属预览')
      source=workspace._inside(status['old_pointer']['database']);candidate=workspace._inside(status['candidate'])
      with WriterLock(source):
        if workspace.active_path()!=source or file_sha256(source)!=status['old_sha256'] or file_sha256(candidate)!=status['candidate_sha256']:raise ValueError('更正确认期间文件变化，停止切换')
        try:
            status['status']='activating';atomic_json(ticket,status);workspace._point(candidate,integrity(candidate));hook('after_activation')
            status.update(status='completed',virtual_confirmation=bool(confirm_virtual));atomic_json(ticket,status)
            workspace.audit.record('history_edit_completed',candidate,selected_backups=status['backup'],virtual_confirmation=bool(confirm_virtual))
            return dict(status,database=str(candidate),original_database=str(source),safety_backup=str(workspace._inside(status['backup'])))
        except BaseException:
            atomic_json(workspace.pointer,status['old_pointer']);status['status']='rolled_back';atomic_json(ticket,status);raise
