"""Test-only independent oracle for 81858 additional charts, overview and exports."""
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
import csv, json, random, sys, tempfile
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'core'),str(ROOT)]
from app_controller import Controller
from chart_render import draw

D=Decimal
def money(x):return D(str(x))
def net(side,bet):return (bet*D('.95')).quantize(D('.01'),rounding=ROUND_HALF_UP) if side=='B' else -bet
def equal(label,a,b):
    if money(a)!=money(b):raise AssertionError(f'{label} got {a}, expected {b}')
rng=random.Random(81858)
report={'status':'running','test_data':'independent synthetic fixtures, no personal records','checks':[],'hands':0,'settled_rounds':0}
with tempfile.TemporaryDirectory(prefix="zdb-81858-extra-audit-") as tmp:
    c=Controller(Path(tmp)/'test-profile')
    initial=D('5000');banker=0;count=0;diff=0;history_diff=0;manual_diff=0
    current_wins=0;current_count=0;round_profit=D(0);real=D(0);cash=D(0)
    current_true=D(0);round_id=0;round_length=0;zero_returns=0;settled=[]
    refs={k:[] for k in ('current_diff','history_diff','round_profit','history_profit','manual_diff','current_rate','history_rate','original_round_profit','settled_profit','settled_funds')}
    money_at_count={}
    first_cash=D('125.31')
    c.set_initial(initial);c.record(None,cash=first_cash);cash+=first_cash
    for index in range(625):
        side=rng.choice(('B','P'));bet=D(rng.choice(('0','0.01','0.05','1','5.26','42.11','100','200','410','1000')))
        manual=(index>0 and index%43==0)
        previous_diff=diff;previous_round=round_id;previous_count=count
        previous_true=current_true;previous_length=round_length;previous_real=real;previous_cash=cash
        previous_hdiff=history_diff
        delta=1 if side=='B' else -1
        stake_net=net(side,bet)
        start=manual or previous_diff==0
        count+=1;banker+=int(side=='B');real+=stake_net
        history_diff+=delta;manual_diff=(0 if manual else manual_diff)+delta
        zero_returns+=int(history_diff==0 and previous_hdiff!=0)
        round_id=1 if previous_count==0 else round_id+int(start)
        diff=(0 if start else diff)+delta
        current_count=0 if diff==0 else (1 if start else current_count+1)
        current_wins=0 if diff==0 else (int(side=='B') if start else current_wins+int(side=='B'))
        round_profit=D(0) if diff==0 else (stake_net if start else round_profit+stake_net)
        current_true=stake_net if previous_count==0 or start else current_true+stake_net
        round_length=1 if previous_count==0 or start else round_length+1
        if manual and previous_count>0 and previous_diff!=0:
            settled.append((previous_round,previous_true,previous_real,previous_cash,count))
            settlement=settled[-1]
        elif diff==0:
            settled.append((round_id,current_true,real,cash,count))
            settlement=settled[-1]
        else:settlement=None
        c.record(side,bet,manual=manual)
        if index%31==7:
            delta_cash=D(rng.choice(('-125.50','-1','0.01','250.31')))
            c.record(None,cash=delta_cash);cash+=delta_cash
        if index%53==0:c.append_virtual('50')
        money_at_count[count]=initial+real+cash
        vals={'current_diff':diff,'history_diff':history_diff,'round_profit':current_true,
          'history_profit':real,'manual_diff':manual_diff,'original_round_profit':round_profit}
        for key,value in vals.items():refs[key].append((count,value))
        if current_count:
            refs['current_rate'].append((count,D(current_wins)*100/current_count))
        refs['history_rate'].append((count,D(banker)*100/count))
        if settlement:
            refs['settled_profit'].append((count,settlement[1]))
            refs['settled_funds'].append((count,initial+settlement[2]+settlement[3]))

    report['hands']=count;report['settled_rounds']=len(settled)
    assert len(settled)>30
    s=c.snapshot()
    assert s['state']['S']==count and s['state']['J']==banker and s['state']['K']==history_diff and s['state']['F']==diff
    equal('historical real profit',s['state']['L'],real)
    equal('cash net',s['state']['V'],cash)
    equal('all real funds',s['funds'],initial+real+cash)
    report['checks'].append('625 mixed hands, zero stakes, manual + automatic rounds, banker net, cash transfers and virtual-only changes independently reconciled')
    for kind,wanted in refs.items():
        got=c.chart(kind,buckets=2000)
        assert len(got)==len(wanted),(kind,'point count',len(got),len(wanted))
        for i,((actual_x,actual_y),(expected_x,expected_y)) in enumerate(zip(got,wanted)):
            assert actual_x==expected_x,(kind,i,actual_x,expected_x)
            equal(kind+' point '+str(i),actual_y,expected_y)
    report['checks'].append('all 10 time series every recorded hand/settlement matched an independently accumulated money/count/rate oracle')
    funds=c.chart('funds',start=0,buckets=2000)
    assert funds[0][0]==0
    equal('pre-hand cash deposit',funds[0][1],initial+first_cash)
    fund_latest_by_x={x:money(y) for x,y in funds}
    for x,expected in money_at_count.items():equal('funds hand '+str(x),fund_latest_by_x[x],expected)
    assert len(funds)>count, 'cash jumps at the same hand count must remain available'
    report['checks'].append('real funds chart includes before-first-hand cash and all 20+ same-hand cash jumps without adding hands; virtual adjustments excluded')
    current=c.overview()
    assert current['history_count']==count and current['banker']==banker and current['player']==count-banker
    assert current['zero_returns']==zero_returns and current['manual_diff']==manual_diff
    assert current['settled_rounds']==settled[-1][0] and current['last_profit']==str(settled[-1][1])
    equal('overview bankroll',current['funds'],initial+real+cash)
    equal('overview derived capital',money(current['round_capital'])+money(current['round_profit']),current['funds'])
    assert abs(money(current['banker_rate'])+money(current['player_rate'])-1)<D('.0000000000000000001')
    report['checks'].append('overview banker/player counts, ratios, global zero returns, manual diff, last settled round and bankroll independently matched')
    last30=settled[-30:]
    assert [(x,money(y)) for x,y in c.chart('recent_settled_profit')]==[(n,profit) for n,profit,_,_,_ in last30]
    assert [(x,money(y)) for x,y in c.chart('recent_settled_total')]==[(n,betting) for n,_,betting,_,_ in last30]
    rows=c.round_rows(limit=1000)
    assert len(rows)==len(settled)
    for record,(number,profit,betting,transfers,global_id) in zip(reversed(rows),settled):
        assert int(record['W'])==number
        equal('settled round profit',record['X'],profit)
        equal('settled round bankroll',record['AC'],initial+betting+transfers)
        equal('settled historical total',record['AD'],betting)
    report['checks'].append('last 30 settled rounds two lines and all round history rows individually recomputed; cumulative profit distinct from account balance')
    # Revising initial capital shifts capital references only; the original betting-result curve stays identical.
    old_history=list(c.chart('history_profit'));old_round=list(c.chart('settled_profit'))
    initial=D('6500');c.set_initial(initial)
    assert old_history==c.chart('history_profit') and old_round==c.chart('settled_profit')
    equal('funds after new initial',c.snapshot()['funds'],initial+real+cash)
    for x,y in c.chart('settled_funds'):
        match=next(v for v in settled if v[4]==x)
        equal('settled cash after initial change '+str(x),y,initial+match[2]+match[3])
    report['checks'].append('editing initial capital adjusts every settled funds curve point, while history betting profit and round profit remain unchanged')
    hist=Path(tmp)/'history.csv';rnd=Path(tmp)/'rounds.csv';cs=Path(tmp)/'cash.csv'
    c.export(hist,'history');c.export(rnd,'rounds');c.export(cs,'cash')
    with hist.open(encoding='utf-8-sig',newline='') as f:hr=list(csv.reader(f))
    with rnd.open(encoding='utf-8-sig',newline='') as f:rr=list(csv.reader(f))
    with cs.open(encoding='utf-8-sig',newline='') as f:cr=list(csv.reader(f))
    assert len(hr)-1==count and len(rr)-1==len(settled) and len(cr)-1==1+len([n for n in range(625) if n%31==7])
    equal('last hand export profit',hr[-1][7],real)
    equal('last settled round export funds',rr[-1][5],initial+settled[-1][2]+settled[-1][3])
    equal('last cash export cumulative',cr[-1][3],cash)
    assert c.self_check(True)['status']=='passed'
    report['checks'].append('history/rounds/cash CSV exports row counts, final profits and cumulative funds, plus full database self-check')
    # Native graph rendering; test baseline and series tags at Windows Tk level.
    import tkinter as tk
    root=tk.Tk();root.geometry('1100x800+0+0')
    canvas=tk.Canvas(root,width=1000,height=650);canvas.pack()
    root.update()
    sample=c.chart('funds',buckets=25);draw(canvas,sample,'总资金',initial=str(initial))
    assert canvas.find_withtag('initial') and canvas.find_withtag('zero') and canvas.find_withtag('series_0')
    draw(canvas,c.chart('history_rate',buckets=25),'历史胜率',rate=True)
    assert canvas.find_withtag('rate_reference') and canvas.find_withtag('series_0')
    draw(canvas,c.chart('recent_settled_profit'),"最近30局",comparison=c.chart('recent_settled_total'))
    assert canvas.find_withtag('series_0') and canvas.find_withtag('series_1') and canvas.find_withtag('zero')
    draw(canvas,[],'无记录');assert canvas.find_all()
    root.destroy()
    report['checks'].append('Windows Tk graphs show initial-funds reference, zero-profit axis, 50% rate axis, both last30 lines and empty-data message')
    c.close(False);c.workspace.audit.close()
report['status']='passed'
report['environment']='isolated Windows Server 2022 runner; not user Windows10 desktop'
report['preservation']='read-only business engine; separate audit branch only; user records never touched'
(ROOT/'delivery_reports').mkdir(exist_ok=True)
(ROOT/'delivery_reports/81858_附加功能图表独立验算.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
