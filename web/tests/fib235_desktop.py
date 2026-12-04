import sys,os,json,random
R=os.environ.get('DESKTOP');sys.path[:0]=[R,os.path.join(R,'core')]
from fibonacci_wave_92 import retracement_measure, levels_for_wave, visible_wave_reference
from boll_double60_90 import nearest_fib_levels
from fibonacci_extensions_98 import nearest_three
rnd=random.Random(int(sys.argv[1]));out=[]
highs=[rnd.randint(-40,40) for _ in range(400)];lows=[h-rnd.randint(0,2) for h in highs]
for _ in range(int(sys.argv[2])):
    p=lambda: [rnd.randrange(400), round(rnd.uniform(-40,40),2) if rnd.random()<.6 else float(rnd.randint(-40,40))]
    a,b,c=p(),p(),p()
    if rnd.random()<.1: c[1]=b[1]+(a[1]-b[1])*rnd.choice([0,.236,.382,.5,.618,1,1.618,2.5,3.272])
    r={'pts':[a,b,c]}
    try: r['m']=retracement_measure([a,b,c]); r['two']=levels_for_wave([a,b,c]); r['all']=levels_for_wave([a,b,c],True)
    except ValueError as e: r['err']=str(e)
    first=rnd.randrange(300); vis=(first, first+rnd.randint(1,100)); sel=rnd.choice([None, rnd.randrange(400)])
    cur=visible_wave_reference([a,b],highs,lows,vis,sel); r['vis']=vis; r['sel']=sel; r['cur']=cur
    r['near']=nearest_fib_levels(a[1],b[1],cur); span=a[1]-b[1]; r['three']=nearest_three((cur-b[1])/span if span else 0.0)
    out.append(r)
json.dump({'highs':highs,'lows':lows,'cases':out},sys.stdout)
