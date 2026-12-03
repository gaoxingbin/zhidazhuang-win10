import sys
from pathlib import Path
sys.path[:0]=[str(Path(__file__).resolve().parents[1]),str(Path(__file__).resolve().parents[1]/'core')]
import tempfile
import unittest
from types import SimpleNamespace as NS
from copy import deepcopy
from entry_source_155 import SOURCES,load,save,dynamic_values
from entry_ratio_154 import amount
from entry_switches_134 import defaults as switches
from entry_amounts_153 import defaults
from six_model_ui_63 import SixModelUI
from count_dynamic_ui import DynamicPanel


class Var:
    def __init__(self,value=''):self.value=value;self.callback=None
    def get(self):return self.value
    def set(self,value):
        self.value=str(value)
        if self.callback:self.callback()


def state(**extra):
    result=dict(active=True,models=('二加一',),graph_models=(),stake='40',
                full_board_pattern='',count=1,stakes=('40','80','160'))
    result.update(extra);return result


def presenter(directory):
    ui=SixModelUI.__new__(SixModelUI)
    app=NS(bet=Var('40'),direction=Var('庄'))
    ui.app=app;app.six_model_ui=ui
    ui.switch_directory=directory;ui.enabled=switches();ui.entry_amounts=defaults()
    ui.ratio_percent=60;ui.ratio_average='100';ui.ratio_source='average'
    ui.ratio_sources={'count':'200','amount':'300'}
    ui.ratio_panel=None;ui._ratio_refreshing=False;ui._ratio_inputs=None
    ui._last_signal_signature=None;ui.road=None;ui.signal_label=None
    ui.inline=NS(configure=lambda **kw:None)
    for name in ('pat_count_label','text','compact_amount','compact_source'):setattr(ui,name,Var())
    return ui


