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
        # Reject malformed IDs before any state or ledger work. An explicit
        # empty retry ID must not become a distinct real-money event.
        if not isinstance(request_id,str) or not request_id.strip():
            raise ValueError('缺少唯一提交编号')
        # Preserve retries of already persisted events verbatim, including
        # older events written before modern direct-call normalization.
        try:
            raw_payload=json.dumps(event,ensure_ascii=False,sort_keys=True,allow_nan=False)
        except (TypeError,ValueError):
            # Decimal inputs require normalization before JSON serialization.
            raw_payload=None
        existing=self.store.db.execute('SELECT id,payload,state FROM events WHERE request_id=?',(request_id,)).fetchone()
        if existing and raw_payload is not None and existing[1]==raw_payload:
            return json.loads(existing[2])
        # Controller.amount() produces numeric values. Direct Ledger callers
        # may pass valid decimal strings, which ledger_engine.numeric() would
        # otherwise treat as a zero-dollar observation. Normalize NEW modern
        # events before persisting them so every future replay sees the same
        # numeric value. Do not reinterpret historical stored payloads.
        normalized=dict(event)
        if event.get('_rules')=='20261020':
            def modern_money(value,allow_negative=False):
                try:
                    parsed=Decimal(str(value).strip())
                except (InvalidOperation,ValueError,TypeError):
                    raise ValueError('下注金额无效或现金调整金额无效')
                if (not parsed.is_finite() or
                        (parsed<0 and not allow_negative) or
                        abs(parsed)>Decimal('1000000000') or
                        parsed!=parsed.quantize(Decimal('.01'))):
                    raise ValueError('下注金额无效或现金调整金额无效：超限或不足一分')
                # Decimal cannot be JSON-encoded; exact cent amounts up to
                # 1bn are losslessly representable through str(float).
                if isinstance(value,(str,Decimal)):
                    result=int(parsed) if parsed==parsed.to_integral_value() else float(parsed)
                    if Decimal(str(result))!=parsed:
                        raise ValueError('金额无法无损表示')
                    return result
                return value
            if str(event.get('a') or '').strip().upper() in ('B','P'):
                stake=event.get('b')
                if stake is not None and str(stake).strip():
                    normalized['b']=modern_money(stake)
            if 'u' in event:
                normalized['u']=modern_money(event['u'],allow_negative=True)
        payload=json.dumps(normalized,ensure_ascii=False,sort_keys=True,allow_nan=False)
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
        state,valid=step(previous,normalized,row,self.initial)
        state['_input_row']=row
        self.store.append(request_id,normalized,state,valid)
        return state

    def close(self):self.store.close()
