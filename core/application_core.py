"""Single-writer integration prototype; no UI or production import yet."""
import json
from decimal import Decimal, InvalidOperation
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
        # Keep legacy replay semantics in ledger_engine.step unchanged, but
        # reject invalid modern B/P stakes at this direct ledger boundary.
        # Otherwise step() converts a negative stake to zero silently when
        # callers bypass the desktop Controller validation.
        if event.get('_rules')=='20261020' and str(event.get('a') or '').strip().upper() in ('B','P'):
            stake=event.get('b')
            if stake is not None and str(stake).strip():
                try:parsed=Decimal(str(stake))
                except (InvalidOperation,ValueError,TypeError):
                    raise ValueError('下注金额无效，不能作为零元下注保存')
                # Match the Controller's modern money boundary: a direct
                # caller must not persist sub-cent losses or stakes above
                # the supported single-entry limit. Legacy replay is intact.
                if (not parsed.is_finite() or parsed < 0 or
                        parsed > Decimal('1000000000') or
                        parsed != parsed.quantize(Decimal('.01'))):
                    raise ValueError('下注金额无效、为负数、超过十亿或包含不足一分的小数')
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
