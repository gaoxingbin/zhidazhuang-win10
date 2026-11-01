"""Seeded Player soak: independent arithmetic oracle and optional native Tk rendering.

Only generated, isolated ledgers; never reads a user's profile.
"""
from pathlib import Path
from decimal import Decimal as D, ROUND_HALF_UP
from copy import deepcopy
from unittest.mock import patch
import argparse, json, random, sys, tempfile, time, traceback

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'core')]
from desktop_app import boot

SEED = 8185818
NODES = {5: D(10), 10: D(20), 15: D(70), 20: D(1000)}


def rounded(v):
    return str(int(v.quantize(D(1), rounding=ROUND_HALF_UP)))


class Reference:
    def __init__(self, goal):
        self.goal = D(goal)
        self.n = self.diff = self.raw = self.start = self.peak = self.number = 0
        self.real = self.target = self.money_real = self.money_target = self.maximum = D(0)
        self.reached = set()
        self.active = False
        self.money = []
        self.returns = []
        self.positions = []
        self.side = ''

    def reset(self, reset_diff=False):
        self.real = self.target = D(0)
        self.reached.clear()
        if reset_diff:
            self.diff = 0

    def add(self, value):
        self.target += value
        self.money_target += value
        self.active |= self.money_target > self.money_real

    def record(self, result, profit):
        self.n += 1
        self.diff += 1 if result == 'P' else -1
        self.real += profit
        self.money_real += profit
        for level, value in NODES.items():
            if -self.diff >= level and level not in self.reached:
                self.reached.add(level)
                self.add(value * self.goal / 1000)
        self.maximum = max(self.maximum, -self.money_real)
        self.active |= self.money_target > self.money_real
        if self.active and self.money_real >= self.money_target:
            self.money.append({'number': len(self.money) + 1, 'max_assets': str(self.maximum), 'end': self.n})
            self.money_real = self.money_target = self.maximum = D(0)
            self.active = False
        self.raw += 1 if result == 'B' else -1
        if abs(self.raw) > self.peak:
            self.peak = abs(self.raw)
            self.positions = [self.n]
            self.side = result
        elif self.raw and abs(self.raw) == self.peak:
            self.positions.append(self.n)
        if self.raw == 0:
            self.number += 1
            for pos in self.positions:
                self.returns.append(dict(number=self.number, side=self.side, peak=self.peak,
                                         to_peak=pos-self.start, to_zero=self.n-pos, total=self.n-self.start))
            self.start = self.n
            self.positions = []
            self.peak = 0

    def verify(self, v):
        for k, expected in dict(count=self.n, diff=self.diff, real=self.real, target=self.target,
                                profit=self.real-self.target, max_assets=self.maximum).items():
            assert D(str(v[k])) == expected, (k, v[k], str(expected), self.n)
        avg = (self.target-self.real)/(-self.diff) if self.diff < 0 and self.target > self.real else None
        assert v['average'] == (rounded(avg) if avg is not None else '—')
        assert v['dynamic'] == ([int(rounded(avg*D(i)/10)) for i in range(13, 26)] if avg is not None else [])
        assert v['reached'] == sorted(self.reached)
        assert v['money_rounds'] == self.money
        assert v['money_number'] == len(self.money)+1
        assert v['returns'] == sorted(self.returns, key=lambda r: -r['peak'])
        assert v['return_current'] == dict(number=self.number+1, side=self.side, peak=self.peak,
                                           positions=self.positions, count=self.n-self.start)
        assert v['distribution'] == [dict(deficit=n, addition=str(a*self.goal/1000),
                                           cumulative=str(sum(v for k, v in NODES.items() if k <= n)*self.goal/1000))
                                      for n, a in NODES.items()]


