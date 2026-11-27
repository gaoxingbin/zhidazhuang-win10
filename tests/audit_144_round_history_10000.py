"""Read-only audit of the released B144 implementation using disposable accounts."""
import json, random, tempfile, sys, time
from collections import deque
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root),str(root/'core')]
from app_controller import Controller
from desktop_app import startup_snapshot
from casino_road_141 import PATTERNS
from player_entry_188 import THREE_OVER_EIGHT, PLAYER_STRENGTH

def audit():
    rng=random.Random(14420261123)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as a, tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as b:
        c,d=Controller(a),Controller(b)
        try:
            for x in (c,d): x.set_initial('1000000')
            total=D(0); banker=0; diff=0; g=h=0; current=D(0)
            small=[]; cash=D(1000000); restarts=0; ends=0; prior={'current':[], 'history':[]}
            closed_types={'current':{}, 'history':{}}
            tail=deque(maxlen=21)
            buy_counts={THREE_OVER_EIGHT:0, PLAYER_STRENGTH:0}
            for i in range(1,10001):
                if i==1 or i%113==0 or i==1614:
                    before=c.snapshot(); z=c.restart_small_round()
                    assert z['hands']==0 and D(z['initial'])==cash,(i,'restart')
                    after=c.snapshot()
                    for k in ('state','funds','virtual','modification','display','strategy_state','tiers','asset_statistics'):
                        assert before[k]==after[k],(i,'restart isolation',k)
                    if i==1614:
                        assert before['state']['S']==after['state']['S']==1613
                        assert z['hands']==0 and D(z['initial'])==D(before['funds'])
                        print('RESTART AT 1613: main ledger unchanged, local count zero',flush=True)
                    small=[]; restarts+=1
                # Mix fixed sequences that close rounds with seeded arbitrary B/P and actual recorded amounts.
                j=(i-1)%100
                side='P' if j<2 else 'B' if j<6 else rng.choice(('B','P'))
                bet='100' if j<6 else rng.choice(('0','0.1','15','40','80','160'))
                stake=D(bet); p=(stake*D('.95')).quantize(D('.01'),rounding=ROUND_HALF_UP) if side=='B' else -stake
                total+=p; cash+=p; banker+=side=='B'; delta=1 if side=='B' else -1
                if diff==0: g=h=0; current=D(0)
                diff+=delta;g+=1;h+=side=='B';current+=p
                if diff==0:g=h=0;current=D(0);ends+=1
                small.append((side,p))
                v=c.record(side,bet); w=d.record(side,bet)
                assert not v['backup_blocked'] and not w['backup_blocked'],(i,'backup')
                for k in ('state','funds','virtual','modification','display','strategy_state','tiers','asset_statistics'):
                    assert v[k]==w[k],(i,'control ledger mismatch',k)
                tail.append(side)
                road=''.join(tail)
                previous=road[:-1]
                expected=[]
                if side=='P':
                    if len(previous)>=8 and (road[-3:].count('P')/3 > road[-8:].count('P')/8
                            and previous[-3:].count('P')/3 <= previous[-8:].count('P')/8):
                        expected.append(THREE_OVER_EIGHT)
                    if len(road)>=20 and road[-20:].count('P')>=11 and road[-10:].count('P')>=6:
                        if len(previous)<20 or previous[-20:].count('P')<11 or previous[-10:].count('P')<6:
                            expected.append(PLAYER_STRENGTH)
                entry=v['six_model']
                assert entry==w['six_model'],(i,'parallel buy-point snapshots')
                assert tuple(expected)==entry['player_indicator_signals'],(i,'Player indicators',road)
                casino=tuple((direction, pattern) for direction, patterns in PATTERNS.items()
                             for pattern in patterns if road.endswith(pattern))
                assert casino==entry['casino_rolling_matches'],(i,'casino buy points')
                for name in expected:buy_counts[name]+=1
                s=v['state']; mod=v['modification']; r=v['small_round']
                assert (s['S'],s['J'],s['K'],s['F'],s['G'],s['H'])==(i,banker,2*banker-i,diff,g,h),(i,'count')
                assert D(s['L'])==total and D(v['funds'])==cash and D(s['I'])==current,(i,'cash')
                assert mod['history']['count']==i and D(mod['history']['real_for_average'])==total,(i,'history not accumulating')
                assert r['hands']==len(small) and r['banker']==sum(t=='B' for t,_ in small) and r['wins']==sum(p>0 for _,p in small) and r['losses']==sum(p<0 for _,p in small),(i,'small counts')
                assert D(r['gained'])==sum((p for _,p in small if p>0),D(0)) and D(r['lost'])==-sum((p for _,p in small if p<0),D(0)),(i,'small cash')
                assert D(r['net'])==sum((p for _,p in small),D(0)),(i,'small net')
                if i in (1614,1615):
                    assert s['S']==i and r['hands']==i-1613
                    print('EXACT RESET CHECK',i,'local',r['hands'],flush=True)
                stats=v['asset_statistics']
                assert stats['history']['hands']==i and D(stats['history']['net'])==total
                assert stats['current']['hands']==mod['current']['money_hands']
                assert D(stats['current']['net'])==D(mod['current']['money_profit'])

                if diff==0: assert s['Z']==i and s['W']!='' and s['Y']=='庄闲相等归零',(i,'BP end marker')
                if i%1000==0 and mod['current']['money_hands']>0:
                    v=c.finish_money_round();w=d.finish_money_round()
                    for k in ('state','funds','virtual','modification','display','strategy_state','tiers','asset_statistics'):
                        assert v[k]==w[k],(i,'manual close isolation',k)
                    assert D(v['funds'])==cash and v['state']['S']==i,(i,'manual close cash')
                    assert v['modification']['current']['money_hands']==0,(i,'manual archive')
                for name in prior:
                    z=v['modification'][name]; rows=z['money_rounds']
                    # Previous closed entries must retain their financial totals and boundaries.
                    keys=('number','type','hands','end','real_profit','virtual_goal','unrecovered_goal','max_average','max_downwind','max_upwind','max_assets','max_capacity')
                    frozen=[tuple(row.get(k) for k in keys) for row in rows]
                    assert frozen[:len(prior[name])]==prior[name],(i,name,'closed rows changed')
                    for row in rows[len(prior[name]):]:
                        typ=row['type'];closed_types[name][typ]=closed_types[name].get(typ,0)+1
                    prior[name]=frozen
                    assert sum(row['hands'] for row in rows)+z['money_hands']==i,(i,name,'round count reconciliation')
                    assert sum((D(row['real_profit']) for row in rows),D(0))+D(z['money_profit'])==total,(i,name,'round profit reconciliation')
                if i%1000==0: print('CHECKPOINT',i,'history_count',mod['history']['count'],'closed', {k:len(v) for k,v in prior.items()},'cash',cash,'restarts',restarts,flush=True)
                if i in (1760,10000):
                    c.close(False)
                    started=time.perf_counter()
                    c=Controller(a)
                    opened=time.perf_counter()
                    startup_view,startup_rows=startup_snapshot(c)
                    ready=time.perf_counter()
                    assert startup_view['state']['S']==i and startup_rows['rows'][-1]['count']==i
                    print('STARTUP',i,'open_ms',round((opened-started)*1000),
                          'snapshot_rows_ms',round((ready-opened)*1000),flush=True)
                if i in (2500,5000,7500):
                    c.close(False);d.close(False);c,d=Controller(a),Controller(b)
                    for x in (c,d):
                        assert not x.blocked,(i,'reopen backup',x.auto.last_backup)
                        assert x.auto.last_backup['status']=='saved',(i,'reopen backup status',x.auto.last_backup)
                        # Repeating verification must reuse identical, verified snapshot.
                        saved=x.auto.last_backup['file']
                        again=x.auto.ensure_due_backup()
                        assert again['status']=='saved' and again['file']==saved,(i,'same backup identity',again)
                    assert c.snapshot()['small_round']['hands']==len(small),(i,'reopen small')
            for x in (c,d):
                assert x.ledger.store.status()['count']==10000
            assert all(buy_counts.values()),buy_counts
            print('BUY POINT AUDIT',buy_counts,flush=True)
            print('AUDIT PASS',json.dumps(dict(hands=10000,small_restarts=restarts,bp_end_markers=ends,closed_types=closed_types,net=str(total),cash=str(cash)),ensure_ascii=False),flush=True)
        finally:
            c.close(False);d.close(False)
if __name__=='__main__':audit()
