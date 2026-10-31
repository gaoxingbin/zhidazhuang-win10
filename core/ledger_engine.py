"""Recordkeeping engine only; no casino connection or automatic wagering."""
from decimal import Decimal, ROUND_HALF_UP
import math

FIELDS='D E F G H I J K L M N R S T V W X Y Z AA AB AC AD AE'.split()
MONEY=set('D I L T V X AC AD'.split())
EMPTY=set('D E W X Y Z AB AC AD'.split())

def zero():return {c:'' if c in EMPTY else 0 for c in FIELDS}

def numeric(value):
    return (isinstance(value,(int,float,Decimal)) and not isinstance(value,bool)
            and Decimal(str(value)).is_finite())

def decimal(value):return Decimal(str(value))

def step(previous,event,row,initial='2000'):
    prev={k:decimal(v) if k in MONEY and v!='' else v for k,v in previous.items()}
    q=prev.copy()
    norm=str(event.get('a') or '').strip().upper()
    bet=event.get('b')
    new_rules=event.get('_rules')=='20261020'
    if new_rules:q['_initial']=str(initial)
    if new_rules:bet=max(Decimal(0),decimal(bet)) if numeric(bet) else Decimal(0)
    valid=norm in ('B','P') and (new_rules or (numeric(bet) and decimal(bet)>0))
    q['E']=norm if valid else ''
    direction=event.get('_direction','B')
    q['D']=((decimal(bet)*(Decimal('.95') if direction=='B' else Decimal(1))).quantize(Decimal('.01'),rounding=ROUND_HALF_UP)
            if norm==direction else -decimal(bet)) if valid else ''
    cash=event.get('u')
    q['V']=prev['V']+(decimal(cash) if numeric(cash) else 0)
    for c in 'W X Y Z AB AC AD'.split():q[c]=''
    if valid:
        delta=1 if norm=='B' else -1
        manual=numeric(event.get('c')) and decimal(event['c'])==1
        restart=manual or prev['F']==0
        q['F']=(0 if restart else prev['F'])+delta
        q['G']=0 if q['F']==0 else (1 if restart else prev['G']+1)
        q['H']=0 if q['F']==0 else (int(delta==1) if restart else prev['H']+int(delta==1))
        q['I']=0 if q['F']==0 else (q['D'] if restart else prev['I']+q['D'])
        q['J']=prev['J']+int(delta==1);q['K']=prev['K']+delta;q['L']=prev['L']+q['D']
        q['M']=prev['M']+int(q['K']==0 and prev['K']!=0)
        q['N']=(0 if manual else prev['N'])+delta
        q['R']=1 if prev['S']==0 else prev['R']+int(restart)
        q['S']=prev['S']+1
        q['T']=q['D'] if prev['S']==0 or restart else prev['T']+q['D']
        q['AA']=1 if prev['S']==0 or restart else prev['AA']+1
        if (manual and prev['S']>0 and prev['F']!=0) or q['F']==0:
            end=prev if manual else q
            q['W']=prev['R'] if manual and prev['S']>0 and prev['F']!=0 else q['R']
            q['X']=end['T'];q['Y']='手动提前结算' if manual else '庄闲相等归零'
            q['Z']=end['S'];q['AB']=end['AA'];q['AD']=end['L']
            q['AC']=decimal(initial)+end['L']+end['V'];q['AE']=row
    # Exact decimal strings in persisted state; no binary floating point money.
    return {k:str(v) if isinstance(v,Decimal) else v for k,v in q.items()},valid

def funds(state,initial='2000'):
    return str(decimal(initial)+decimal(state['L'])+decimal(state['V']))

