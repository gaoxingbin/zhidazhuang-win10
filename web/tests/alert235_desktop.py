# 电脑版 indicator_alerts_205.TransitionTracker：随机牌路、编辑、模式切换、随机指标状态
import json, os, random, sys
sys.path.insert(0, os.environ.get('DESKTOP', '.'))
import types; sys.modules.setdefault('winsound', types.ModuleType('winsound'))
from indicator_alerts_205 import TransitionTracker, bollinger_zone
seed, n = int(sys.argv[1]), int(sys.argv[2]); rnd = random.Random(seed)
t = TransitionTracker(); road = b''; mode = '86版'; steps = []
for _ in range(n):
    x = rnd.random()
    if x < 0.80: road += rnd.choice([b'B', b'P'])
    elif x < 0.84: road += bytes(rnd.choice(b'BP') for _ in range(rnd.randint(2, 5)))
    elif x < 0.87 and road: road = road[:rnd.randrange(len(road))]
    elif x < 0.90 and road: i = rnd.randrange(len(road)); road = road[:i] + (b'P' if road[i:i+1] == b'B' else b'B') + road[i+1:]
    elif x < 0.92: mode = '85版' if mode == '86版' else '86版'
    states = tuple(rnd.choice([1, -1, 0, 1, -1]) for _ in range(4))
    boll = (rnd.random() < 0.8, rnd.random() < 0.8)
    ev = t.update(road, mode, states, boll)
    steps.append({'road': road.decode(), 'mode': mode, 'states': states, 'boll': boll, 'zone': bollinger_zone(road), 'events': [list(e) for e in ev]})
print(json.dumps(steps, ensure_ascii=False))
