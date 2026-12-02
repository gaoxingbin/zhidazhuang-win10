"""Oracle: desktop 221 controller.current_round_curve() at checkpoints (random hands, restarts, cash)."""
import json, random, sys, tempfile
R = sys.argv[1]; sys.path[:0] = [R, R + '/core']
from app_controller import Controller
seed, n = int(sys.argv[2]), int(sys.argv[3]); rng = random.Random(seed); ops = []; out = []
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
    c = Controller(d)
    try:
        for i in range(n):
            r = rng.random()
            if r < 0.03:
                v = rng.choice(['300', '-125', '50']); c.record(None, cash=v); ops.append(['U', v])
            else:
                sym = 'B' if rng.random() < 0.5 else 'P'; stake = rng.choice(['15', '30', '0.1', '0.2', '60']); restart = rng.random() < 0.02
                c.record(sym, stake, restart); ops.append([sym, stake, restart])
            if i % 97 == 0 or i == n - 1:
                cur = c.current_round_curve()
                out.append([i, cur['round'], cur['ended'], str(cur['base']), [[x, str(v)] for x, v in cur['points']]])
    finally:
        c.close(make_backup=False)
json.dump({'ops': ops, 'out': out}, sys.stdout)
