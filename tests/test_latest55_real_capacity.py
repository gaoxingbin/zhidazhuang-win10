"""Photo regression: 45000 budget, 6837 real loss, 6500 virtual, 88 downwind."""
from pathlib import Path
from decimal import Decimal as D
import sys,tempfile,time
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT),str(ROOT/'core')]
from available_stakes import available_stakes
from modification_one import Summary
from statistics_display import capacity_text
from desktop_app import Desktop
from edition import DIRECTION
import tkinter as tk

for side in ('B','P'):
    s=Summary(direction=side,reserve_budget=D(45000))
    s.virtual(D(6500))
    for amount in [D(75)]*87+[D(312)]:s.record('P' if side=='B' else 'B',-amount,auto_stages=False)
    r=s.view()['reserve']
    assert r['remaining']=='38163.00' and r['real_average']=='77.69' and r['capacity']==491
    before=dict(r);s.virtual(1000);assert s.view()['reserve']==before
    assert s.money_max_capacity_details['basis']=='real_average'
    assert '真实平均输' in capacity_text(s.money_max_capacity,s.money_max_capacity_details)
assert available_stakes('11','-1',-3)['capacity']==30

with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
    root=tk.Tk();app=Desktop(root,Path(td)/'data')
    def settle():
        deadline=time.monotonic()+90
        while app.busy or app.controller is None or not hasattr(app,'view'):
            root.update();time.sleep(.02);assert time.monotonic()<deadline
        for _ in range(10):root.update();time.sleep(.02)
    try:
        settle()
        def seed():
            c=app.controller;c.modification.set_reserve_budget('45000');c.append_virtual('5400')
            for stake in ['75']*87+['312']:c.record('P' if DIRECTION=='B' else 'B',stake)
            return c.snapshot()
        app.submit(seed,app.render,'测试真实余额');settle()
        assert D(app.view['virtual']['combined_added'])==6500
        assert app.reserve_text.get()=='491注'
        app.modification_ui.toggle_reserve();root.update()
        assert app.modification_ui.reserve_remaining.get()=='38163'
        assert app.modification_ui.reserve_average.get()=='78'
        for choice in ('amount:80:0','amount:80:12',*(f'count:{rate}:0' for rate in (90,80,70,60,50,40))):
            def change(choice=choice):app.controller.modification.set('dynamic.choice',choice);return app.controller.snapshot()
            app.submit(change,app.render,'测试档位独立');settle()
            from core.count_dynamic import RATES
            panel=app.modification_ui.dynamic_panel
            expected=RATES.index(int(choice.split(':')[1])) if choice.startswith('count:') else int(choice.split(':')[2])
            assert panel.selected['start']==expected
            assert panel.selected['visible'][0]==panel.selected['stake']
            assert app.sides['current']['interval'].get()==app.modification_ui.dynamic.get()
            assert app.reserve_text.get()=='491注'
            assert app.modification_ui.reserve_remaining.get()=='38163'
        def add():app.controller.append_virtual('1000');return app.controller.snapshot()
        app.submit(add,app.render,'测试虚拟独立');settle()
        assert app.reserve_text.get()=='491注' and app.modification_ui.reserve_remaining.get()=='38163'
        print('LATEST55_REAL_ASSET_CAPACITY_491_UI_AND_FORMULA_PASSED',DIRECTION)
    finally:
        settle();app.close()
        deadline=time.monotonic()+60
        while not getattr(app,'ui_closed',False) and time.monotonic()<deadline:root.update();time.sleep(.02)
        if app.controller:app.controller.workspace.audit.close()

