"""Single-writer integration prototype; no UI or production import yet."""
import json
from pathlib import Path
from ledger_engine import step,zero
from storage_core import Store
from storage_policy import active_database_path

class Ledger:
    def __init__(self,path=None,initial='2000',audit=None):
        self.path=Path(path).resolve() if path is not None else active_database_path().resolve()
        self.store=Store(self.path,audit=audit)
        self.store.db.execute('CREATE TABLE IF NOT EXISTS configuration(key TEXT PRIMARY KEY,value TEXT NOT NULL)')
        old=self.store.db.execute("SELECT value FROM configuration WHERE key='initial'").fetchone()
        if old and old[0]!=str(initial):
            self.store.close();raise ValueError('初始资金与已保存配置不同')
        self.initial=str(initial)
        self.store.db.execute("INSERT OR IGNORE INTO configuration VALUES('initial',?)",(self.initial,))
        self.store.db.commit()

    def record(self,request_id,event,row=None):
        payload=json.dumps(event,ensure_ascii=False,sort_keys=True,allow_nan=False)
        existing=self.store.db.execute('SELECT id,payload,state FROM events WHERE request_id=?',(request_id,)).fetchone()
        if existing:
            if existing[1]!=payload:raise ValueError('提交编号冲突')
            return json.loads(existing[2])
        status=self.store.status()
        previous=status['state'] or zero()
        if row is None:
            boundary=previous['S']>0 and previous['S']%2500==0 and previous.get('E') in ('B','P')
            row=11 if boundary else previous.get('_input_row',10)+1
        if isinstance(row,bool) or not isinstance(row,int) or row<11:
            raise ValueError('输入行号无效')
        # AE is a worksheet row pointer, not a financial or round state.
        if row==11:previous['AE']=0
        state,valid=step(previous,event,row,self.initial)
        state['_input_row']=row
        self.store.append(request_id,event,state,valid)
        return state

    def close(self):self.store.close()
