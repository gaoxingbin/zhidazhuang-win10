# 227：数据维护对照。电脑版221随机记一段，再按电脑版同一流程（history_edit 备份→重算→切换）做：
# 按口号更正、撤销最近N口、删除所选（不连续）多口、和局（不计口）；每步之后记下全部数字。
# 另取几段选中区间，记下电脑版 interval_selection 的区间统计文字。
import sys,json,random,tempfile
import os; R=os.environ.get('DESKTOP') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0]=[R,os.path.join(R,'core')]
from app_controller import Controller
from history_edit import prepare_edit,finish_edit
from interval_selection import summarize,report
seed=int(sys.argv[1]); direction=sys.argv[2]; n=int(sys.argv[3])
rnd=random.Random(seed); root=tempfile.mkdtemp()
def opened():
    c=Controller(root)
    with c.ledger.store.db:
        c.ledger.store.db.execute("UPDATE modification_settings SET value=? WHERE key='direction'",(direction,))
    c.modification.cache=c.modification.replay=None
    c.backup_now=lambda *a,**k:None
    return c
c=opened()
lose='P' if direction=='B' else 'B'; win=direction
def snap():
    v=c.snapshot(100,'庄'); v2=c.controls.view(v['strategy_state'],100,'闲')
    cur=v['modification']['current'];his=v['modification']['history'];s=v['state']
    def dv(x): return x if isinstance(x,str) else str(x)
    return dict(funds=str(v['funds']),S=s['S'],F=s['F'],K=s['K'],L=str(s['L']),I=str(s['I']),R=s['R'],V=str(s['V']),
      cur=dict(average=cur['average'],dynamic=cur['dynamic'],target=cur['target'],auto=cur['auto_target'],manual=cur['manual_target'],profit=cur['profit'],
               mnum=cur['money_number'],mhands=cur['money_hands'],mprofit=cur['money_profit'],mgoal=cur['money_goal'],rfa=cur['real_for_average'],
               cd=[r['stake'] for r in cur['count_dynamic']]),
      his=dict(average=his['average'],target=his['target'],profit=his['profit'],dynamic=his['dynamic']),
      cprofit=v['virtual']['combined_profit'],cassets=v['virtual']['combined_assets'],
      icur=v['display']['current']['text'],ihis=v['display']['history']['text'],
      pv={k:dv(v['display']['preview'][k]) for k in ('B5','B6','I7','K7','I9','K9')},
      pv2={k:dv(v2['preview'][k]) for k in ('B5','B6','I7','K7','I9','K9')})
ops=[];snaps=[]
for i in range(n):
    r=rnd.random()
    try:
        if r<0.02: op=['cash',rnd.choice(['500','-300','120.5'])]; c.record(None,cash=op[1])
        elif r<0.04: op=['virt',rnd.choice(['50','100','33.33'])]; c.append_virtual(op[1])
        elif r<0.045: op=['close']; c.finish_money_round()
        elif r<0.05: op=['auto',rnd.choice(['0','200','1500'])]; c.set_auto_virtual_total(op[1])
        else:
            res=lose if rnd.random()<(0.56 if (i//300)%2==0 else 0.44) else win
            stake=rnd.choice(['15','30','40','80','160','0','0.2','25.5','100'])
            op=['rec',res,stake,rnd.random()<0.01]; c.record(res,stake,op[3])
    except ValueError as e: op=['skip',str(e)]
    ops.append(op)
snaps.append(snap())
def rows():
    return [dict(id=eid,count=json.loads(st)['S'],profit=json.loads(st)['D']) for eid,st in c.ledger.store.db.execute('SELECT id,state FROM events WHERE valid=1 ORDER BY global_count,id')]
# 区间统计：连续一段、不连续几口、单口
intervals=[]
all_rows=rows()
for _ in range(6):
    a=rnd.randint(1,len(all_rows)); b=min(len(all_rows),a+rnd.randint(0,120)); pick=all_rows[a-1:b]
    if rnd.random()<0.4: pick=rnd.sample(all_rows,min(len(all_rows),rnd.randint(1,9)))
    intervals.append(dict(counts=[r['count'] for r in pick],text=report(summarize(pick))))
def edit(edits=None,deletes=()):
    global c
    c.close(False)
    staged=prepare_edit(c.workspace,edits=edits,deletes=deletes,reason='227对照')
    finish_edit(c.workspace,staged['ticket'],True,confirm_virtual=staged['requires_confirmation'])
    c=opened()
maint=[]
for step in range(7):
    kind=['correct','undo','delete','vdel','tie','correct','undo'][step]
    rs=rows()
    if kind=='correct':
        k=rnd.randint(1,len(rs)); eid=[r['id'] for r in rs if r['count']==k][0]
        vis=rnd.choice('BP'); stake=rnd.choice([None,'0','55','12.5'])
        from result_symbols import actual_result
        patch={'a':actual_result(vis,direction)}
        if stake is not None: patch['b']=float(stake) if '.' in stake else int(stake)
        edit(edits={eid:patch}); maint.append(['correct',k,vis,stake])
    elif kind=='undo':
        m=rnd.randint(1,7); ids=[r['id'] for r in rs[-m:]]
        edit(deletes=ids); maint.append(['undo',m])
    elif kind=='delete':
        pick=sorted(rnd.sample(rs,4),key=lambda r:r['count']); edit(deletes=[r['id'] for r in pick]); maint.append(['delete',[r['count'] for r in pick]])
    elif kind=='vdel':   # 删除挂着虚拟追加的那一口（追加要保留）
        hit=[r for r in c.ledger.store.db.execute('SELECT a.event_id FROM virtual_entry_anchors a JOIN events e ON e.id=a.event_id WHERE e.valid=1 ORDER BY a.event_id')]
        pick=[r for r in rs if hit and r['id']==rnd.choice(hit)[0]] or [rs[len(rs)//2]]
        edit(deletes=[pick[0]['id']]); maint.append(['delete',[pick[0]['count']]])
    else:
        c.record('T','15',False); maint.append(['tie'])
    snaps.append(snap())
json.dump({'ops':ops,'maint':maint,'snaps':snaps,'intervals':intervals},sys.stdout,ensure_ascii=False)
