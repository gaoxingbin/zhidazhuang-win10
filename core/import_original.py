"""Controlled source import. Unknown revisions require a separate formula audit."""
from pathlib import Path
from decimal import Decimal
import hashlib,json,tempfile
from application_core import Ledger
from dynamic_controls import Controls
from ledger_engine import funds
from backup_core import integrity,publish_new
from xlsx_readonly import read_xlsx

KNOWN='b98a9aa70113e7c6001988cb0faa948cc13785f6d7f57ae247e5bd3acf98c9ea'

def plain(value):
    if isinstance(value,Decimal):
        v=int(value) if value==value.to_integral_value() else float(value)
        if Decimal(str(v))!=value:raise ValueError('源数值不能无损转为当前输入格式')
        return v
    return value

def import_source(source,destination):
    source,destination=Path(source).resolve(),Path(destination).resolve()
    raw=source.read_bytes();digest=hashlib.sha256(raw).hexdigest()
    if digest!=KNOWN:raise ValueError('此修订尚未进行公式核对，拒绝自动导入；原文件保持不变')
    if any(Path(str(destination)+s).exists() for s in ('','-wal','-shm','-journal')):
        raise ValueError('目标已有文件，拒绝覆盖')
    data=read_xlsx(source);sheet=data['Sheet1']
    value=lambda cell:sheet.get(cell,{}).get('value')
    initial=value('B2')
    if not isinstance(initial,Decimal):raise ValueError('最初本金不是数值')
    last=max((row for row in range(11,2511) if any(value(c+str(row)) not in (None,'') for c in 'ABCU')),default=10)
    destination.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as temporary:
        staging=Path(temporary)/'import.sqlite'
        ledger=Ledger(staging,initial=str(initial))
        try:
            controls=Controls(ledger)
            for side,col in [('current','K'),('history','M')]:
                for n in range(1,5):controls.set_tier(side,n,plain(value(col+str(n+1))))
            for row in range(11,last+1):
                event={k:plain(value(c+str(row))) for k,c in [('a','A'),('b','B'),('c','C'),('u','U')]}
                ledger.record(digest+':'+str(row),event,row=row)
            status=ledger.store.status();state=status['state']
            expected={'S':value('F2'),'J':value('F3'),'L':value('F6')}
            if state is None:raise ValueError('本开发导入器不处理空白源表')
            for key,v in expected.items():
                if Decimal(str(state[key]))!=v:raise ValueError('重算汇总不符：'+key)
            if Decimal(funds(state,initial))!=value('B3'):raise ValueError('资金核对不符')
            # The exact workbook contains all original sheets, formulas, caches,
            # charts, recorded inputs and historical sheets, recoverable as bytes.
            with ledger.store.db:
                ledger.store.db.execute('CREATE TABLE source_archives(sha256 TEXT PRIMARY KEY,name TEXT NOT NULL,workbook BLOB NOT NULL,metadata TEXT NOT NULL)')
                meta={'sheet_names':list(data),'last_input_row':last,'valid_count':state['S'],
                      'note':'旧结算缓存不作正式状态来源；原样文件完整留档，重新计算的历史可单独审查'}
                ledger.store.db.execute('INSERT INTO source_archives VALUES(?,?,?,?)',(digest,source.name,raw,json.dumps(meta,ensure_ascii=False)))
            result={'source_sha256':digest,'source_unchanged':source.read_bytes()==raw,
                    'valid_count':state['S'],'funds':funds(state,initial),'last_input_row':last,
                    'source_workbook_embedded':True,'status':'controlled_development_import'}
            if not result['source_unchanged']:raise ValueError('读取期间源文件发生变化')
        finally:ledger.close()
        integrity(staging)
        publish_new(staging,destination)
    return result
