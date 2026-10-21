"""Independent synthetic financial-oracle audit; does NOT modify the release app or personal data."""
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
import json, random, sys, tempfile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'core'))
from ledger_engine import zero, step
from dynamic_controls import average, interval, preview
from app_controller import Controller

D=Decimal
CENT=D('0.01')
def rnd(x):return x.quantize(CENT,rounding=ROUND_HALF_UP)
def eq(label,a,b):
    if D(str(a))!=D(str(b)):raise AssertionError(f'{label}: got {a}, expected {b}')
checks=[]
rng=random.Random(81858)
state=zero()
ref={
  'count':0,'wins':0,'balance':D('2000'),'real':D('0'),'cash':D('0'),
  'diff':0,'round_count':0,'round_wins':0,'round_profit':D('0'),
  'round_id':0,'round_true_profit':D('0'),'round_length':0,'zero_returns':0,
  'history_diff':0,'manual_diff':0,'settled':[]
}
stake_choices=['0','0.01','0.02','0.03','0.04','0.05','0.33','1','5.26','10','42.11','95','100','200','410','1000','10000']
cash_choices=['0','12.34','-12.34','0','0','0','0']
for n in range(10000):
    outcome=rng.choice(('B','P'))
    stake=D(rng.choice(stake_choices))
    manual=n>0 and rng.randrange(29)==0
    cash=D(rng.choice(cash_choices)) if n%37==0 else D(0)
    priorF=ref['diff'];priorK=ref['history_diff'];priorS=ref['count']
    priorR=ref['round_id'];priorT=ref['round_true_profit'];priorAA=ref['round_length']
    priorL=ref['real'];priorV=ref['cash']
    delta=1 if outcome=='B' else -1
    net=rnd(stake*D('.95')) if outcome=='B' else -stake
    begin=manual or priorF==0
    event={'a':outcome.lower() if n%2 else outcome,'b':str(stake),'c':1 if manual else 0,
           'u':str(cash),'_rules':'20261020'}
    state,valid=step(state,event,n+11)
    assert valid
    ref['count']+=1
    ref['wins']+=int(outcome=='B')
    ref['real']+=net
    ref['cash']+=cash
    ref['balance']=D('2000')+ref['real']+ref['cash']
    ref['history_diff']+=delta
    ref['manual_diff']=(0 if manual else ref['manual_diff'])+delta
    ref['zero_returns']+=int(ref['history_diff']==0 and priorK!=0)
    ref['round_id']=1 if priorS==0 else priorR+int(begin)
    ref['diff']=(0 if begin else priorF)+delta
    ref['round_count']=0 if ref['diff']==0 else (1 if begin else ref['round_count']+1)
    ref['round_wins']=0 if ref['diff']==0 else (int(outcome=='B') if begin else ref['round_wins']+int(outcome=='B'))
    ref['round_profit']=D(0) if ref['diff']==0 else (net if begin else ref['round_profit']+net)
    ref['round_true_profit']=net if priorS==0 or begin else priorT+net
    ref['round_length']=1 if priorS==0 or begin else priorAA+1
    if manual and priorS>0 and priorF!=0:
        ref['settled'].append((priorR,priorT,priorS,priorAA,priorL,priorV))
    elif ref['diff']==0:
        ref['settled'].append((ref['round_id'],ref['round_true_profit'],ref['count'],ref['round_length'],ref['real'],ref['cash']))
    for key,label,expected in [
      ('D','net',net),('J','banker count',ref['wins']),('K','history B-P',ref['history_diff']),
      ('L','cumulative betting profit',ref['real']),('V','cumulative deposits',ref['cash']),
      ('S','valid hands',ref['count']),('F','round B-P',ref['diff']),
      ('G','round hand count',ref['round_count']),('H','round banker wins',ref['round_wins']),
      ('I','round displayed profit',ref['round_profit']),('R','round number',ref['round_id']),
      ('T','round true profit',ref['round_true_profit']),('AA','round row count',ref['round_length']),
      ('M','global zero returns',ref['zero_returns']),('N','manual diff',ref['manual_diff'])
      ]:
        eq(label+' hand '+str(n+1),state[key],expected)
    eq('total account hand '+str(n+1),D('2000')+D(state['L'])+D(state['V']),ref['balance'])
    assert state['E']==outcome
    if ref['settled'] and (manual and priorS>0 and priorF!=0 or ref['diff']==0):
        last=ref['settled'][-1]
        for key,expected in [('W',last[0]),('X',last[1]),('Z',last[2]),('AB',last[3]),('AD',last[4])]:
            eq('settled '+key+' hand '+str(n+1),state[key],expected)
    if n%13==0:
        # Excel current average formula D7, with no virtual adjustments.
        expected_avg=ref['round_profit'] if ref['diff']==0 else rnd(ref['round_profit']/abs(ref['diff']))
        eq('Excel D7 round average',average(state,True),expected_avg)
        avg_history='已归零' if ref['history_diff']==0 else rnd(ref['real']/abs(ref['history_diff']))
        assert average(state,False)==avg_history
        third=D(rng.choice(['100','200','400','800']))
        tiers=['30','100',str(third),'300']
        upper=(third*D('.85')/10).quantize(D('1'),rounding=ROUND_HALF_UP)*10
        report=interval(state,tiers,True)
        eq('Excel tier upper',report['upper'],upper)
        lower=rnd(abs(expected_avg)*D('1.5'))
        eq('Excel tier lower',report['lower'],lower)
        # Exact Excel pre-bet formulas B5/B6 and historical I7/K7/I8/K8
        bet=D(rng.choice(['0.01','0.05','5.26','42.11','100','410']))
        bet_side=rng.choice(['庄','闲'])
        d=1 if bet_side=='庄' else -1
        out=preview(state,bet,bet_side)
        wouldwin_net=rnd(bet*D('.95')) if bet_side=='庄' else bet
        expected_b5='自动归零' if ref['diff']+d==0 else rnd((ref['round_profit']+wouldwin_net)/abs(ref['diff']+d))
        expected_b6='自动归零' if ref['diff']-d==0 else rnd((ref['round_profit']-bet)/abs(ref['diff']-d))
        assert out['B5']==expected_b5,(n,'B5',out['B5'],expected_b5)
        assert out['B6']==expected_b6,(n,'B6',out['B6'],expected_b6)
        eq('Excel prebet net',out['B9'],wouldwin_net)
        eq('Excel I7 history win',out['I7'],rnd(ref['real']+(bet*D('.95') if bet_side=='庄' else bet)))
        eq('Excel K7 history loss',out['K7'],rnd(ref['real']-bet))
        assert out['I8']==ref['history_diff']+d and out['K8']==ref['history_diff']-d

