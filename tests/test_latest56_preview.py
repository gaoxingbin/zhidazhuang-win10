"""Preview amounts and averages must use one basis, even after round resets.

Run the production live-calculation method with Tcl variables; no display or
ledger writes are needed. The deliberately different real/target subtotal
reproduces the photographed -8541/-9321 bug.
"""
from pathlib import Path
from types import SimpleNamespace
from decimal import Decimal as D
from copy import deepcopy
import sys
import tkinter as tk

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'core')]
from modification_ui import ModificationUI
from core.modification_one import integer
from display_rounding import whole
from edition import DIRECTION

interp = tk.Tcl()
def var(value=''):
    return tk.StringVar(master=interp, value=value)
def pair():
    return {kind: var() for kind in ('win', 'loss')}

app = SimpleNamespace(
    bet=var('400'), sides={'current': {'average': var(), 'interval': var()}},
    preview_totals=pair(), preview_averages=pair(),
    history_totals=pair(), history_averages=pair())
ui = object.__new__(ModificationUI)
ui.app = app
ui.goal = var('1000')
ui.dynamic = var()
row = dict(diff=-88, real='-2421', real_for_average='-6837',
           target='6500', auto_target='1100', manual_target='5400',
           reached=[5, 10, 15, 20], b9={'enabled': False})
ui.data = dict(current=deepcopy(row), history=deepcopy(row),
               settings={'current.goal': '1000', 'history.goal': '1000'})

def check(win_total, loss_total, win_diff, loss_diff):
    before = deepcopy(ui.data)
    ui.live()
    assert ui.data == before, 'A hypothetical preview must not alter projection data'
    for totals, averages in ((app.preview_totals, app.preview_averages),
                             (app.history_totals, app.history_averages)):
        for kind, total, diff in (('win', D(win_total), win_diff),
                                  ('loss', D(loss_total), loss_diff)):
            assert totals[kind].get() == whole(total), (kind, totals[kind].get(), total)
            expected = str(integer(-total / D(-diff))) if diff < 0 and total < 0 else '—'
            assert averages[kind].get() == expected, (kind, averages[kind].get(), expected)

check('-12957' if DIRECTION == 'B' else '-12937', '-13737', -87, -89)
assert app.preview_averages['win'].get() == '149'
assert app.preview_averages['loss'].get() == '154'
# Changing the next stake must immediately refresh both amounts and averages.
app.bet.set('200')
check('-13147' if DIRECTION == 'B' else '-13137', '-13537', -87, -89)
# Manual addition edits affect both columns by the same amount.
for side in ('current', 'history'):
    ui.data[side]['manual_target'] = '5500'
check('-13247' if DIRECTION == 'B' else '-13237', '-13637', -87, -89)
# Newly crossed automatic nodes are included, using the existing preview rules.
for side in ('current', 'history'):
    ui.data[side].update(diff=-19, real_for_average='-500', manual_target='0',
                         auto_target='100', reached=[5, 10, 15])
app.bet.set('400')
check('-220' if DIRECTION == 'B' else '-200', '-2000', -18, -20)
# A win that removes the final downwind hand has no average denominator.
for side in ('current', 'history'):
    ui.data[side].update(diff=-1, real_for_average='-500', auto_target='0', reached=[])
check('-120' if DIRECTION == 'B' else '-100', '-900', 0, -2)
print('LATEST56_PREVIEW_AMOUNT_AND_AVERAGE_SAME_BASIS_PASSED', DIRECTION)
