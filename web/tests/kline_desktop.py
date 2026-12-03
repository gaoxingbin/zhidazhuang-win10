import sys,os,json,random
R=os.environ.get('DESKTOP') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));sys.path[:0]=[R,os.path.join(R,'core')]
from stock_kline_engine import StockKLine,MA_PERIODS
rnd=random.Random(int(sys.argv[1]));n=int(sys.argv[2])
sym=[rnd.choice('BBBBBBBPPPPPP') for _ in range(n)]
k=StockKLine();k.extend(sym)
f=lambda a:[None if x!=x else round(x,4) for x in a]
json.dump({'symbols':''.join(sym),'closes':list(k.closes),'highs':list(k.highs),'lows':list(k.lows),'ma':{str(p):f(k.ma[p]) for p in MA_PERIODS[:3]},
 'bbMid':f(k.bb_mid),'bbUp':f(k.bb_upper),'bbLow':f(k.bb_lower),'dif':f(k.dif),'dea':f(k.dea),'hist':f(k.hist),'K':f(k.k),'D':f(k.d),'J':f(k.j),'rsi':f(k.rsi),'pb':f(k.boll_percent_b),
 'bdir':{str(s):list(k.boll_direction_signals[s]) for s in (3,4,5)},'range':k.range_summary(5,min(n-1,40))},sys.stdout)
