"""B158 presentation priority, original road recognition and settlement intact."""
import unittest
from copy import deepcopy
from tempfile import TemporaryDirectory
from entry_ratio_154 import proposal, RATIOS
from entry_amounts_153 import defaults, display
from entry_switches_134 import defaults as switches
from test_entry_source_155 import presenter, state
from four_entry_120 import FourEntryTracker
from stock_kline_engine import StockKLine

class PatPriorityTests(unittest.TestCase):
    def test_manual_priority_for_all_ratios_and_other_simultaneous_signals(self):
        snapshot = state(graph_models=('拍拍连','单拍连'), models=('二加一','三珠路'),
                         casino_rolling_matches=(('B','PBP'),), breakthrough_signal=True)
        before = deepcopy(snapshot)
        manual = dict(defaults(), **{'拍拍连':'127.3','二加一':'1000'})
        for basis in ('100','2000','—'):
            for percent in (None,) + RATIOS:
                chosen = proposal(snapshot,{},'',switches(),{},'999',True,manual,basis,percent)
                self.assertEqual((chosen['name'],chosen['amount'],chosen['count']),('拍拍连','127.3',1))
                self.assertEqual(display(chosen),'拍拍连 127.3')
        self.assertEqual(snapshot,before)
        self.assertEqual(manual['拍拍连'],'127.3')
    def test_unset_and_disabled_and_recovery(self):
        with TemporaryDirectory() as folder:
            ui=presenter(folder)
            ui.entry_amounts['拍拍连']='127.3'
            overlap=state(graph_models=('拍拍连',))
            ui.update(overlap)
            self.assertEqual(ui.app.bet.get(),'127.3')
            self.assertEqual(ui.compact_source.get(),'拍拍连 127.3')
            for source in ('amount','count','average'):
                ui.set_link_source(source)
                self.assertEqual(ui.app.bet.get(),'127.3')
            ui.update(state())
            self.assertEqual(ui.app.bet.get(),'60')
            ui.entry_amounts['拍拍连']=''
            ui.update(overlap)
            self.assertEqual(ui.app.bet.get(),'60')
            ui.enabled['拍拍连']=False
            ui.update(overlap)
            self.assertEqual(ui.app.bet.get(),'60')
    def test_chart_replays_same_original_recognizer(self):
        road='PPBBBPBBPBPBBBPBBPPBPBPPBBBPBBPBPBBBPB'
        tracker=FourEntryTracker()
        chart=StockKLine()
        for symbol in road:
            snapshot=tracker.consume(symbol,0,bet_source='')
            chart.append(symbol)
            self.assertEqual(bool(chart.pat_markers[-1]),'拍拍连' in snapshot['graph_models'])
        self.assertTrue(any(chart.pat_markers))
        self.assertEqual(chart.count,len(road))

if __name__=='__main__':unittest.main()
