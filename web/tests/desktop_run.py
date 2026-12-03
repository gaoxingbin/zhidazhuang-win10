import sys,json,random,tempfile
import os; R=os.environ.get('DESKTOP') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0]=[R,os.path.join(R,'core')]
from decimal import Decimal as D
from app_controller import Controller
seed=int(sys.argv[1]); direction=sys.argv[2]; n=int(sys.argv[3])
rnd=random.Random(seed)
c=Controller(tempfile.mkdtemp())
with c.ledger.store.db:
    c.ledger.store.db.execute("UPDATE modification_settings SET value=? WHERE key='direction'",(direction,))
c.modification.cache=c.modification.replay=None
c.backup_now=lambda *a,**k:None
ops=[];snaps=[]
lose='P' if direction=='B' else 'B'; win=direction
def snap():
    v=c.snapshot(100,'庄'); v2=c.controls.view(v['strategy_state'],100,'闲')
    cur=v['modification']['current'];his=v['modification']['history']
    s=v['state']
    def dv(x): return x if isinstance(x,str) else str(x)
    return dict(funds=str(v['funds']),S=s['S'],F=s['F'],K=s['K'],L=str(s['L']),I=str(s['I']),R=s['R'],V=str(s['V']),
      cur=dict(average=cur['average'],dynamic=cur['dynamic'],target=cur['target'],auto=cur['auto_target'],manual=cur['manual_target'],profit=cur['profit'],
               mnum=cur['money_number'],mhands=cur['money_hands'],mprofit=cur['money_profit'],mgoal=cur['money_goal'],rfa=cur['real_for_average'],
               cd=[r['stake'] for r in cur['count_dynamic']]),
      his=dict(average=his['average'],target=his['target'],profit=his['profit'],dynamic=his['dynamic']),
      cprofit=v['virtual']['combined_profit'],cassets=v['virtual']['combined_assets'],max_assets=str(cur['max_assets']),
      icur=v['display']['current']['text'],ihis=v['display']['history']['text'],
      pv={k:dv(v['display']['preview'][k]) for k in ('B5','B6','I7','K7','I9','K9')},
      pv2={k:dv(v2['preview'][k]) for k in ('B5','B6','I7','K7','I9','K9')},
      ast={k:{f:str(x) for f,x in v['asset_statistics'][k].items()} for k in ('current','history')},
      sr={f:str(x) for f,x in v['small_round'].items() if f not in ('win_rate','loss_rate','banker_rate','player_rate','avg_net_loss','avg_losing_hand')})
for i in range(n):
    r=rnd.random()
    try:
        if r<0.02: op=['cash',rnd.choice(['500','-300','120.5'])]; c.record(None,cash=op[1])
        elif r<0.04: op=['virt',rnd.choice(['50','100','33.33'])]; c.append_virtual(op[1])
        elif r<0.045: op=['reset']; c.reset_virtual()
        elif r<0.05:
            op=['close']; c.finish_money_round()
        elif r<0.06: op=['quick',rnd.random()<0.5,rnd.choice(['100','35.5'])]; c.adjust_quick_result(op[1],op[2])
        elif r<0.065: op=['auto',rnd.choice(['0','200','1500'])]; c.set_auto_virtual_total(op[1])
        elif r<0.068: op=['sr']; c.restart_small_round()
        elif r<0.069: op=['srclear']; c.clear_small_round_cumulative_profit()
        else:
            bias=float(__import__('os').environ.get('BIAS','0.56'))
            res=lose if rnd.random()<(bias if (i//400)%2==0 else 1-bias) else win
            stake=rnd.choice(['15','30','40','80','160','0','0.2','25.5','100'])
            restart=rnd.random()<0.01
            op=['rec',res,stake,restart]; c.record(res,stake,restart)
    except ValueError as e:
        op=['skip',str(e)]
    ops.append(op); snaps.append(snap())
charts={k:c.chart(k) for k in ('current_diff','history_diff','round_profit','history_profit','funds','manual_diff','settled_profit','settled_funds','current_rate','history_rate','original_round_profit','recent_settled_profit','recent_settled_total')}
for k in ('funds','history_rate'): charts[k+'_b40']=c.chart(k,buckets=40)
json.dump({'ops':ops,'snaps':snaps,'charts':charts},sys.stdout,ensure_ascii=False)
