# 235：对照电脑版241 盈亏整理（pnl_organizer）：排序、单独整理、拖动、删除、改金额、小回合分段整理，比每一行显示的格子和分隔线。
import sys,json,random,os
R=os.environ.get('DESKTOP') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0]=[R,os.path.join(R,'core')]
from pnl_organizer import PnlOrganizer, sort_selected_organizer_entries, moved_organizer_entries, SORT_MODES
from decimal import Decimal
seed=int(sys.argv[1]); n=int(sys.argv[2]); rnd=random.Random(seed)
cases=[]
for case in range(n):
    m=rnd.randint(1,60); rows=[]
    for i in range(m):
        rows.append({'id':i*2+1+rnd.randint(0,1)*0,'count':i+1,'profit':str(rnd.choice([Decimal('0.1'),Decimal('-0.1'),Decimal('0'),Decimal('14.25'),Decimal('-15'),Decimal('28.5'),Decimal('-30'),Decimal(rnd.randint(-500,500))/10]))})
    o=object.__new__(PnlOrganizer); o.source_rows=rows; o.hidden=set(); o.order=[]; o.overrides={}; o.round_modes={}; o.sort_mode='normal'; o.natural_view=False
    ops=[]; outs=[]
    for k in range(rnd.randint(1,8)):
        r=rnd.random(); ids=[rid for rid,_ in o.display_entries] if hasattr(o,'display_entries') else []
        if r<0.15: op=['sort',rnd.choice(SORT_MODES)]; o.sort_mode=op[1]; o.natural_view=op[1]=='normal'
        elif r<0.3: c=rnd.randint(1,m); op=['mark',c]; (o.round_modes.__setitem__(c,'normal') if c not in o.round_modes else None)
        elif r<0.42 and o.round_modes: c=rnd.choice(list(o.round_modes)); md=rnd.choice(SORT_MODES); op=['rsort',c,md]
        elif r<0.55 and ids: op=['hide',rnd.choice(ids)]; o.hidden=o.hidden|{op[1]}
        elif r<0.65 and ids: op=['edit',rnd.choice(ids),rnd.choice(['90','-50','0','12.5','0.05'])]
        elif r<0.8 and len(ids)>1: sel=rnd.sample(ids,rnd.randint(2,min(6,len(ids)))); op=['local',sel,rnd.choice(['win_top','loss_top'])]
        elif ids: op=['move',rnd.choice(ids),rnd.choice(ids)]
        else: op=['noop']
        if op[0]=='rsort':
            c,md=op[1],op[2]
            if o.sort_mode=='normal' and o.natural_view: o.round_modes=dict.fromkeys(o.round_modes,'original')
            else: o.round_modes=dict(o.round_modes)
            o.round_modes[c]='original' if md=='normal' else md; o.sort_mode='normal'; o.natural_view=False
        elif op[0]=='edit':
            rid=op[1]; amount=Decimal(op[2]); orig=next((r['profit'] for r in rows if str(r['id'])==rid),None)
            if orig is not None and amount==Decimal(str(orig)): o.overrides.pop(rid,None)
            else: o.overrides[rid]=str(amount)
        elif op[0]=='local':
            ch=sort_selected_organizer_entries(o.display_entries,op[1],op[2])
            if ch!=o.display_entries: o.sort_mode='normal'; o.natural_view=False; o.order=[rid for rid,_ in ch]
        elif op[0]=='move':
            if op[1]!=op[2]:
                ch=moved_organizer_entries(o.display_entries,op[1],op[2])
                if ch!=o.display_entries: o.sort_mode='normal'; o.natural_view=False; o.order=[rid for rid,_ in ch]
        o._recalculate()
        ops.append(op); outs.append({'cells':[[k2,v[0],str(v[1])] for k2,v in o.cells.items()],'div':[[k2,v[0],v[1]] for k2,v in o.dividers.items()],'state':{'hidden':sorted(o.hidden),'order':list(o.order),'overrides':dict(o.overrides),'roundModes':{str(k3):v for k3,v in o.round_modes.items()},'sort':o.sort_mode,'natural':o.natural_view}})
    cases.append({'rows':rows,'ops':ops,'outs':outs})
json.dump(cases,sys.stdout)
