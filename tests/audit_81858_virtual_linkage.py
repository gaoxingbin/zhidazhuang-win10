"""Separate Windows-only 81858 target/capital/averages/tier/preview integration oracle.
This file never runs against personal databases and does not alter shipping code.
"""
from pathlib import Path
from decimal import Decimal,ROUND_HALF_UP
import json,sys,tempfile,time
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'core'),str(ROOT)]
from app_controller import Controller
D=Decimal
def dec(v):return D(str(v))
def round2(v):return dec(v).quantize(D('.01'),rounding=ROUND_HALF_UP)
def val(label,actual,expected):
    if dec(actual)!=dec(expected):raise AssertionError(f'{label}: actual={actual!r}; expected={expected!r}')
def text_equals(label,actual,expected):
    if actual!=expected:raise AssertionError(f'{label}: actual={actual!r}; expected={expected!r}')
checks=[]
with tempfile.TemporaryDirectory(prefix='zdb-81858-virtual-linkage-') as folder:
    c=Controller(Path(folder)/'loss-plus-virtual')
    try:
        c.record('P',410)
        original=c.snapshot()
        assert original['state']['F']==-1
        def frozen_real(s):
            return (s['funds'],s['state']['L'],s['state']['S'],s['state']['K'],s['state']['I'],
                tuple((name,tuple(c.chart(name))) for name in ('funds','history_profit','round_profit','history_diff','current_diff')))
        immutable=frozen_real(original)
        val('pre-initial',original['virtual']['initial'],2000)
        val('pre-real funds',original['funds'],1590)
        val('pre-current pnl',original['virtual']['profit'],-410)
        val('pre-current avg',original['display']['current']['average'],-410)
        val('pre-current lower',original['display']['current']['lower'],615)
        val('pre-historical avg',original['display']['history']['average'],-410)

        s=c.append_virtual('220.00','append-220')
        val('post real funds unchanged',s['funds'],1590)
        val('post initial unchanged',s['virtual']['initial'],2000)
        val('post virtual assets',s['virtual']['assets'],1370)
        val('post target',s['virtual']['target'],220)
        val('post strategy pnl',s['virtual']['profit'],-630)
        val('post displayed round pnl',s['strategy_state']['I'],-630)
        val('post avg',s['display']['current']['average'],-630)
        val('post lower',s['display']['current']['lower'],945)
        val('post upper',s['display']['current']['upper'],170)
        text_equals('post interval message',s['display']['current']['text'],'超出常规区间')
        val('post historical avg unchanged',s['display']['history']['average'],-410)
        val('post history lower unchanged',s['display']['history']['lower'],615)
        val('post history upper unchanged',s['display']['history']['upper'],170)
        assert frozen_real(s)==immutable,'virtual additions may not alter real events or graphs'
        checks.append('P410 + virtual220 => true funds1590, initial2000, virtual assets1370, strategy pnl-630, current avg-630, lower945; history avg-410 stays unchanged')

        for request_id,x in [('append-30',30),('append-40',40)]:
            c.append_virtual(x,request_id)
        s=c.append_virtual(40,'append-40')
        val('idempotent total',s['virtual']['target'],290)
        assert len(c.virtual.rows())==3
        val('idempotent virtual profit',s['virtual']['profit'],-700)
        val('idempotent virtual assets',s['virtual']['assets'],1300)
        val('average after three additions',s['display']['current']['average'],-700)
        val('lower after three additions',s['display']['current']['lower'],1050)
        assert frozen_real(s)==immutable
        checks.append('multiple additions + same request ID repeated => never double counts, left average/lower update while right/real values stay fixed')

        s=c.set_tiers(['45','110','2000','12345'],['77','150','1000','56789'])
        assert s['tiers']['current']==['45','110','2000','12345']
        assert s['tiers']['history']==['77','150','1000','56789']
        val('current upper from its own third tier',s['display']['current']['upper'],1700)
        val('history upper from separate third tier',s['display']['history']['upper'],850)
        text_equals('current interval',s['display']['current']['text'],'1050～1700元')
        text_equals('history interval',s['display']['history']['text'],'615～850元')
        previous_uppers=(s['display']['current']['upper'],s['display']['history']['upper'])
        s=c.set_tiers(['1','2','2000','999999'],['3','4','1000','333333'])
        assert (s['display']['current']['upper'],s['display']['history']['upper'])==previous_uppers
        val('history profit untouched',s['state']['L'],-410)
        checks.append('left/right editable tier amounts independent; upper exclusively tier3 * .85 rounded to tens, lower follows virtual-adjusted average; tier1/2/4 do not change upper')

        before=c.snapshot();before_real=frozen_real(before)
        for direction in ('庄','闲'):
            p=c.snapshot(100,direction)['display']['preview']
            d=1 if direction=='庄' else -1
            gain=D('95') if direction=='庄' else D('100')
            val('preview net',p['B9'],gain)
            assert p['B5']==('自动归零' if before['state']['F']+d==0 else round2((D('-700')+gain)/abs(before['state']['F']+d)))
            assert p['B6']==('自动归零' if before['state']['F']-d==0 else round2(D('-800')/abs(before['state']['F']-d)))
            val('historical preview win',p['I7'],D('-410')+gain)
            val('historical preview loss',p['K7'],D('-510'))
        assert frozen_real(c.snapshot())==before_real
        checks.append('winning/losing 100 hypothetical bet uses virtual-adjusted round profit but true historical profit; neither preview writes money or hands')

        s=c.revise_virtual('append-40',60)
        val('edit single entry total',s['virtual']['target'],310)
        val('edit current avg',s['display']['current']['average'],-720)
        val('edit current lower',s['display']['current']['lower'],1080)
        s=c.remove_virtual_entries(['append-30'])
        val('delete one target',s['virtual']['target'],280)
        val('delete one current pnl',s['virtual']['profit'],-690)
        val('delete current avg',s['display']['current']['average'],-690)
        s=c.set_virtual_total(350)
        val('set total is replacement NOT addition',s['virtual']['target'],350)
        val('set total current lower',s['display']['current']['lower'],1140)
        s=c.set_virtual_total(0)
        val('clear total',s['virtual']['target'],0)
        val('clear real assets still fixed',s['funds'],1590)
        val('clear virtual assets equals initial plus real round loss',s['virtual']['assets'],1590)
        val('clear current avg',s['display']['current']['average'],-410)
        val('clear current lower',s['display']['current']['lower'],615)
        val('clear historical average',s['display']['history']['average'],-410)
        assert frozen_real(s)==immutable
        checks.append('single virtual entry edit/delete, effective total replacement and reset to zero each reflow left average/lower without real or historical changes')

        s=c.append_virtual(220,'return-220')
        archive=c.backup_now()
        assert archive['verification']['status']=='passed'
        expected={k:s[k] for k in ('funds','virtual','display','tiers','state')}
        c.close(False);c.workspace.audit.close()
        c=Controller(Path(folder)/'loss-plus-virtual')
        after=c.snapshot()
        assert {k:after[k] for k in expected}==expected,'restart changed saved virtual or tiers'
        val('post-restart dynamic lower',after['display']['current']['lower'],945)
        checks.append('backup and actual close/reopen retain virtual target, both tiers, real funds, current/historical averages and dynamic ranges')
    finally:
        c.close(False);c.workspace.audit.close()

    d=Controller(Path(folder)/'positive-profit')
    try:
        d.set_initial(30000);d.append_virtual(100)
        s=d.snapshot()
        val('prebet initial',s['virtual']['initial'],30000)
        val('prebet virtual',s['virtual']['assets'],29900)
        assert s['state']['S']==0
        d.record('B',100);s=d.record('B','5.26')
        val('positive two wins real profit',s['state']['L'],100)
        val('positive real assets',s['funds'],30100)
        val('positive virtual assets',s['virtual']['assets'],30000)
        val('positive target',s['virtual']['target'],100)
        val('positive strategy profit',s['virtual']['profit'],0)
        val('positive current average',s['display']['current']['average'],0)
        val('positive current lower',s['display']['current']['lower'],0)
        val('positive historical average',s['display']['history']['average'],50)
        val('positive historical lower',s['display']['history']['lower'],75)
        s=d.set_virtual_total(80)
        val('reduce target virtual assets',s['virtual']['assets'],30020)
        val('reduce target round average',s['display']['current']['average'],10)
        val('reduce target current lower',s['display']['current']['lower'],15)
        val('reduce target history lower remains',s['display']['history']['lower'],75)
        val('reduce target true assets unchanged',s['funds'],30100)
        s=d.set_initial(35000)
        val('adjusted initial',s['virtual']['initial'],35000)
        val('adjusted real account',s['funds'],35100)
        val('adjusted virtual account',s['virtual']['assets'],35020)
        val('initial edit current average unchanged',s['display']['current']['average'],10)
        val('initial edit history average unchanged',s['display']['history']['average'],50)
        before=s
        s=d.record(None,cash=250)
        val('cash-in real account',s['funds'],35350)
        val('cash-in virtual account stays',s['virtual']['assets'],35020)
        val('cash-in average unchanged',s['display']['current']['average'],10)
        val('cash-in history average unchanged',s['display']['history']['average'],50)
        checks.append('positive-profit example: initial30k, virtual100, real wins100, true30,100 virtual30,000; target80 -> left avg10/lower15; changing initial and cash only affects appropriate asset fields')
    finally:d.close(False);d.workspace.audit.close()

    e=Controller(Path(folder)/'round-reset')
    try:
        e.record('P',100)
        e.append_virtual(60)
        before=e.snapshot()
        val('pre-reset virtual target',before['virtual']['target'],60)
        val('pre-reset current lower',before['display']['current']['lower'],240)
        s=e.record('B',100)
        assert s['state']['F']==0 and s['state']['K']==0
        val('auto round reset target',s['virtual']['target'],0)
        val('auto reset real funds',s['funds'],1995)
        val('auto reset virtual assets',s['virtual']['assets'],2000)
        val('auto reset current avg',s['display']['current']['average'],0)
        val('auto reset current lower',s['display']['current']['lower'],0)
        assert len(e.virtual.rows())==1,'archived virtual entries must remain available'
        s=e.record('P',10)
        val('new round after automatic reset virtual assets',s['virtual']['assets'],1990)
        s=e.append_virtual(50)
        val('new round current strategy profit',s['virtual']['profit'],-60)
        val('new round current lower',s['display']['current']['lower'],90)
        old_sig=(s['state']['S'],s['state']['L'],s['funds'],s['state']['K'])
        s=e.reset_virtual()
        assert (s['state']['S'],s['state']['L'],s['funds'],s['state']['K'])==old_sig
        val('virtual-only reset target',s['virtual']['target'],0)
        val('virtual-only reset strategy profit',s['virtual']['profit'],0)
        val('virtual-only reset current lower',s['display']['current']['lower'],0)
        checks.append('natural B/P equal-count closure archives old target; newly opened real round starts fresh, independent virtual reset only resets virtual strategy and left lower')
    finally:e.close(False);e.workspace.audit.close()

    # 120 additive iterations check changing targets without touching real funds or historical state.
    f=Controller(Path(folder)/'random-additions')
    try:
        f.set_initial(1800)
        f.record('P',123)
        real=f.snapshot();target=D(0)
        immutable=(real['funds'],real['state']['L'],real['state']['K'],real['state']['S'],real['display']['history'].copy())
        for i in range(120):
            amount=D(i+1)/100
            target+=amount
            view=f.append_virtual(amount,request_id='uuid-'+str(i))
            val('iteration target '+str(i),view['virtual']['target'],target)
            val('iteration virtual profit '+str(i),view['virtual']['profit'],-D(123)-target)
            val('iteration virtual assets '+str(i),view['virtual']['assets'],D(1800)-D(123)-target)
            val('iteration average '+str(i),view['display']['current']['average'],round2(-D(123)-target))
            val('iteration lower '+str(i),view['display']['current']['lower'],round2(abs(round2(-D(123)-target))*D('1.5')))
            assert (view['funds'],view['state']['L'],view['state']['K'],view['state']['S'],view['display']['history'])==immutable
        val('120 additions sum',target,D('72.60'))
        checks.append('120 incremental virtual additions with precise cents dynamically update current assets, average and range on every step, never change real funds/history')
    finally:f.close(False);f.workspace.audit.close()

    # Verify actual Tk text and unsaved tier edits, not just underlying calculations.
    import tkinter as tk
    from decimal import Decimal
    from desktop_app import Desktop
    root=tk.Tk();root.geometry('640x1000+0+0')
    app=Desktop(root,str(Path(folder)/'native-tk'))
    deadline=time.monotonic()+30
    while (not app.controller or app.busy or not hasattr(app,'view')) and time.monotonic()<deadline:
        root.update();time.sleep(.02)
    assert app.controller and not app.busy,'native app startup timeout'
    try:
        def worker():
            app.controller.record('P',410)
            app.controller.append_virtual(220)
            return app.controller.snapshot()
        s=app.executor.submit(worker).result(timeout=45)
        app.render(s);root.update()
        rows=dict(line.split('：',1) for line in app.fund_text.get().split('\n') if '：' in line)
        val('native right true funds',rows['本回合账户资产'],1590)
        val('native right initial',rows['初始账户资产'],2000)
        val('native right virtual assets',rows['虚拟做盘资产'],1370)
        val('native right appended amount',rows['本回合虚拟追加'],220)
        val('native right true round pnl',rows['账户回合实盈亏'],-410)
        val('native right virtual pnl',rows['做盘虚拟盈亏'],-630)
        val('native left average',app.sides['current']['average'].get(),-630)
        val('native history average',app.sides['history']['average'].get(),-410)
        assert app.sides['current']['interval'].get()=='超出常规区间'
        app.tiers['current'][2].set('2000')
        app.tiers['history'][2].set('1000')
        app.live_calculation()
        assert app.sides['current']['interval'].get()=='945～1700元'
        assert app.sides['history']['interval'].get()=='615～850元'
        app.bet.set('100');app.direction.set('庄');app.live_calculation()
        assert app.preview_totals['win'].get()=='-535.00'
        assert app.preview_totals['loss'].get()=='-730.00'
        assert app.preview_averages['win'].get()=='自动归零'
        val('native loss preview average',app.preview_averages['loss'].get(),-365)
        val('native historical win preview',app.history_totals['win'].get(),-315)
        val('native historical loss preview',app.history_totals['loss'].get(),-510)
        checks.append('real Windows Tk 640x1000 main UI: true/initial/virtual assets and both average/interval fields refresh; changing left/right tiers and hypothetical previews also update')
    finally:
        app.executor.submit(app.controller.close,False).result(timeout=45)
        app.executor.submit(app.controller.workspace.audit.close).result(timeout=45)
        app.executor.shutdown(wait=True)
        root.destroy()

report={'status':'passed','checks':checks,'scope':'isolated synthetic Windows Server 2022 checks against exact 81858 code; does not import or alter real user data','client_windows10_tested':False,'original_release_modified':False}
(ROOT/'delivery_reports').mkdir(exist_ok=True)
(ROOT/'delivery_reports/81858_虚拟追加资金平均数注码联动复核.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
