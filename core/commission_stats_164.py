"""B164 display-only commission projection, from committed real B/P events."""
from datetime import datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP
import json

IDLE = timedelta(hours=2)
STAMP = "_commission_played_at"
CENT = Decimal(".01")

def now_local():
    return datetime.now().astimezone()

def stamp_time(value):
    try:
        dt = datetime.fromisoformat(value)
        return dt if dt.tzinfo is not None else None
    except (ValueError, TypeError):
        return None

def charge(payload, state):
    """Actual deduction from the settled winning amount, not a second charge."""
    if payload.get("a") != "B" or payload.get("_direction", "B") != "B":
        return Decimal(0)
    stake = Decimal(str(payload.get("b") or 0))
    profit = Decimal(str(state.get("D") or 0))
    return max(Decimal(0), stake-profit) if stake > 0 and profit > 0 else Decimal(0)

class Totals:
    def __init__(self):
        self.count = 0
        self.amount = Decimal(0)
    def add(self, amount):
        if amount > 0:
            self.count += 1
            self.amount += amount
    def view(self):
        return dict(count=self.count, amount=format(self.amount.quantize(CENT), "f"),
                    average=format((self.amount/self.count if self.count else Decimal(0)).quantize(CENT, rounding=ROUND_HALF_UP), "f"))

class CommissionStats:
    def __init__(self):
        self.key = None
        self.end = 0
    def _reset(self, key):
        self.key=key
        self.end=0
        self.total=Totals()
        self.undated=Totals()
        self.days={}
        self.session=Totals()
        self.last_at=None
        self.last_request=None
    def view(self, db, count, revision, now=None):
        now=now or now_local()
        key=tuple(revision)
        if self.key!=key or count<self.end:
            self._reset(key)
        for n, request, raw, state in db.execute(
            "SELECT global_count,request_id,payload,state FROM events WHERE valid=1 AND global_count>? AND global_count<=? ORDER BY global_count,id",
            (self.end,count)):
            payload=json.loads(raw)
            value=charge(payload,json.loads(state))
            self.total.add(value)
            played=stamp_time(payload.get(STAMP))
            if played is None:
                self.undated.add(value)
                continue
            day=played.date().isoformat()
            self.days.setdefault(day,Totals()).add(value)
            if self.last_at is None or played-self.last_at>=IDLE or played<self.last_at:
                self.session=Totals()
            self.session.add(value)
            self.last_at=played
            self.last_request=request
        self.end=count
        closed=self.last_at is None or now-self.last_at>=IDLE
        return dict(total=self.total.view(),undated=self.undated.view(),
                    days={day:self.days[day].view() for day in sorted(self.days,reverse=True)},
                    session=self.session.view(),active=not closed,
                    last_at=self.last_at.isoformat() if self.last_at else None,
                    last_request=self.last_request)

def session_display(stats, now=None):
    played=stamp_time(stats.get("last_at"))
    active=played is not None and (now or now_local())-played<IDLE
    return stats["session"] if active else Totals().view()
