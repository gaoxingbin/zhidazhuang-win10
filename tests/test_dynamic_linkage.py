import sys,random
from pathlib import Path
from decimal import Decimal as D,ROUND_HALF_UP,ROUND_CEILING
sys.path[:0]=[str(Path(__file__).resolve().parents[1]),str(Path(__file__).resolve().parents[1]/'core')]
from core.count_dynamic import advance,quotes,selected_view,RATES
rng=random.Random(81858)
for direction in ('B','P'):
 edges={};ref={};d=0;need=D(1000)
 for n in range(10000):
  lost=n<25 or rng.random()<.51
  d+=1 if lost else -1
  if d<=0:ref={}
  elif (not ref and d>=20) or (ref and lost):ref={r:d-int((D(d)*r/100).quantize(D(1),rounding=ROUND_HALF_UP)) for r in RATES}
  advance(edges,max(0,d),lost);assert edges==ref
  need=max(D('.01'),need+(D('15') if lost else D('-14.25') if direction=='B' else D('-15')))
  rows=quotes(max(0,d),need,edges,direction)
  for row in rows:
   rate=row['rate'];remaining=d-ref[rate] if rate in ref else None
   if remaining and remaining>0:
    expected=(need*100/(remaining*(95 if direction=='B' else 100))).quantize(D('.01'),rounding=ROUND_CEILING)
    assert D(row['stake'])==expected
   for mode in ('count','amount'):
    amounts=list(range(10,140,10));v=selected_view(rows,amounts,f'{mode}:{rate}:{n%13}','45000.00')
    assert len(v['visible'])==3
    expected_visible=[r['stake'] for r in rows[:3]] if mode=='count' else list(map(str,amounts[:3]))
    assert v['visible']==expected_visible and v['start']==0
    assert v['capacity']==(int(D(45000)//D(v['stake'])) if v['stake'] is not None and D(v['stake'])>0 else None)
 print(direction,'10000_HANDS_SIX_TIERS_AND_CAPACITY_PASSED')
