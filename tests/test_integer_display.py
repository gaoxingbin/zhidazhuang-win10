"""Display must round, but all authoritative cent amounts and stake inputs stay exact."""
from decimal import Decimal
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from display_rounding import whole, whole_text

for original,shown in [('92.3','92'),('92.5','93'),('92.499','92'),('92.50','93'),('-92.3','-92'),('-92.5','-93'),('0.1','0'),('0.50','1'),('-0.49','0'),('1000.01','1000'),('1000.99','1001')]:
    assert whole(original)==shown,(original,whole(original),shown)
assert whole('—')=='—'
assert whole('非数字')=='非数字'
assert whole_text('净额92.50元，平均-2.50元，×1.3系数，0.95倍抽水，0.1记录')=='净额93元，平均-3元，×1.3系数，0.95倍抽水，0.1记录'
# Display-only formatting: the original record remains 0.1 and commission remains precise.
stake=Decimal('0.1');net=stake*Decimal('.95')
assert whole(stake)=='0' and stake==Decimal('0.1') and net==Decimal('0.095')
print('PASS: integer display with preserved cent-precision data')
