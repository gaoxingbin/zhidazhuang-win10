"""Selected tier starts the dashboard's forward three-slot window."""
from pathlib import Path
from types import SimpleNamespace
from decimal import Decimal as D
import sys
import tkinter as tk

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'core')]
from core.count_dynamic import RATES, boundary, quotes, selected_view
from count_dynamic_ui import DynamicPanel
from display_rounding import whole

interp = tk.Tcl()
def var(value=''):
    return tk.StringVar(master=interp, value=value)

edges = {r: boundary(88, r) for r in RATES}
rows = quotes(88, '13337', edges, 'B')
assert [whole(r['stake']) for r in rows] == ['178', '201', '226', '265', '319', '401']
amounts = list(range(197, 210))
owner = SimpleNamespace(app=SimpleNamespace(
    dynamic_mode_label=var(), sides={'current': {'interval': var()}}, reserve_text=var()),
    dynamic=var())
panel = object.__new__(DynamicPanel)
panel.owner, panel.app = owner, owner.app
panel.mode, panel.rate, panel.amount = var('count'), var('80'), var('0')
# Production uses IntVar for these two selections.
panel.rate = tk.IntVar(master=interp, value=80)
panel.amount = tk.IntVar(master=interp, value=0)
panel.values = {r: var() for r in RATES}
panel.amount_values = [var() for _ in amounts]
panel.note = var()
current = dict(diff=-88, count_dynamic=rows, dynamic=amounts,
               reserve={'remaining': '38163', 'capacity': 491})

for direction in ('B', 'P'):
    direction_rows = quotes(88, '13337', edges, direction)
    for index, rate in enumerate(RATES):
        result = selected_view(direction_rows, amounts, f'count:{rate}:0', '38163')
        expected = ([r['stake'] for r in direction_rows[index:index+3]] + [None]*3)[:3]
        assert result['visible'] == expected
        assert result['start'] == index
        assert result['stake'] == direction_rows[index]['stake']
        assert result['visible'][0] == result['stake']
        assert result['capacity'] == int(D('38163') // D(result['stake']))

for index, rate in enumerate(RATES):
    panel.mode.set('count'); panel.rate.set(rate)
    panel.refresh(current)
    expected = ([r['stake'] for r in rows[index:index+3]] + [None]*3)[:3]
    text = ' / '.join(whole(x) if x is not None else '—' for x in expected)
    assert owner.app.sides['current']['interval'].get() == text
    assert owner.dynamic.get() == text
    assert panel.selected['stake'] == rows[index]['stake']
    assert panel.values[rate].get() == whole(rows[index]['stake'])
    assert owner.app.reserve_text.get() == '491注'

for index in range(13):
    panel.mode.set('amount'); panel.amount.set(index)
    panel.refresh(current)
    expected = ([str(x) for x in amounts[index:index+3]] + [None]*3)[:3]
    assert panel.selected['visible'] == expected
    assert panel.selected['stake'] == str(amounts[index])
    assert owner.dynamic.get().split(' / ')[0] == str(amounts[index])
    assert owner.app.reserve_text.get() == '491注'

print('LATEST56_FORWARD_TIERS_ALL_SIX_AND_THIRTEEN_UI_LINKAGE_PASSED')
