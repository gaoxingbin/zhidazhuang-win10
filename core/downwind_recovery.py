"""Independent downwind-to-50%/100% rounds for one B- or P-only edition.
No betting/funds are changed. A single pass over effective B/P outcomes suffices.
"""
from dataclasses import dataclass, field

def rate_value(value):
    try:
        from decimal import Decimal
        n = Decimal(str(value))
        if not n.is_finite() or n <= 0 or n > Decimal('1000000000'):
            raise ValueError
        return str(n)
    except Exception:
        raise ValueError('每小时口数须为有效正数')

@dataclass
class Downwind:
    count: int = 0
    number: int = 1
    active: bool = False
    start: int = 0
    peak: int = 0
    peak_at: int = 0
    diff: int = 0
    half_at: int | None = None
    rounds: list = field(default_factory=list)

    def record(self, result, direction='B'):
        if result not in ('B','P'):
            return
        if direction not in ('B','P'):
            raise ValueError('投注方向只能为B或P')
        self.count += 1
        unfavorable = 'P' if direction == 'B' else 'B'
        # Favorable hands before an unfavorable first hand are ignored.
        if not self.active:
            if result != unfavorable:
                return
            self.active = True
            self.start = self.peak_at = self.count
            self.peak = self.diff = 1
            self.half_at = None
            return
        self.diff += 1 if result == unfavorable else -1
        if self.diff > self.peak:
            # A new maximum supersedes an earlier 50% milestone.
            self.peak = self.diff
            self.peak_at = self.count
            self.half_at = None
        if self.half_at is None and self.diff <= self.peak // 2:
            self.half_at = self.count
        if self.diff == 0:
            self.rounds.append(self._row(complete=True))
            self.number += 1
            self.active = False
            self.diff = self.peak = 0
            self.half_at = None

    def _row(self, complete=False):
        half = self.half_at
        end = self.count if complete else None
        return {
            'number': self.number, 'peak': self.peak,
            'to_peak': self.peak_at - self.start + 1,
            'peak_to_half': half-self.peak_at if half is not None else None,
            'total_half': half-self.start+1 if half is not None else None,
            'peak_to_zero': end-self.peak_at if end is not None else None,
            'total_zero': end-self.start+1 if end is not None else None,
            'state': '100%已完成' if complete else ('50%已完成' if half is not None else '进行中'),
            'deficit': self.diff if not complete else 0,
        }

    def view(self, order='latest'):
        if order not in ('latest','small','large'):
            raise ValueError('排序无效')
        rows = self.rounds.copy()
        if self.active:
            rows.append(self._row())
        if order == 'latest':
            rows.reverse()
        elif order == 'small':
            rows.sort(key=lambda r:(r['peak'],-r['number']))
        else:
            rows.sort(key=lambda r:(-r['peak'],-r['number']))
        return rows
