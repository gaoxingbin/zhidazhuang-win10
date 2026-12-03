import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"core"))
import tempfile
import unittest
from copy import deepcopy
from entry_ratio_154 import RATIOS, amount, load, save, proposal
from entry_amounts_153 import defaults
from entry_switches_134 import defaults as switches
from casino_road_141 import PATTERNS


def base(**changes):
    state=dict(active=True, models=('二加一',), graph_models=(), stake='40',
               full_board_pattern='', count=1, stakes=('40','80','160'))
    state.update(changes)
    return state


def selected(state, average='100', percent=60):
    return proposal(state, {}, '', switches(), {}, '', True, defaults(), average, percent)


class RatioTests(unittest.TestCase):
    def test_six_quotes_live_changes_and_tens_rounding(self):
        self.assertEqual(tuple(amount('100',p) for p in RATIOS),('50','60','70','80','90','100'))
        self.assertEqual(amount('120',60),'70')
        self.assertEqual(amount('0.1',100),'0')
        self.assertEqual(amount('0.1',50),'0')
        self.assertEqual(amount('123.45',50),'60')
        for value in ('—',None,'wrong','-1','NaN','Infinity'):
            self.assertIsNone(amount(value,60))

    def test_selection_persists_and_invalid_does_not_replace_saved_choice(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertIsNone(load(folder))
            for p in RATIOS:
                self.assertEqual(save(folder,p),p)
                self.assertEqual(load(folder),p)
            with self.assertRaises(ValueError):save(folder,55)
            self.assertEqual(load(folder),100)
            self.assertIsNone(save(folder,'manual'))
            self.assertIsNone(load(folder))

    def test_all_eighteen_models_use_manual_amounts_without_mutating_state(self):
        states=[base(models=(name,)) for name in ('三珠路','单跳','打不同','二加一')]
        states += [base(models=(),graph_models=(name,)) for name in ('拍拍连','单拍连','闲转庄')]
        states += [base(models=(),full_board_pattern='PPB')]
        states += [base(models=(),casino_rolling_matches=((side,p),))
                   for side,patterns in PATTERNS.items() for p in patterns]
        self.assertEqual(len(states),18)
        manual={key:'999' for key in defaults()}
        for state in states:
            before=deepcopy(state)
            for percent in RATIOS:
                picked=proposal(state,{},'',switches(),{},'999',True,manual,'100',percent)
                self.assertIsNotNone(picked, state)
                if '拍拍连' in state.get('graph_models', ()):
                    self.assertEqual(picked['amount'],'999')
                    self.assertTrue(picked['pat_priority'])
                else:
                    self.assertEqual(picked['amount'],'999')
                    self.assertEqual(picked['ratio_percent'],percent)
            self.assertEqual(state,before)
        self.assertTrue(all(v=='999' for v in manual.values()))

    def test_unknown_amount_clears_stale_and_manual_fallback(self):
        for p in RATIOS:
            picked=selected(base(reverse_single_signal=True),'100',p)
            self.assertEqual((picked['name'],picked['amount']),('二加一',str(p)))
        picked=selected(base(),'—',60)
        self.assertEqual(picked['amount'],'')
        self.assertFalse(picked['ratio_average_available'])
        manual=dict(defaults(), **{'二加一':'123'})
        picked=proposal(base(),{},'',switches(),{},'',True,manual,'100',None)
        self.assertEqual(picked['amount'],'123')
        self.assertIsNone(selected(base(models=()),'100',60))

    def test_real_live_average_path_updates_bet_without_new_hand_or_settings_write(self):
        from types import SimpleNamespace as NS
        from six_model_ui_63 import SixModelUI
        from modification_ui import ModificationUI
        class Var:
            def __init__(self,value=''):self.value=value;self.callback=None
            def get(self):return self.value
            def set(self,value):
                self.value=str(value)
                if self.callback:self.callback()
        ui=SixModelUI.__new__(SixModelUI)
        app=NS(bet=Var('40'),direction=Var('庄'))
        ui.app=app;app.six_model_ui=ui
        ui.enabled=switches();ui.entry_amounts=defaults();ui.ratio_percent=60
        ui.ratio_average='—';ui.ratio_panel=None;ui._ratio_refreshing=False
        ui._ratio_inputs=None;ui._last_signal_signature=None
        ui.road=None;ui.signal_label=None;ui.inline=NS(configure=lambda **kw:None)
        for name in ('pat_count_label','text','compact_amount','compact_source'):setattr(ui,name,Var())
        ui.update(base(),{'average':'100'})
        self.assertEqual(app.bet.get(),'60')
        app.sides={'current':{'average':Var(),'interval':Var()}}
        for name in ('preview_totals','preview_averages','history_totals','history_averages'):
            setattr(app,name,{kind:Var() for kind in ('win','loss')})
        live=ModificationUI.__new__(ModificationUI)
        live.app=app;live.goal=Var('1000');live.dynamic=Var()
        data=dict(diff=-10,manual_target='1000',auto_target='0',real='0',reached=[])
        live.data={'current':deepcopy(data),'history':deepcopy(data),
                   'settings':{'current.goal':'1000','history.goal':'1000'}}
        live.live()
        from edition import DIRECTION
        if DIRECTION=='B':
            # 241: 平均负只算真实输赢；只有虚拟追加1000、真实盈亏0 → 平均负为“—”
            self.assertEqual(app.sides['current']['average'].get(),'—')
            return
        self.assertEqual(app.sides['current']['average'].get(),'100')
        live.data['current']['manual_target']='1200'
        before=deepcopy(live.data)
        live.live()
        self.assertEqual(app.sides['current']['average'].get(),'120')
        self.assertEqual(app.bet.get(),'70')
        self.assertIn('70',ui.compact_source.get())
        self.assertEqual(ui._ratio_inputs[0]['count'],1)
        self.assertEqual(live.data,before)
        # Real Tk amount traces re-enter the live calculation synchronously.
        # The grey caption must agree with the corrected input, even if an
        # outer settings render started with a stale snapshot average.
        app.bet.callback=live.live
        ui.update(base(),{'average':'100'})
        self.assertEqual(app.sides['current']['average'].get(),'120')
        self.assertEqual(app.bet.get(),'70')
        self.assertIn('70',ui.compact_source.get())



class NativeRatioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import tkinter as tk
        from tkinter import ttk
        from types import SimpleNamespace
        try:cls.root=tk.Tk()
        except tk.TclError as exc:
            import sys
            if sys.platform=='win32':raise
            raise unittest.SkipTest('Native display unavailable: '+str(exc))
        cls.tk,cls.ttk,cls.NS=tk,ttk,SimpleNamespace

    @classmethod
    def tearDownClass(cls):cls.root.destroy()

    def test_vertical_exclusive_selection_live_quote_persistence_and_hidden_window(self):
        from six_model_ui_63 import SixModelUI
        from entry_amounts_153 import load as load_manual
        from entry_amounts_153 import save as save_manual
        tk,ttk=self.tk,self.ttk
        with tempfile.TemporaryDirectory() as folder:
            saved=save_manual(folder,defaults())
            app=self.NS(tk=tk,ttk=ttk,root=self.root,entry_switch_directory=folder,
                        controller=None,pattern_entry_ui=self.NS(values={},directory=folder),
                        bet=tk.StringVar(self.root),direction=tk.StringVar(self.root))
            core=ttk.Frame(self.root)
            ui=SixModelUI(app,core)
            ui.update(base(),{'average':'100'})
            ui.settings();self.root.update()
            panel=ui.ratio_panel
            self.assertEqual([r.cget('value') for r in panel.radios],list(map(str,RATIOS)))
            self.assertEqual(len({r.winfo_x() for r in panel.radios}),1)
            self.assertEqual(len({v.winfo_x() for v in panel.values}),1)
            self.assertEqual([int(r.grid_info()['row']) for r in panel.radios],list(range(2,8)))
            from edition import DIRECTION
            if DIRECTION=='B':
                # 241: 只打庄的下注金额由“下一注▸注码组合”决定，比例按钮变灰，点了不改金额。
                self.assertTrue(all(r.instate(['disabled']) for r in panel.radios))
                before=app.bet.get(); panel.radios[1].invoke()
                self.assertIsNone(load(folder)); self.assertEqual(app.bet.get(),before)
                return
            panel.radios[1].invoke() # 60% (one mutually exclusive variable)
            self.assertEqual(load(folder),60)
            self.assertEqual(app.bet.get(),'60')
            self.assertIn('二加一',ui.compact_source.get())
            self.assertIn('60',ui.compact_source.get())
            ui.set_weighted_average('120');self.root.update()
            self.assertEqual(app.bet.get(),'70')
            self.assertEqual(panel.quotes[60].get(),'70 元')
            panel.radios[-1].invoke()
            self.assertEqual(panel.choice.get(),'100')
            self.assertEqual(app.bet.get(),'120')
            ui.update(base(reverse_single_signal=True), {'average':'120'})
            # B219: 二加一突破 stays visible with the 买闲总开关 off.
            self.assertIn('突破打单跳 买闲', ui.compact_source.get())
            ui.player_master_switch.invoke()
            self.assertTrue(ui.player_enabled)
            ui.settings_window.event_generate('<<Unused>>')
            # Invoke the same close callback used by the window close button.
            callback=ui.settings_window.protocol('WM_DELETE_WINDOW')
            ui.settings_window.tk.call(callback)
            ui.set_weighted_average('150')
            self.assertEqual(app.bet.get(),'150')
            self.assertIn('150',ui.compact_source.get())
            ui.update(base(reverse_single_signal=True),{'average':'150'})
            self.assertEqual(app.bet.get(),'150')
            self.assertIn('突破打单跳 买闲',ui.compact_source.get())
            ui.update(base(),{'average':'—'})
            self.assertEqual(app.bet.get(),'')
            self.assertEqual(ui.compact_amount.get(),'')
            self.assertEqual(load_manual(folder),saved)
            ui.unified_amounts = {'B': '80'}
            ui.refresh_ratio_selection()
            self.assertEqual(app.bet.get(),'80')
            ui.entry_amounts = save_manual(folder,dict(defaults(),**{'二加一':'123'}))
            ui.refresh_ratio_selection()
            self.assertEqual(app.bet.get(),'123')
            ui.entry_amounts['二加一'] = '0'
            ui.refresh_ratio_selection()
            self.assertEqual(app.bet.get(),'0')
            core.destroy()
