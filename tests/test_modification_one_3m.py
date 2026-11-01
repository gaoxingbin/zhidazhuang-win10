"""Modification-one projection capacity check without touching user data."""
from pathlib import Path
from decimal import Decimal
import json,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'core'))
from modification_one import Summary

started=time.perf_counter();s=Summary('B',Decimal(1000))
for _ in range(20):s.record('P',Decimal(-15))
for _ in range(2_999_980):s.record('B',Decimal('.95'))
view=s.view();elapsed=time.perf_counter()-started
assert view['count']==3_000_000 and view['target']=='1100'
assert view['reached']==[5,10,15,20] and len(view['returns'])==1
report={'status':'passed','count':view['count'],'target':view['target'],'reached':view['reached'],'returns':len(view['returns']),'seconds':elapsed,'scope':'modification-one in-memory projection; generated data; no user database'}
(ROOT/'delivery_reports'/'modification-one-3m.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
