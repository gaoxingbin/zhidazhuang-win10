"""Read-only streaming history export; bounded memory and no file overwrite."""
import csv,hashlib,json
from pathlib import Path
import sqlite3
from decimal import Decimal
from result_notation import translate

def connect(path):return sqlite3.connect(Path(path).resolve().as_uri()+'?mode=ro',uri=True)

def export_history(database,destination,start_count=1,end_count=None):
    if isinstance(start_count,bool) or not isinstance(start_count,int) or start_count<1:
        raise ValueError('起始口数无效')
    if end_count is not None and (isinstance(end_count,bool) or not isinstance(end_count,int) or end_count<start_count):
        raise ValueError('结束口数无效')
    db=connect(database);count=0
    try:
        setting=db.execute("SELECT value FROM modification_settings WHERE key='direction'").fetchone() if db.execute("SELECT 1 FROM sqlite_master WHERE name='modification_settings'").fetchone() else None
        direction=setting[0] if setting else 'B'
        query='SELECT id,state FROM events WHERE valid=1 AND global_count>=?'
        args=[start_count]
        if end_count is not None:query+=' AND global_count<=?';args.append(end_count)
        query+=' ORDER BY id'
        with Path(destination).open('x',encoding='utf-8-sig',newline='') as f:
            writer=csv.writer(f)
            writer.writerow(['事件序号','全局有效口数','结果（B=闲赢/P=庄输）' if direction=='P' else '庄闲','本口盈亏','所属回合','本回合差','历史差','历史盈亏','累计资金存取'])
            for event_id,raw in db.execute(query,args):
                state=json.loads(raw)
                state['E']=translate(state['E'],direction)
                writer.writerow([event_id]+[state[k] for k in 'S E D R F K L V'.split()]);count+=1
        return count
    finally:db.close()

def export_cash_events(database,destination):
    db=connect(database);count=0
    try:
        with Path(destination).open('x',encoding='utf-8-sig',newline='') as f:
            w=csv.writer(f);w.writerow(['事件序号','当时有效口数','存取金额','累计资金存取'])
            for eid,p,s in db.execute('SELECT id,payload,state FROM events ORDER BY id'):
                payload,state=json.loads(p),json.loads(s);amount=payload.get('u')
                if isinstance(amount,(int,float)) and not isinstance(amount,bool) and amount!=0:
                    w.writerow([eid,state['S'],amount,state['V']]);count+=1
        return count
    finally:db.close()

def export_rounds(database,destination):
    db=connect(database);count=0
    try:
        initial=db.execute("SELECT value FROM configuration WHERE key='initial'").fetchone()[0]
        has_virtual=db.execute("SELECT 1 FROM sqlite_master WHERE name='virtual_metadata'").fetchone()
        origin=db.execute("SELECT value FROM virtual_metadata WHERE key='initial_origin'").fetchone()[0] if has_virtual else initial
        with Path(destination).open('x',encoding='utf-8-sig',newline='') as f:
            w=csv.writer(f);w.writerow(['回合号','回合盈亏','结束类型','结束历史口数','回合口数','结算资金','历史净盈亏'])
            for raw, in db.execute('SELECT state FROM events ORDER BY id'):
                s=json.loads(raw)
                if s['W']!='':
                    if has_virtual:s['AC']=str(Decimal(s['AC'])+Decimal(initial)-Decimal(s.get('_initial',origin)))
                    w.writerow([s[k] for k in 'W X Y Z AB AC AD'.split()]);count+=1
        return count
    finally:db.close()

def recover_source(database,sha256,destination):
    db=connect(database)
    try:
        row=db.execute('SELECT workbook FROM source_archives WHERE sha256=?',(sha256,)).fetchone()
        if not row:raise ValueError('没有对应原始文件档案')
        raw=row[0]
        if hashlib.sha256(raw).hexdigest()!=sha256:raise ValueError('原始档案校验失败')
        with Path(destination).open('xb') as f:f.write(raw)
    finally:db.close()