def run(controller, emit=None):
    started = time.perf_counter()
    rng = random.Random(SEED)
    c = controller
    c.set_initial(8000)
    c.modification.set('clock.rate', '100')
    c.modification.set('wage.rate', '100')
    cur, hist = Reference(1000), Reference(1000)
    total = cash = D(0)
    bets = []
    profits = []
    banker = f = g = h = 0
    round_profit = D(0)
    clocks = []
    clock_start = 0
    wages = [dict(rate=D(100), count=0, profit=D(0))]
    checks = 0
    query_checks = 0
    for i in range(1, 10001):
        # Guaranteed thresholds, long runs and single jumps before random cases.
        result = ('B' if i <= 20 else 'P') if i <= 40 else ('BP'[i % 2] if i <= 80 else rng.choice('BP'))
        stake = rng.choice(['0', '0.1', '15', '15.01', '99.99', str(D(rng.randrange(1000000))/100)])
        manual = i % 997 == 0
        transfer = rng.choice([-100, 100, 250]) if i % 1103 == 0 else None
        previous_f = f
        if manual or f == 0:
            f = g = h = 0
            round_profit = D(0)
            if i > 1:
                cur.reset(True)
        f += 1 if result == 'B' else -1
        g += 1
        h += result == 'B'
        profit = D(stake) * (1 if result == 'P' else -1)
        round_profit += profit
        if f == 0:
            g = h = 0
            round_profit = D(0)
        total += profit
        banker += result == 'B'
        cash += D(transfer or 0)
        bets.append(D(stake))
        profits.append(profit)
        for ref in (cur, hist):
            ref.record(result, profit)
        if f == 0:
            cur.reset(True)
        v = c.record_symbol('B' if result=='P' else 'P', stake, manual=manual, cash=transfer)
        wages[-1]['count'] += 1
        wages[-1]['profit'] += profit
        state = v['state']
        assert (state['S'], state['J'], state['K'], state['F'], state['G'], state['H']) == (i, banker, 2*banker-i, f, g, h)
        assert D(state['D']) == profit and D(state['L']) == total and D(state['I']) == round_profit
        assert D(v['funds']) == 8000 + total + cash
        for side, ref in [('current', cur), ('history', hist)]:
            ref.verify(v['modification'][side])
        assert D(v['virtual']['target']) == cur.target
        assert D(v['virtual']['profit']) == cur.real-cur.target
        assert D(v['virtual']['assets']) == 8000+cur.real-cur.target
        mod = v['modification']
        assert mod['clock'][0]['count'] == i-clock_start
        assert [r['count'] for r in mod['clock'][1:]] == [x[0] for x in reversed(clocks)]
        for actual, expected in zip(mod['wages'], wages):
            assert actual['count'] == expected['count'] and D(actual['profit']) == expected['profit']
            assert D(actual['hours']) == D(expected['count'])/expected['rate']
        hours = sum((D(w['count'])/w['rate'] for w in wages), D(0))
        assert D(mod['wage_total']['profit']) == total
        assert D(mod['wage_total']['hours']) == hours
        assert mod['wage_total']['hourly'] == (str(total/hours) if total > 0 else None)
        checks += 1
        if emit:
            emit(v, dict(n=i, count=g, banker=banker, round_banker=h, raw=f, stake=stake,
                         table=c.batch_rows()['rows'] if i%1000==0 else None))
        if i % 500 == 0:
            for _ in range(5):
                a = rng.randint(1, i)
                b = rng.randint(a, i)
                r = c.modification.interval(a, b)
                expected = sum(profits[a-1:b], D(0))
                assert r['count'] == b-a+1 and D(r['profit']) == expected
                assert D(r['average']) == expected/(b-a+1)
                query_checks += 1
            assert c.self_check(True)['status'] == 'passed'
            assert not v['backup_blocked']
        if i % 1250 == 0:
            c.modification.finish_clock()
            clocks.append((i-clock_start, c.modification.settings()['clock.rate']))
            clock_start = i
        if i in (2500, 5000, 7500):
            rate = D(rng.choice([90, 110, 120]))
            c.modification.set('wage.rate', str(rate))
            if wages[-1]['rate'] != rate:
                wages.append(dict(rate=rate, count=0, profit=D(0)))
        if i % 1000 == 0:
            print(json.dumps(dict(progress=i, seconds=round(time.perf_counter()-started, 2))), flush=True)
    from turnover_periods import dated_report
    turnover = dated_report(c.ledger.path)
    assert turnover['count'] == 10000 and D(turnover['total']) == sum(bets, D(0))
    for batch in range(1, 5):
        rows = c.batch_rows(batch)['rows']
        assert len(rows) == 2500
        assert [r['count'] for r in rows] == list(range((batch-1)*2500+1, batch*2500+1))
    curves = ['funds', 'history_profit', 'history_diff', 'current_diff', 'round_profit',
              'manual_diff', 'settled_profit', 'settled_funds', 'current_rate', 'history_rate']
    for name in curves:
        points = c.chart(name)
        for x, y in points:
            assert D(str(x)).is_finite() and D(str(y)).is_finite()
    destination = Path(tempfile.mkdtemp(prefix='81858-random-exports-'))
    for kind in ('history', 'rounds', 'cash'):
        c.export(destination/(kind+'.csv'), kind)
        assert (destination/(kind+'.csv')).stat().st_size > 0
    before = deepcopy(c.snapshot())
    archive = c.backup_now()
    assert archive['verification']['status'] == 'passed'
    workspace = c.workspace
    c.close(False)
    workspace.restore_backup(archive['path'])
    workspace.audit.close()
    with patch('edition.DIRECTION', 'P'):
        reopened = boot(workspace.root)
    try:
        after = reopened.snapshot()
        for field in ('state', 'funds', 'virtual', 'tiers', 'modification'):
            assert before[field] == after[field], ('restore mismatch', field)
        assert reopened.self_check(True)['status'] == 'passed'
    finally:
        reopened.close(False)
        reopened.workspace.audit.close()
    return dict(status='passed', seed=SEED, valid_hands=10000, per_hand_checks=checks,
                interval_queries=query_checks, full_self_checks=21, batches_checked=4,
                final_real_profit=str(total), final_funds=str(8000+total+cash), turnover=str(sum(bets,D(0))),
                banker=banker, player=10000-banker, curve_series=curves,
                backup_restore_reopen='passed', exports='history_rounds_cash',
                scope='generated isolated Player ledger; no user data', seconds=round(time.perf_counter()-started, 2))


