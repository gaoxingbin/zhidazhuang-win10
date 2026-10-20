"""Original last30 chart semantics and overview survive safe history replay."""
from pathlib import Path
from decimal import Decimal
import json,sys,tempfile
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'core'))
from app_controller import Controller
from history_edit import prepare_edit,finish_edit,verify_replay
from backup_core import file_sha256
c=Controller(Path(tempfile.mkdtemp(prefix='zdb-aux-')));checks=[]
for n in range(40):
 c.record('B',100);c.append_virtual(1);c.record('P',100)
c.record(None,cash=50)
def verify(c):
 states=[json.loads(r[0]) for r in c.ledger.store.db.execute('SELECT state FROM events ORDER BY id')]
 ended=[q for q in states if q['W']!=''];recent=ended[-30:]
 assert c.chart('recent_settled_profit')==[(s['W'],str(s['X'])) for s in recent]
 assert c.chart('recent_settled_total')==[(s['W'],str(s['AD'])) for s in recent]
 assert c.chart('original_round_profit')[-1][1]=='0' if c.snapshot()['state']['F']==0 else True
 v=c.overview();s=c.snapshot()['state'];assert v['settled_rounds']==ended[-1]['W']
 assert v['last_profit']==ended[-1]['X'] and Decimal(v['funds'])==Decimal(c.snapshot()['funds'])
 assert Decimal(v['round_capital'])+Decimal(v['round_profit'])==Decimal(v['funds'])
 assert v['zero_returns']==s['M'] and v['manual_diff']==s['N']
 assert Decimal(v['banker_rate'])+Decimal(v['player_rate'])==1
 assert Decimal(v['history_profit'])==Decimal(s['L'])
 return v
v=verify(c);assert len(c.chart('recent_settled_profit'))==30
assert v['settled_rounds']==40 and v['zero_returns']==40 and Decimal(v['funds'])==1850
assert c.chart('original_round_profit')[-1][1]=='0' and c.chart('round_profit')[-1][1]=='-5.00'
assert c.chart('recent_settled_total')[-1][1]=='-200.00'
checks.append('40 settled rounds: original zero-reset I distinct from true-round T; last30 uses round number and X/AD rather than funds')
w=c.workspace;c.close(False);source=w.active_path();digest=file_sha256(source)
p=prepare_edit(w,{13:{'a':'P','b':12.34}},[15],reason='auxiliary chart parity after history corrections')
finish_edit(w,p['ticket'],confirm_virtual=True);c=Controller(w.root);verify(c);verify_replay(c.ledger.path)
assert c.snapshot()['state']['S']==79 and len(c.virtual.rows())==40 and file_sha256(source)==digest
checks.append('correction/deletion completely rebuilds original last30/overview; all40 virtual entries and old DB preserved')
c.set_initial(3000);v=verify(c);assert v['initial']=='3000' and Decimal(v['last_funds'])==Decimal(c.round_rows(1)[0]['AC'])
checks.append('initial capital rebases settled funds without changing cumulative betting-profit chart')
assert c.self_check(True)['status']=='passed';c.close(False)
(ROOT/'统一整改原版辅助图表测试.json').write_text(json.dumps({'status':'passed','checks':checks,'windows10_client':False},ensure_ascii=False,indent=2))
print('original auxiliary charts passed',len(checks))
