"""Regression tests for B156's live quote ordering and three source selection."""
import unittest
from unittest.mock import Mock
from types import SimpleNamespace as NS
from copy import deepcopy
from tempfile import TemporaryDirectory
from test_entry_source_155 import presenter, state, Var
from count_dynamic_ui import DynamicPanel
from modification_ui import ModificationUI
from entry_ratio_154 import RATIOS, proposal
from entry_switches_134 import defaults as switches
from entry_amounts_153 import defaults
from casino_road_141 import PATTERNS

class RefreshTests(unittest.TestCase):
    def test_source_picker_updates_dynamic_without_second_source_save(self):
        with TemporaryDirectory() as folder:
            ui=presenter(folder)
            ui.update(state())
            dynamic=NS(mode=Var('count'),select=Mock())
            ui.app.modification_ui=NS(dynamic_panel=dynamic)
            from edition import DIRECTION
            if DIRECTION=='B':
                self.assertFalse(ui.set_link_source('amount'))   # 241: 只作观察
                dynamic.select.assert_not_called()
            else:
                self.assertTrue(ui.set_link_source('amount'))
                dynamic.select.assert_called_once_with(sync_link=False)
                self.assertEqual(ui.app.bet.get(),'180')

    def test_dynamic_selection_updates_source_before_persist_and_does_not_echo(self):
        events=[]
        panel=DynamicPanel.__new__(DynamicPanel)
        panel.mode=Var('amount');panel.rate=Var(80);panel.amount=Var(2)
        panel.data={'current':True}
        panel.refresh=lambda data:events.append('refresh')
        panel.owner=NS(live=lambda:events.append('live'),
                       save_setting=lambda key,value:events.append(('save',value)))
        panel.app=NS(six_model_ui=NS(set_link_source=lambda mode,**kw:events.append(('source',mode))))
        panel.select()
        self.assertEqual(events,['refresh','live',('source','amount'),('save','amount:80:2')])
        events.clear()
        panel.select(sync_link=False)
        self.assertEqual(events,['refresh','live',('save','amount:80:2')])

    def test_render_does_not_replace_live_preview_with_raw_snapshot(self):
        events=[]
        ui=ModificationUI.__new__(ModificationUI)
        ui.app=NS(root=NS(focus_get=lambda:None),expected_profit_entry=object(),
                  sides={side:{'average':Var(),'interval':Var()} for side in ('current','history')})
        ui.refresh_reserve=Mock();ui.goal=Var();ui.clock_rate=Var()
        ui.discipline_open=True
        ui.dynamic_panel=NS(render=lambda data:events.append('snapshot'),
                            refresh=lambda *args:events.append('stale overwrite'))
        ui.live=lambda:events.append('live')
        ui.clock_live=Mock();ui.old_clock=NS(winfo_children=lambda:[])
        ui.all25=NS(render=Mock());ui.average_window=None;ui.details=None;ui.recovery_window=None
        current={'average':'100','dynamic':['130','140','150']}
        data={'settings':{'current.goal':'1000','clock.rate':'1'},'current':current,
              'history':deepcopy(current),'clock':[]}
        ui.render(data)
        self.assertEqual(events,['snapshot','live'])

    def test_all_eighteen_patterns_use_each_source_and_existing_ratios(self):
        states=[state(models=(name,)) for name in ('三珠路','单跳','打不同','二加一')]
        states += [state(models=(),graph_models=(name,)) for name in ('拍拍连','单拍连','闲转庄')]
        states += [state(models=(),full_board_pattern='PPB')]
        states += [state(models=(),casino_rolling_matches=((side,p),))
                   for side,patterns in PATTERNS.items() for p in patterns]
        self.assertEqual(len(states),18)
        for snapshot in states:
            before=deepcopy(snapshot)
            for basis in ('100','200','300'):
                for percent in RATIOS:
                    picked=proposal(snapshot,{},'',switches(),{},'',True,defaults(),basis,percent)
                    expected = str(int(basis)*percent//100)
                    self.assertEqual(picked['amount'],expected)
            self.assertEqual(snapshot,before)

if __name__=='__main__':unittest.main()
