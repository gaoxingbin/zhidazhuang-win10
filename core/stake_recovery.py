"""Read-only six-tier recovery quotes; actual recorded wagers are authoritative."""
from dataclasses import dataclass, field
from decimal import Decimal, ROUND_HALF_UP, ROUND_CEILING

RATES = (90, 80, 70, 60, 50, 40)
D = Decimal


def boundary(deficit, rate):
    recovery = int((D(deficit) * D(rate) / 100).quantize(D(1), rounding=ROUND_HALF_UP))
    return deficit - recovery


@dataclass
class Recovery:
    endpoints: dict = field(default_factory=dict)
    origin: int = 0

    def observe(self, deficit, lost):
        if deficit <= 0:
            self.endpoints.clear()
            self.origin = 0
        elif (not self.endpoints and deficit >= 20) or (self.endpoints and lost):
            # Each loss resets from its CURRENT deficit, even below an earlier
            # maximum. Wins preserve the latest endpoint.
            self.origin = deficit
            self.endpoints = {rate: boundary(deficit, rate) for rate in RATES}

    def rows(self, deficit, need, direction='B'):
        need = max(D(0), D(str(need)))
        payout = D('.95') if direction == 'B' else D(1)
        rows = []
        for rate in RATES:
            end = self.endpoints.get(rate)
            remaining = deficit - end if end is not None else None
            state = ('layout' if end is None else 'recovered' if need <= 0
                     else 'boundary' if remaining <= 0 else 'active')
            required = need / remaining if state == 'active' else None
            stake = (required / payout).quantize(D('.01'), rounding=ROUND_CEILING) if required is not None else None
            rows.append({'rate': rate, 'origin': self.origin, 'boundary': end,
                         'remaining': remaining, 'need': str(need), 'state': state,
                         'required_net': str(required) if required is not None else None,
                         'stake': str(stake) if stake is not None else None})
        return rows
