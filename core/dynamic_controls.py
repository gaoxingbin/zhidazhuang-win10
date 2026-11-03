"""Display calculations transcribed from the frozen source workbook formulas."""
from decimal import Decimal,ROUND_HALF_UP
import json,time
from ledger_engine import decimal,numeric

def rounded(value,places=2):
    return decimal(value).quantize(Decimal(1).scaleb(-places),rounding=ROUND_HALF_UP)

def average(state,current):
    diff=state['F'] if current else state['K']
    profit=decimal(state['I'] if current else state['L'])
    if current:return profit if diff==0 else rounded(profit/abs(diff))
    if state['S']==0:return '—'
    return '已归零' if diff==0 else rounded(profit/abs(diff))

def interval(state,tiers,current):
    avg=average(state,current)
    upper=rounded(decimal(tiers[2])*Decimal('.85')/10,0)*10
    lower=rounded(abs(avg)*Decimal('1.5')) if isinstance(avg,Decimal) else ''
    if lower=='': text='—'
    elif lower>upper:text='超出常规区间'
    else:
        lower_text=format(lower,'.0f') if lower==rounded(lower,0) else format(lower,'.2f')
        text=lower_text+'～'+format(upper,'.0f')+'元'
    return {'average':avg,'lower':lower,'upper':upper,'special':decimal(tiers[3]),'text':text}

def preview(state,amount,direction):
    result={a:'' for a in 'B5 B6 B9 I7 K7 I8 K8 I9 K9'.split()}
    if not numeric(amount) or decimal(amount)<=0 or direction not in ('庄','闲'):return result
    amount=decimal(amount);d=1 if direction=='庄' else -1
    net=rounded(amount*Decimal('.95')) if direction=='庄' else amount
    profit=decimal(state['I']);diff=state['F'];history=decimal(state['L']);histdiff=state['K']
    result['B5']='自动归零' if diff+d==0 else rounded((profit+net)/abs(diff+d))
    result['B6']='自动归零' if diff-d==0 else rounded((profit-amount)/abs(diff-d))
    result['B9']=rounded(net)
    # I7 rounds the combined total, whereas B5 rounds the banker net first.
    result['I7']=rounded(history+(amount*Decimal('.95') if direction=='庄' else amount))
    result['K7']=rounded(history-amount)
    result['I8']=histdiff+d;result['K8']=histdiff-d
    result['I9']='' if result['I8']==0 else rounded(result['I7']/abs(result['I8']))
    result['K9']='' if result['K8']==0 else rounded(result['K7']/abs(result['K8']))
    return result

class Controls:
    def __init__(self,ledger):
        self.ledger=ledger
        with ledger.store.db:
            for side in ('current','history'):
                for index,default in enumerate(('30','100','200','300'),1):
                    ledger.store.db.execute('INSERT OR IGNORE INTO configuration VALUES(?,?)',(side+'.tier'+str(index),default))

    def tiers(self,side):
        if side not in ('current','history'):raise ValueError('统计侧无效')
        return [self.ledger.store.db.execute('SELECT value FROM configuration WHERE key=?',(side+'.tier'+str(i),)).fetchone()[0] for i in range(1,5)]

    def set_tier(self,side,index,amount):
        if side not in ('current','history') or isinstance(index,bool) or index not in (1,2,3,4):raise ValueError('注码位置无效')
        if not numeric(amount):raise ValueError('注码须为有限数字')
        with self.ledger.store.db:
            db=self.ledger.store.db
            db.execute('UPDATE configuration SET value=? WHERE key=?',(str(amount),side+'.tier'+str(index)))
            db.execute('CREATE TABLE IF NOT EXISTS money_tier_changes(id INTEGER PRIMARY KEY, anchor_event INTEGER NOT NULL, created_ns INTEGER NOT NULL, side TEXT NOT NULL, tiers TEXT NOT NULL)')
            anchor=db.execute('SELECT COALESCE(MAX(id),0) FROM events').fetchone()[0]
            db.execute('INSERT INTO money_tier_changes(anchor_event,created_ns,side,tiers) VALUES(?,?,?,?)',(anchor,time.time_ns(),side,json.dumps(self.tiers(side))))

    def view(self,state,amount=None,direction='庄'):
        return {'current':interval(state,self.tiers('current'),True),
                'history':interval(state,self.tiers('history'),False),
                'preview':preview(state,amount,direction)}

