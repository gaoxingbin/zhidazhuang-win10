"""B148 read-only asset statistics, independent of all accounting and stake rules."""
import json
from ledger_engine import numeric
from decimal import Decimal as D, ROUND_HALF_UP

def number(value):
    value=D(str(value)).quantize(D('.01'),rounding=ROUND_HALF_UP)
    if not value:return '0'
    return format(value,'f').rstrip('0').rstrip('.') if value!=value.to_integral_value() else str(int(value))

def average(net_hands, net):
    net=D(str(net))
    if net_hands<0 and net>0:return '胜溢出'
    if net_hands>0 and net<0:return '负溢出'
    if not net_hands:return '0' if not net else '—'
    return number(net/abs(net_hands))

def display(view, *, outcome_counts=False):
    b,p=int(view.get('banker',0)),int(view.get('player',0))
    w,l=int(view.get('wins',0)),int(view.get('losses',0))
    net_hands=b-p if outcome_counts else w-l
    net=D(str(view.get('net',0)))
    hands=b+p
    rate=('-' if p>b else '')+str(int((D(b)*100/hands).quantize(D('1'),rounding=ROUND_HALF_UP)))+'%' if hands else '—'
    return dict(initial=number(view['initial']) if 'initial' in view else '—',
        account_assets=number(view['account_assets']) if 'account_assets' in view else '—',
        hands=str(view.get('hands',hands)),bp=f'{b} / {p}',rate=rate,
        net_hands=str(net_hands),net=number(net),average=average(net_hands,net))

FIELDS=(('启动真实账户资产','initial'),('当前真实账户资产','account_assets'),
        ('有效口数','hands'),('庄 / 闲','bp'),('胜率','rate'),
        ('盈亏口数','net_hands'),('实际盈亏','net'),('平均输','average'))

class _Window:
    def __init__(self,start):
        self.start=self.end=start
        self.b=self.p=self.w=self.l=self.staked_hands=0
        self.net=D(0)
        self.first=None

    def advance(self,db,count,initial):
        for n,raw,state in db.execute(
            'SELECT global_count,payload,state FROM events WHERE valid=1 AND global_count>? AND global_count<=? ORDER BY global_count,id',
            (self.end,count)):
            p,s=json.loads(raw),json.loads(state)
            d=D(str(s['D']))
            if self.first is None:
                self.first=D(str(initial))+D(str(s['L']))+D(str(s['V']))-d
            self.b+=p['a']=='B'
            self.p+=p['a']=='P'
            stake=p.get('b')
            self.staked_hands+=numeric(stake) and D(str(stake))>0
            self.w+=d>0
            self.l+=d<0
            self.net+=d
        self.end=count

    def view(self,initial,funds,history=False):
        start=D(str(initial)) if history else self.first if self.first is not None else D(str(funds))
        return dict(initial=str(start),account_assets=str(funds),hands=self.b+self.p,
            banker=self.b,player=self.p,wins=self.w,losses=self.l,net=str(self.net),
            staked_hands=self.staked_hands)

class AssetStats:
    """Incremental per-controller cache. Rebuild on import, edit or scope reset."""
    def __init__(self):
        self.key=None
        self.history=None
        self.current=None

    def view(self,db,count,round_hands,initial,funds,revision):
        key=(tuple(revision),str(initial))
        start=count-round_hands
        if not 0<=start<=count:raise ValueError('资金回合口数不一致')
        if self.key!=key or self.history is None or self.history.end>count:
            self.history=_Window(0)
            self.current=None
            self.key=key
        if self.current is None or self.current.start!=start or self.current.end>count:
            self.current=_Window(start)
        self.history.advance(db,count,initial)
        self.current.advance(db,count,initial)
        return dict(current=self.current.view(initial,funds),history=self.history.view(initial,funds,True))
