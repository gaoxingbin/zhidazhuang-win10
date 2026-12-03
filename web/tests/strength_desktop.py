import sys, json, random, math
import os; R=os.environ.get('DESKTOP') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0]=[R,os.path.join(R,'core')]
from strength_tracker import StrengthTracker
from baccarat_long_indicators import RollingLongIndicators, chop20_from_symbols
from flip_rate_160 import flip_rate
seed, n = int(sys.argv[1]), int(sys.argv[2]); rnd = random.Random(seed)
t = StrengthTracker(); L = RollingLongIndicators(); syms = []; snaps = []; bias = .5
def cyc(c): return {str(k): dict(v, histogram={str(a): b for a, b in v['histogram'].items()}, gap_hist={str(a): b for a, b in v['gap_hist'].items()},
    triple=dict(v['triple'], histogram={str(a): b for a, b in v['triple']['histogram'].items()}, net=round(v['triple']['net'], 6), max_drawdown=round(v['triple']['max_drawdown'], 6)), records=None, rate=None if v['rate'] is None else round(v['rate'], 9)) for k, v in c.items()}
for i in range(n):
    if i % 150 == 0: bias = rnd.choice([.3, .45, .5, .55, .7])
    s = 'B' if rnd.random() < bias else 'P'; syms.append(s); t.consume(s); L.append(s)
    v = t.view(); ch = chop20_from_symbols(syms[-20:]); fl = flip_rate(v['results'])
    snap = dict(double_signal=v['double_signal'], fusion_signal=v['fusion_signal'], fusion_new_signal=v['fusion_new_signal'], recent=v['recent'], previous=v['previous'], total=v['total'], short=v['short'],
        signal=v['signal'], side=v['side'], remaining=v['remaining'], wave=v['wave'], peak=v['peak'], point=v['points'][-1], opening=v['openings'][-1], marker=v['markers'][-1], dmarker=v['double_markers'][-1],
        sbr=v['short_banker_region'], chop=None if ch != ch else round(ch, 9), flip=None if fl is None else [fl[0], fl[1], fl[2]],
        lsi60=None if L.lsi60[-1] != L.lsi60[-1] else round(L.lsi60[-1], 9), lsi60_state=L.lsi60_states[-1])
    if i % 97 == 0 or i == n - 1: snap['double_cycles'] = cyc(v['double_cycles']); snap['fusion_cycles'] = cyc(v['fusion_cycles'])
    snaps.append(snap)
json.dump({'syms': ''.join(syms), 'snaps': snaps}, sys.stdout, ensure_ascii=False)