checks.append('10000 independently computed sequential hand scenarios: banker payout, player loss, exact cents, stake0, cash, running/final round, manual reset, history and funds')
checks.append('770+ random Excel D7/F7, interval cap and next-bet B5/B6/I7/K7/I8/K8 parity checks')

with tempfile.TemporaryDirectory(prefix='zdb-81858-audit-') as t:
    c=Controller(Path(t)/'synthetic-user')
    try:
        c.set_initial('30000')
        for _ in range(20):c.record('P','20')
        c.append_virtual('400')
        s=c.snapshot()
        assert s['state']['S']==20 and D(s['state']['L'])==-400
        eq('20 loses real assets',s['funds'],29600)
        eq('virtual net profit after target',s['virtual']['profit'],-800)
        eq('virtual assets before wins',s['virtual']['assets'],29200)
        eq('dynamic current average',s['display']['current']['average'],-40)
        eq('dynamic current lower',s['display']['current']['lower'],60)
        before=(s['state']['S'],s['state']['L'],s['funds'])
        whatif=c.snapshot(100,'庄')
        assert (whatif['state']['S'],whatif['state']['L'],whatif['funds'])==before
        for _ in range(20):c.record('B','42.11')
        s=c.snapshot()
        eq('20 bank wins settled',s['state']['L'],400)
        eq('20+20 zero counts',s['state']['F'],0)
        eq('after auto zero real assets',s['funds'],30400)
        eq('after auto zero virtual target',s['virtual']['target'],0)
        eq('after auto zero virtual assets',s['virtual']['assets'],30000)
        assert len(c.virtual.rows())==1
        before=s['state'].copy();c.record('T')
        assert c.snapshot()['state']==before
        assert c.self_check(full=True)['status']=='passed'
        checks.append('full Controller/SQLite: 20 losses + virtual400 + 20 bank wins, zero reset, 3 assets, no-write previews/ties, full database self-check')
    finally:
        c.close(False)
        c.workspace.audit.close()

result={'status':'passed','tested_hands':10000,'checks':checks,'scope':'synthetic independent arithmetic oracle against current 81858 core; original Excel formula text inspected separately; no original workbook or personal data uploaded','limitations':['Excel native recalc not performed in this job','Actual Windows 10 personal PC not tested']}
(ROOT/'delivery_reports').mkdir(exist_ok=True)
(ROOT/'delivery_reports/只打庄81858_独立计算复核.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
