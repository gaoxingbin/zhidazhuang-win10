"""Financial events remain visible without becoming B/P hands or virtual money."""
from pathlib import Path
from decimal import Decimal
import json,sys,tempfile
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'core'))
from app_controller import Controller
c=Controller(Path(tempfile.mkdtemp(prefix='zdb-chart-cash-')));checks=[]
c.record(None,cash=50)
assert c.snapshot()['state']['S']==0 and c.chart('funds')==[(0,'2050')]
c.record('B',100);c.record(None,cash=100);c.record(None,cash=-200)
points=c.chart('funds');assert [(x,Decimal(y)) for x,y in points]==[(0,Decimal(2050)),(1,Decimal(2145)),(1,Decimal(2245)),(1,Decimal(2045))]
assert Decimal(c.chart('funds',buckets=1)[-1][1])==Decimal(c.snapshot()['funds'])==2045
assert c.snapshot()['state']['S']==1 and c.snapshot()['state']['L']=='95.00'
checks.append('pre-hand cash and multiple same-hand deposits/withdrawals are ordered by stable event id; no extra B/P count')
c.record('P',10);c.record('B',0);c.append_virtual(100)
before={s:c.chart(s) for s in ('funds','history_profit','settled_funds','history_diff')};c.append_virtual(50);assert before=={s:c.chart(s) for s in before}
assert Decimal(c.chart('funds')[-1][1])==Decimal(c.snapshot()['funds'])
checks.append('virtual targets never enter real money curves')
profit=c.snapshot()['state']['L'];old=Decimal(c.snapshot()['funds']);c.set_initial(3000)
assert c.snapshot()['state']['L']==profit and Decimal(c.snapshot()['funds'])==old+1000
assert Decimal(c.chart('funds')[-1][1])==Decimal(c.snapshot()['funds'])
assert Decimal(c.chart('settled_funds')[-1][1])==Decimal('3035')
c.set_initial(1500);assert Decimal(c.chart('funds')[-1][1])==Decimal(c.snapshot()['funds']) and c.snapshot()['state']['L']==profit
checks.append('initial capital moves funds and settled-funds reference consistently without betting profit')
for series in ('current_diff','history_diff','round_profit','history_profit','manual_diff','settled_profit','settled_funds','funds','current_rate','history_rate'):
 values=c.chart(series);assert values and values==sorted(values,key=lambda x:x[0])
checks.append('all ten original and rate series stay available')
assert c.self_check(True)['status']=='passed';c.close(False)
(ROOT/'统一整改资金曲线联动测试.json').write_text(json.dumps({'status':'passed','checks':checks,'rule':'Cash-only events use the same global hand count, preserving chronological money jumps; they never become hands.'},ensure_ascii=False,indent=2),encoding='utf8')
print('chart cash continuity passed',len(checks))
