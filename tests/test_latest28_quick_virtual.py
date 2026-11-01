"""Latest right-panel shortcut: all amounts come from existing virtual ledger."""
from decimal import Decimal as D
from pathlib import Path
import tempfile,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'core')]
from desktop_app import boot,quick_virtual_preview
example={'auto_added':'1100','manual_added':'3200','combined_added':'4300'}
for direction in ('B','P'):
    x=quick_virtual_preview(example,'100')
    assert x['automatic']==D(1100)
    assert x['manual']==D(3200)
    assert x['combined']==D(4300)
    assert x['manual_after']==D(3300)
    assert x['combined_after']==D(4400)
    assert example['manual_added']=='3200' and example['combined_added']=='4300'
    x=quick_virtual_preview(example,'0.01')
    assert x['combined_after']==D('4300.01')
    for invalid in ('0','-5','5.123','nan','inf','hello',''):
        try:quick_virtual_preview(example,invalid)
        except ValueError:pass
        else:raise AssertionError('Must reject '+repr(invalid))
    with tempfile.TemporaryDirectory(prefix='81858-quickvirtual-') as directory:
        controller=boot(directory)
        try:
            initial=controller.snapshot()
            controller.append_virtual('100')
            first=controller.snapshot()
            assert first['state']==initial['state']
            assert first['funds']==initial['funds']
            assert D(first['virtual']['manual_added'])==D(initial['virtual']['manual_added'])+100
            assert D(first['virtual']['auto_added'])==D(initial['virtual']['auto_added'])
            assert D(first['virtual']['combined_added'])==D(initial['virtual']['combined_added'])+100
            assert D(first['virtual']['combined_profit'])==D(initial['virtual']['combined_profit'])-100
            controller.append_virtual('25.50')
            second=controller.snapshot()
            assert D(second['virtual']['manual_added'])==D(first['virtual']['manual_added'])+D('25.50')
            assert D(second['virtual']['combined_added'])==D(first['virtual']['combined_added'])+D('25.50')
            assert second['funds']==initial['funds']
            assert second['state']==initial['state']
            controller.close(False)
            controller.workspace.audit.close()
            controller=boot(directory)
            restored=controller.snapshot()
            assert restored['funds']==initial['funds'] and restored['state']==initial['state']
            assert D(restored['virtual']['manual_added'])==D(second['virtual']['manual_added'])
            assert controller.self_check(True)['status']=='passed'
        finally:
            if not controller.closed:controller.close(False)
            controller.workspace.audit.close()
print('LATEST28_QUICK_VIRTUAL_BOTH_VERSIONS_PASSED')
