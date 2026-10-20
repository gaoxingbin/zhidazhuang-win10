from pathlib import Path
import tempfile,json
from application_core import Ledger

def run():
    with tempfile.TemporaryDirectory() as temporary:
        root=Path(temporary)
        for name,raw in [('empty.sqlite',b''),('invalid.sqlite',b'not sqlite')]:
            p=root/name;p.write_bytes(raw)
            try:Ledger(p)
            except ValueError:pass
            else:raise AssertionError('corrupt source accepted')
            assert p.read_bytes()==raw
        p=root/'normal.sqlite';ledger=Ledger(p);ledger.record('one',{'a':'B','b':100});ledger.close()
        ledger=Ledger(p);assert ledger.store.status()['count']==1;ledger.close()
    result={'status':'passed','tests':['已有空库拒绝重新初始化','损坏文件在业务写入前拒绝','拒绝后源字节不变','正常库可重开续接'],
            'limits':['完整性检查不阻止外部程序随后改写文件','不代表硬断电测试通过']}
    Path(__file__).with_name('损坏库启动拦截测试.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))

if __name__=='__main__':run()
