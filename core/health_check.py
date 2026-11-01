"""Read-only automatic checks; never repairs or invents missing records."""
from decimal import Decimal,ROUND_HALF_UP
from pathlib import Path
import json,sqlite3,time
from version_policy import record_limit

def check_database(path,full=True):
    started=time.perf_counter();connection=sqlite3.connect(Path(path).resolve().as_uri()+'?mode=ro',uri=True)
    findings=[]
    try:
        pragma='integrity_check' if full else 'quick_check'
        findings.append({'test':'SQLite完整性','passed':connection.execute('PRAGMA '+pragma).fetchall()==[('ok',)]})
        limit=record_limit(connection)
        row=connection.execute('SELECT id,global_count,state FROM events ORDER BY id DESC LIMIT 1').fetchone()
        config=dict(connection.execute('SELECT key,value FROM configuration'))
        if row:
            state=json.loads(row[2]);count=row[1]
            findings.append({'test':'当前容量与最终状态','passed':count==state['S'] and count<=limit})
            if full:
                batch_rows=connection.execute('SELECT batch_no,first_count,last_count,closing_event,closing_state FROM batches ORDER BY batch_no').fetchall()
                correct=len(batch_rows)==count//2500 and all(b==i and start==(i-1)*2500+1 and end==i*2500 and json.loads(closing)['S']==end for i,(b,start,end,eid,closing) in enumerate(batch_rows,1))
                total=Decimal(0);cash=Decimal(0);per_hand=True;sequence=True;cumulative=True;valid=0;banker=0
                # Every row is verified once, without a DISTINCT temporary tree.
                for event_id,global_count,payload,raw,valid_flag in connection.execute('SELECT id,global_count,payload,state,valid FROM events ORDER BY id'):
                    event,record=json.loads(payload),json.loads(raw)
                    value=event.get('u')
                    if isinstance(value,(int,float)) and not isinstance(value,bool):cash+=Decimal(str(value))
                    if valid_flag:
                        bet=Decimal(str(event.get('b') or 0));direction=str(event.get('a') or '').strip().upper()
                        if event.get('_rules')=='20261020':bet=max(Decimal(0),bet)
                        # Validate the direction saved on each hand, including
                        # older records which default to Banker. Current app
                        # settings cannot describe a mixed historical ledger.
                        wager_direction=event.get('_direction','B')
                        expected=((bet*(Decimal('.95') if wager_direction=='B' else Decimal(1))).quantize(Decimal('.01'),rounding=ROUND_HALF_UP)
                                  if direction==wager_direction else -bet)
                        per_hand=per_hand and wager_direction in ('B','P') and direction in ('B','P') and direction==record['E'] and Decimal(record['D'])==expected
                        total+=Decimal(record['D'])
                        valid+=1;banker+=int(direction=='B')
                        if valid%2500==0:
                            index=valid//2500-1
                            correct=correct and index<len(batch_rows) and batch_rows[index][3]==event_id and json.loads(batch_rows[index][4])==record
                    else:per_hand=per_hand and record['D']=='' and record['E']==''
                    sequence=sequence and global_count==valid and record['S']==valid
                    cumulative=cumulative and record['J']==banker and record['K']==2*banker-valid and Decimal(record['L'])==total and Decimal(record['V'])==cash
                findings.append({'test':'有效记录数、庄闲数与逐口全局序号','passed':sequence and valid==count and banker==state['J'] and state['K']==2*banker-valid})
                findings.append({'test':'每2500口批次连续性与完整期末状态','passed':correct})
                findings.append({'test':'逐口累计资金与历史统计','passed':cumulative})
                findings.append({'test':'逐口投注方向、庄95%/闲100%收益及累计盈亏','passed':per_hand and total==Decimal(state['L'])})
                findings.append({'test':'资金存取累计','passed':cash==Decimal(state['V'])})
            funds=str(Decimal(config.get('initial','2000'))+Decimal(state['L'])+Decimal(state['V']))
        else:count=0;funds=config.get('initial','2000');state=None
        if connection.execute('PRAGMA user_version').fetchone()[0]>=2:
            tables={r[0] for r in connection.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            virtual_ok={'virtual_sessions','virtual_entries','virtual_metadata'}<=tables
            if virtual_ok:
                try:
                    virtual_ok=not connection.execute('SELECT 1 FROM virtual_sessions s LEFT JOIN events e ON e.id=s.anchor_event WHERE s.anchor_event!=0 AND e.id IS NULL LIMIT 1').fetchone()
                    for session,value,owner in connection.execute('SELECT v.session_id,v.amount,s.id FROM virtual_entries v LEFT JOIN virtual_sessions s ON s.id=v.session_id'):
                        target=Decimal(value);virtual_ok=virtual_ok and owner is not None and target.is_finite() and target>0 and target==target.quantize(Decimal('.01'))
                except Exception:virtual_ok=False
            findings.append({'test':'虚拟流水独立表、金额与历史锚点完整性','passed':bool(virtual_ok)})
            if connection.execute('PRAGMA user_version').fetchone()[0]>=3:
                provenance_ok={'virtual_provenance','virtual_entry_anchors'}<=tables
                if provenance_ok:
                    provenance_ok=not connection.execute("SELECT 1 FROM virtual_sessions s LEFT JOIN virtual_provenance p ON p.session_id=s.id WHERE p.session_id IS NULL OR p.kind NOT IN ('auto','manual') OR p.origin_round<1 OR p.origin_anchor<0 LIMIT 1").fetchone()
                    provenance_ok=provenance_ok and not connection.execute('SELECT 1 FROM virtual_entry_anchors a LEFT JOIN virtual_entries v ON v.request_id=a.request_id LEFT JOIN events e ON e.id=a.event_id WHERE v.request_id IS NULL OR a.event_id<0 OR (a.event_id!=0 AND e.id IS NULL) LIMIT 1').fetchone()
                findings.append({'test':'虚拟追加原始归属和逐笔锚点安全检查','passed':bool(provenance_ok)})
        return {'status':'passed' if all(item['passed'] for item in findings) else 'failed','checks':findings,'valid_count':count,'funds':funds,'record_limit':limit,'seconds':time.perf_counter()-started,'full':full}
    finally:connection.close()
