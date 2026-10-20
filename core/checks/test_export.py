from pathlib import Path
from decimal import Decimal
import csv,hashlib,json,tempfile,sqlite3
from application_core import Ledger
from history_export import export_history,export_rounds,export_cash_events,recover_source

def run():
    with tempfile.TemporaryDirectory() as temporary:
        root=Path(temporary);database=root/'模拟.sqlite';ledger=Ledger(database)
        for n in range(1,5002):ledger.record(str(n),{'a':'B' if n%2 else 'P','b':100,'u':100 if n==2501 else None})
        ledger.record('cash-only',{'u':-50})
        assert export_history(database,root/'全部.csv')==5001
        assert export_history(database,root/'边界.csv',2498,2502)==5
        with (root/'边界.csv').open(encoding='utf-8-sig',newline='') as f:
            rows=list(csv.DictReader(f));assert [int(r['全局有效口数']) for r in rows]==list(range(2498,2503))
        assert export_rounds(database,root/'回合.csv')==2500
        with (root/'回合.csv').open(encoding='utf-8-sig',newline='') as f:
            assert sum(Decimal(r['回合盈亏']) for r in csv.DictReader(f))==-12500
        assert export_cash_events(database,root/'资金.csv')==2
        try:export_history(database,root/'全部.csv')
        except FileExistsError:pass
        else:raise AssertionError('overwritten export')
        raw=b'exact-source-snapshot';sha=hashlib.sha256(raw).hexdigest()
        with ledger.store.db:
            ledger.store.db.execute('CREATE TABLE source_archives(sha256 TEXT PRIMARY KEY,workbook BLOB)')
            ledger.store.db.execute('INSERT INTO source_archives VALUES(?,?)',(sha,raw))
        recover_source(database,sha,root/'原样恢复.bin');assert (root/'原样恢复.bin').read_bytes()==raw
        assert ledger.store.status()['count']==5001
        ledger.close()
    result={'status':'passed','tests':['5001有效口完整导出','2498至2502跨批查询导出','2500已结束回合导出盈亏一致','独立资金事件不遗漏','拒绝覆盖导出文件','原样档案校验后恢复','只读导出不改变有效口数'],
            'limits':['模拟数据库测试','界面尚未接入','原样文件测试使用模拟字节，真实xlsx留档恢复另在导入阶段验证']}
    Path(__file__).with_name('测试结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))

if __name__=='__main__':run()
