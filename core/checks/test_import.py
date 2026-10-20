from pathlib import Path
from decimal import Decimal
import tempfile,hashlib,json,sqlite3
from import_original import import_source,KNOWN
from backup_core import backup,restore
from application_core import Ledger
from dynamic_controls import Controls

def run(source):
    source=Path(source);raw=source.read_bytes()
    with tempfile.TemporaryDirectory() as temporary:
        root=Path(temporary);database=root/'导入.sqlite'
        result=import_source(source,database)
        assert result['valid_count']==18 and Decimal(result['funds'])==2214
        with sqlite3.connect(database) as db:
            stored=db.execute('SELECT workbook FROM source_archives').fetchone()[0]
            assert stored==raw and hashlib.sha256(stored).hexdigest()==KNOWN
            assert db.execute('SELECT COUNT(*) FROM events WHERE valid=1').fetchone()[0]==18
        try:import_source(source,database)
        except ValueError:pass
        else:raise AssertionError('overwritten')
        modified=root/'未核对修订.xlsx';modified.write_bytes(raw+b'unknown')
        try:import_source(modified,root/'不应生成.sqlite')
        except ValueError:pass
        else:raise AssertionError('unknown accepted')
        assert not (root/'不应生成.sqlite').exists()
        archive=root/'备份.zip';backup(database,archive);restore(archive,root/'恢复.sqlite')
        ledger=Ledger(root/'恢复.sqlite',initial='2000')
        control=Controls(ledger)
        assert control.tiers('current')==['30','100','200','300']
        assert control.tiers('history')==['30','100','200','300']
        assert ledger.store.status()['count']==18
        after=ledger.record('模拟新增第19口',{'a':'B','b':100})
        assert after['S']==19
        ledger.close()
        assert source.read_bytes()==raw
    output={'status':'passed','import_result':result,
            'tests':['已核对原表18口及资金一致','原xlsx完整字节嵌入历史档案','拒绝覆盖已有库','拒绝未核对修订且不生成目标','备份恢复保留注码配置和历史','恢复后可追加第19口','原文件未改变'],
            'limits':['仅允许已核对的原始修订','真实满2500口副本未提供，届时需核对并加入支持','非正式上线导入流程']}
    Path(__file__).with_name('测试结果.json').write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(output,ensure_ascii=False))

if __name__=='__main__':
    import sys
    run(sys.argv[1])