def native():
    import tkinter as tk
    from queue import Queue, Empty
    from threading import Event
    import edition
    edition.DIRECTION = 'P'
    edition.NAME = '只打闲81858-18'
    edition.PROFILE = 'ZhiDaZhuang81858-P-18'
    from desktop_app import Desktop
    root = tk.Tk()
    app = Desktop(root, tempfile.mkdtemp(prefix='81858-native-random-'))
    errors = []
    findings = {}
    root.report_callback_exception = lambda kind, value, tb: errors.append(''.join(traceback.format_exception(kind, value, tb)))
    app.messagebox.showerror = lambda title, message: errors.append(str(message))
    deadline = time.monotonic()+1200
    while app.busy or app.controller is None or not hasattr(app, 'view'):
        root.update()
        if errors or time.monotonic() > deadline:
            raise AssertionError(errors or 'startup timeout')
        time.sleep(.005)
    queue = Queue()
    rendered = 0
    detail_checks = 0
    def label_texts(widget):
        result = []
        if 'text' in widget.keys():
            result.append(str(widget.cget('text')))
        for child in widget.winfo_children():
            result.extend(label_texts(child))
        return result
    assert '闲胜率：' in label_texts(app.history_popup)

    def emit(view, ref):
        ack = Event()
        queue.put((view, ref, ack))
        if not ack.wait(120) or errors:
            raise AssertionError(errors or 'render timeout')

    def equal(field, actual, expected, n):
        if str(actual) != str(expected):
            item = findings.setdefault(field, dict(count=0, examples=[]))
            item['count'] += 1
            if len(item['examples']) < 5:
                item['examples'].append(dict(hand=n, actual=str(actual), expected=str(expected)))

    future = app.executor.submit(run, app.controller, emit)
    try:
        while not future.done():
            if time.monotonic() > deadline:
                errors.append('native test timeout')
                raise AssertionError(errors)
            try:
                view, ref, ack = queue.get(timeout=.01)
            except Empty:
                root.update()
                continue
            try:
                app.bet.set(ref['stake'])
                app.render(view)
                n = ref['n']
                for side in ('current', 'history'):
                    count = ref['count'] if side == 'current' else n
                    b = ref['round_banker'] if side == 'current' else ref['banker']
                    equal(side+'.count', app.sides[side]['count'].get(), count, n)
                    equal(side+'.bp', app.sides[side]['bp'].get(), str(count-b)+' / '+str(b), n)
                    equal(side+'.win_rate', app.sides[side]['rate'].get(), format(D(count-b)/count*100, '.2f')+'%' if count else '—', n)
                    equal(side+'.average', app.sides[side]['average'].get(), view['modification'][side]['average'], n)
                    equal(side+'.dynamic', app.sides[side]['interval'].get(), ' / '.join(map(str,view['modification'][side]['dynamic'][:3])) or '—', n)
                    equal(side+'.difference', app.sides[side]['diff'].get(), -view['state']['F' if side=='current' else 'K'], n)
                    equal(side+'.profit', D(app.sides[side]['profit'].get()), D(view['virtual']['profit'] if side=='current' else view['state']['L']), n)
                expected_assets = [view['funds'],view['virtual']['initial'],view['virtual']['assets'],
                                   view['virtual']['target'],str(view['state']['I']),view['virtual']['profit'],
                                   str(n)+'/'+str(view['record_limit'])]
                for index, expected in enumerate(expected_assets):
                    actual = app.asset_rows[index][1].get().replace(' ','')
                    equal('asset.'+str(index), actual, expected, n)
                for kind, result in [('win','P'), ('loss','B')]:
                    for side, group in [('current', app.preview_totals), ('history', app.history_totals)]:
                        # Predict the next record, including natural round reset.
                        r = view['modification'][side]
                        difference = r['diff'] + (1 if result == 'P' else -1)
                        target = D(r['target']) + sum(a*D(view['modification']['settings'][side+'.goal'])/1000
                                                     for k,a in NODES.items() if -difference >= k and k not in r['reached'])
                        real = D(r['real']) + D(ref['stake'])*(1 if result == 'P' else -1)
                        expected = real-target
                        if side == 'current' and ref['raw']+(1 if result == 'B' else -1) == 0:
                            expected = D(0)
                        actual = group[kind].get()
                        if D(actual) != expected:
                            equal(side+'.preview_'+kind, actual, expected, n)
                        averages = app.preview_averages if side=='current' else app.history_averages
                        expected_avg = rounded(-expected/(-difference)) if difference<0 and expected<0 else '—'
                        equal(side+'.preview_average_'+kind, averages[kind].get(), expected_avg, n)
                if n % 1000 == 0:
                    app.render_rows(dict(batch=view['input_batch'],rows=ref['table']))
                    for row in ref['table']:
                        shown=app.tree.item(str(row['id']))
                        symbol='B' if row['result']=='P' else 'P'
                        assert shown['values'][1]==symbol and list(shown['tags'])==[symbol]
                        assert D(str(shown['values'][3]))==D(row['profit'])
                    ui = app.modification_ui
                    ui.open_details()
                    for side in ('current', 'history'):
                        ui.side.set(side)
                        for chart in ('本回合最大动用资产', '时薪'):
                            ui.chart_choice.set(chart)
                            ui.refresh_details()
                            text = ui.text.get('1.0', 'end')
                            for title in ('动态下注13档','预盈分布','资金回合历史','庄闲回归','时薪阶段','综合时薪'):
                                assert title in text
                            selected = view['modification'][side]
                            for index, value in enumerate(selected['dynamic']):
                                assert '×'+str((13+index)/10)+'：'+str(value) in text
                            for row in selected['distribution']:
                                assert f"下风{row['deficit']}口：本档新增 {row['addition']}，累计 {row['cumulative']}" in text
                            for row in selected['money_rounds']:
                                assert f"第{row['number']}资金回合：最大动用资产 {row['max_assets']}" in text
                            for row in view['modification']['wages']:
                                assert f"每小时{row['rate']}口｜累计{row['count']}口｜真实净输赢{row['profit']}" in text
                            for item in ui.chart.find_all():
                                assert all(D(str(x)).is_finite() for x in ui.chart.coords(item))
                            detail_checks += 1
                    ui.details.destroy()
                    ui.details = None
                rendered += 1
                if n % 50 == 0:
                    root.update()
                else:
                    root.update_idletasks()
            except Exception:
                errors.append(traceback.format_exc())
            finally:
                ack.set()
        report = future.result()
        # Exercise the real asynchronous interval-query button after the soak
        # worker has released its executor; no concurrent SQLite access.
        def reopen():
            return boot(app.controller.workspace.root)
        app.controller = app.executor.submit(reopen).result()
        app.render(app.executor.submit(app.controller.snapshot).result())
        ui = app.modification_ui
        ui.open_details()
        for start,end in ((1,10000),(4950,5050),(10000,10000)):
            expected = app.executor.submit(app.controller.modification.interval,start,end).result()
            ui.start.set(str(start));ui.end.set(str(end));ui.query()
            while app.busy:
                root.update();time.sleep(.001)
            assert '真实净输赢 '+expected['profit'] in ui.result.get()
            assert '平均每口 '+expected['average'] in ui.result.get()
            detail_checks += 1
        # Actual user commands and row colours, beyond controller ingestion.
        baseline=D(app.view['funds'])
        for symbol,change,actual in [('B',15,'P'),('P',0,'B')]:
            app.bet.set('15');app.record(symbol)
            while app.busy:root.update();time.sleep(.001)
            if errors:raise AssertionError(errors)
            assert D(app.view['funds'])==baseline+change, dict(symbol=symbol,actual=app.view['funds'],expected=str(baseline+change),state=app.view['state'],backup=app.view['backup'])
            assert app.view['state']['E']==actual
            last=app.tree.get_children()[-1]
            assert app.tree.item(last)['values'][1]==symbol
            assert list(app.tree.item(last)['tags'])==[symbol]
        # Legacy summary, dated turnover and both direction-sensitive graphs.
        from desktop_history_ui import summary_window
        from turnover_periods import show
        def idle():
            while app.busy:root.update();time.sleep(.001)
            if errors:raise AssertionError(errors)
        summary_window(app);idle()
        summary=app.summary_windows[-1][0]
        tree=next(w for w in summary.winfo_children() if w.winfo_class()=='Treeview')
        assert tree.item('player')['values'][0]=='历史闲B口数'
        assert tree.item('banker')['values'][0]=='历史庄P口数'
        assert int(tree.item('history_diff')['values'][1])==-app.view['state']['K']
        summary.destroy()
        show(app);idle()
        assert 'B=闲赢' in app.turnover_tree.heading('4')['text']
        assert app.turnover_tree.item(app.turnover_tree.get_children()[0])['values'][4]=='P'
        app.turnover_window.destroy()
        app.graph();idle()
        chart,load=app.chart_windows[-1]
        combo=next(w for parent in chart.winfo_children() for w in parent.winfo_children() if w.winfo_class()=='TCombobox')
        for title in ('历史闲庄差','历史闲胜率回归（%）'):
            combo.set(title);load();idle()
            last=chart.last_points[-1]
            if title=='历史闲庄差':assert D(str(last[1]))==-app.view['state']['K']
            else:
                expected=D(app.view['state']['S']-app.view['state']['J'])*100/app.view['state']['S']
                assert abs(D(str(last[1]))-expected)<D('1e-20')
        chart.destroy()
        def close():
            app.controller.close(False)
            app.controller.workspace.audit.close()
        app.executor.submit(close).result()
        report.update(native_rendered_hands=rendered, native_details_checks=detail_checks,
                      input_symbols='B=Player win, P=Banker loss',native_symbol_button_checks=2,
                      legacy_summary_turnover_directional_charts='passed',
                      ui_findings=findings, platform=sys.platform,
                      physical_windows10='not_verified', dpi_long_run='not_verified')
        if findings:
            report['status'] = 'ui_mismatches'
        return report
    finally:
        app.executor.shutdown(wait=True)
        root.destroy()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--native-ui', action='store_true')
    args = parser.parse_args()
    report = {}
    try:
        if args.native_ui:
            report = native()
        else:
            with patch('edition.DIRECTION', 'P'):
                controller = boot(tempfile.mkdtemp(prefix='81858-player-random-'))
            report = run(controller)
    except Exception:
        report.update(status='failed', error=traceback.format_exc())
    destination = ROOT/'delivery_reports'/'player-random-10000.json'
    destination.parent.mkdir(exist_ok=True)
    destination.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(report, ensure_ascii=False), flush=True)
    if report.get('status') != 'passed':
        raise SystemExit(1)
