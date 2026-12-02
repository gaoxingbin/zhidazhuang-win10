"""Oracle: desktop 221 CommissionStats + strength statistics records.

Random hands with controlled play times (gaps up to 5 hours, crossing dates);
prints commission stats at checkpoints and the final 86/85 strength records.
Usage: python commission_desktop.py <desktop221 dir> <seed> <hands> > out.json
"""
import json, random, sys, tempfile
from datetime import datetime, timedelta, timezone
R = sys.argv[1]; sys.path[:0] = [R, R + '/core']
import commission_stats_164 as cs  # noqa: E402
from app_controller import Controller  # noqa: E402
from strength_tracker import StrengthTracker  # noqa: E402

seed, n = int(sys.argv[2]), int(sys.argv[3]); rng = random.Random(seed)
clock = [datetime(2026, 11, 30, 21, 0, tzinfo=timezone.utc)]
cs.now_local = lambda: clock[0]
ops, out = [], []
st = StrengthTracker()
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
    c = Controller(d)
    try:
        for i in range(n):
            clock[0] += timedelta(seconds=rng.choice([20, 45, 90, 600, 3000, 7300, 18000]) if rng.random() < 0.08 else rng.randint(20, 90))
            sym = 'B' if rng.random() < 0.5 else 'P'; stake = rng.choice(['15', '30', '0.1', '0.2', '60', '0', '33'])
            c.record(sym, stake); ops.append([sym, stake, int(clock[0].timestamp())])
            if stake != '0.2':
                st.consume(sym)
            if i % 113 == 0 or i == n - 1:
                now = clock[0] + timedelta(seconds=rng.choice([10, 7300]))
                view = c.commission_stats.view(c.ledger.store.db, c.ledger.store.status()['count'], c.kline_source_revision(), now)
                session = cs.session_display(view, now)
                out.append([i, int(now.timestamp()), view['total'], view['undated'], sorted(view['days'].items(), reverse=True), session])
    finally:
        c.close(make_backup=False)
sv = st.view()
records = {'double': {str(k): v['records'] for k, v in sv['double_cycles'].items()}, 'fusion': {str(k): v['records'] for k, v in sv['cycles'].items()}}
json.dump({'ops': ops, 'out': out, 'records': records}, sys.stdout, ensure_ascii=False)