class SourceTests(unittest.TestCase):
    def test_save_reload_default_and_invalid_keeps_previous(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(load(folder),'average')
            for source in SOURCES:
                self.assertEqual(save(folder,source),source)
                self.assertEqual(load(folder),source)
            with self.assertRaises(ValueError):save(folder,'wrong')
            self.assertEqual(load(folder),'count')

    def test_both_dynamic_tiers_are_independent_and_match_shown_numbers(self):
        from core.count_dynamic import quotes
        rows=quotes(20,1000,{90:2,80:4,70:6,60:8,50:10,40:12})
        amounts=[str(130+i*10) for i in range(13)]
        result=dynamic_values(rows,amounts,80,4)
        self.assertEqual(result,{'count':'66','amount':'170'})
        self.assertEqual(amount(result['amount'],60),'100')
        result=dynamic_values(rows,amounts,40,12)
        self.assertEqual(result,{'count':'132','amount':'250'})
        self.assertEqual(dynamic_values([],[],80,0),{'count':'—','amount':'—'})

    def test_source_switch_live_updates_no_hand_unavailable_no_stale_money(self):
        with tempfile.TemporaryDirectory() as folder:
            ui=presenter(folder);ui.update(state())
            self.assertEqual(ui.app.bet.get(),'60')
            from edition import DIRECTION
            if DIRECTION=='B':
                # 241: 资金动态只作观察；选它不改下注金额
                self.assertFalse(ui.set_link_source('amount')); self.assertEqual(ui.app.bet.get(),'60')
                ui.set_dynamic_sources({'amount':'400','count':'250'}); self.assertEqual(ui.app.bet.get(),'60')
                return
            ui.set_link_source('amount');self.assertEqual(ui.app.bet.get(),'180')
            self.assertIn('180',ui.compact_source.get())
            ui.set_dynamic_sources({'amount':'400','count':'250'})
            self.assertEqual(ui.app.bet.get(),'240')
            ui.set_weighted_average('120')
            self.assertEqual(ui.app.bet.get(),'240') # different source changes nothing
            ui.set_link_source('count');self.assertEqual(ui.app.bet.get(),'150')
            ui.set_dynamic_sources({'count':'—'})
            self.assertEqual(ui.app.bet.get(),'')
            ui.set_link_source('average');self.assertEqual(ui.app.bet.get(),'70')
            self.assertEqual(ui._ratio_inputs[0]['count'],1)
            ui.update(state(reverse_single_signal=True))
            for source in SOURCES:
                ui.set_link_source(source)
                self.assertIn('突破打单跳 买闲',ui.compact_source.get())
            ui.update(state(models=()))
            self.assertEqual(ui.compact_source.get(),'')

    def test_dynamic_panel_user_tier_click_chooses_source_and_updates_both_bases(self):
        with tempfile.TemporaryDirectory() as folder:
            ui=presenter(folder);ui.update(state())
            app=ui.app
            app.dynamic_mode_label=Var();app.sides={'current':{'interval':Var()}};app.reserve_text=Var()
            saved=[]
            owner=NS(app=app,dynamic=Var(),save_setting=lambda key,value:saved.append((key,value)))
            dynamic=DynamicPanel.__new__(DynamicPanel)
            dynamic.owner=owner;dynamic.app=app;dynamic.mode=Var('amount');dynamic.rate=Var(80);dynamic.amount=Var(2)
            dynamic.values={rate:Var() for rate in (90,80,70,60,50,40)}
            dynamic.amount_values=[Var() for _ in range(13)];dynamic.note=Var()
            rows=[dict(rate=rate,stake=str(200+i*20),boundary=0,remaining=10,status='进行中') for i,rate in enumerate((90,80,70,60,50,40))]
            data={'diff':-20,'count_dynamic':rows,'dynamic':[str(300+i*10) for i in range(13)],'reserve':{}}
            before=deepcopy(data);dynamic.data=data
            app.modification_ui=NS(dynamic_panel=dynamic)
            from edition import DIRECTION
            if DIRECTION=='B':
                # 241: 在资金动态／注码动态里选档只是查看，不改联动来源和下注金额
                before=app.bet.get(); dynamic.select_amount()
                self.assertEqual(ui.ratio_source,'average'); self.assertEqual(app.bet.get(),before)
                return
            dynamic.select_amount()
            self.assertEqual(ui.ratio_source,'amount')
            self.assertEqual(ui.source_basis(),'320')
            self.assertEqual(app.bet.get(),'190')
            dynamic.rate.set(40);dynamic.select_count()
            self.assertEqual(ui.ratio_source,'count')
            self.assertEqual(ui.source_basis(),'300')
            self.assertEqual(app.bet.get(),'180')
            self.assertEqual(load(folder),'count')
            self.assertEqual(data,before)
            self.assertTrue(saved)

    def test_reentrant_dynamic_quote_keeps_caption_and_input_equal(self):
        with tempfile.TemporaryDirectory() as folder:
            ui=presenter(folder);ui.ratio_source='amount'
            ui.app.bet.callback=lambda:ui.set_dynamic_sources({'amount':'400'})
            ui.update(state())
            self.assertEqual(ui.app.bet.get(),'240')
            self.assertIn('240',ui.compact_source.get())


class NativeSourceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import tkinter as tk
        from tkinter import ttk
        try:cls.root=tk.Tk()
        except tk.TclError as exc:
            if sys.platform=='win32':raise
            raise unittest.SkipTest('Native display unavailable: '+str(exc))
        cls.tk,cls.ttk=tk,ttk
    @classmethod
    def tearDownClass(cls):cls.root.destroy()

    def test_three_choices_one_box_and_six_vertical_ratios_with_hidden_live_updates(self):
        tk,ttk=self.tk,self.ttk
        with tempfile.TemporaryDirectory() as folder:
            app=NS(tk=tk,ttk=ttk,root=self.root,entry_switch_directory=folder,
                   controller=None,pattern_entry_ui=NS(values={},directory=folder),
                   bet=tk.StringVar(self.root),direction=tk.StringVar(self.root))
            core=ttk.Frame(self.root);ui=SixModelUI(app,core)
            ui.ratio_percent=60
            ui.update(state(),{'average':'100'})
            ui.set_dynamic_sources({'amount':'200','count':'300'})
            ui.settings();self.root.update()
            box=ui.ratio_panel.sources
            self.assertEqual(tuple(box.radios),SOURCES)
            self.assertEqual(len({w.master for w in box.radios.values()}),1)
            self.assertEqual(len({w.winfo_x() for w in box.radios.values()}),1)
            self.assertEqual([int(w.grid_info()['row']) for w in ui.ratio_panel.radios],list(range(2,8)))
            from edition import DIRECTION
            if DIRECTION=='B':
                # 241: 资金动态、注码动态变灰，只作观察
                self.assertTrue(box.radios['amount'].instate(['disabled']) and box.radios['count'].instate(['disabled']))
                before=app.bet.get(); box.radios['amount'].invoke()
                self.assertEqual(box.choice.get(),'average'); self.assertEqual(app.bet.get(),before)
                return
            box.radios['amount'].invoke()
            self.assertEqual(box.choice.get(),'amount')
            self.assertEqual(app.bet.get(),'120')
            self.assertEqual(ui.ratio_panel.quotes[60].get(),'120 元')
            ui.set_dynamic_sources({'amount':'250'})
            self.assertEqual(app.bet.get(),'150')
            box.radios['count'].invoke()
            self.assertEqual(app.bet.get(),'180')
            self.assertEqual(box.choice.get(),'count')
            callback=ui.settings_window.protocol('WM_DELETE_WINDOW');ui.settings_window.tk.call(callback)
            ui.set_dynamic_sources({'count':'400'})
            self.assertEqual(app.bet.get(),'240')
            self.assertIn('240',ui.compact_source.get())
            self.assertEqual(load(folder),'count')
            core.destroy()
