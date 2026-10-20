"""User's 30000 + virtual100 + real100 contract, generated test data only."""
from pathlib import Path
import json,sys,tempfile
from decimal import Decimal
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'core'))
from app_controller import Controller
root=Path(tempfile.mkdtemp(prefix='zdb-three-assets-'));c=Controller(root)
try:
    c.set_initial(30000);c.append_virtual(100)
    # Banker net: 95.00 + ROUND(5.26*0.95,2)=100.00.
    c.record('B',100);c.record('B','5.26');s=c.snapshot()
    assert Decimal(s['funds'])==30100 and Decimal(s['virtual']['initial'])==30000
    assert Decimal(s['virtual']['assets'])==30000 and Decimal(s['virtual']['profit'])==0
    assert Decimal(s['state']['L'])==100
    report={'status':'passed','real_assets':s['funds'],'initial_assets':s['virtual']['initial'],'virtual_assets':s['virtual']['assets'],'real_profit':s['state']['L'],'virtual_target':s['virtual']['target'],'windows_verified':False}
    (ROOT/'delivery_reports').mkdir(exist_ok=True)
    (ROOT/'delivery_reports/三账户30000示例验证.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False))
finally:c.close(False)
