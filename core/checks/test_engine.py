from pathlib import Path
from decimal import Decimal
import json,tempfile
from ledger_engine import step,zero,FIELDS,funds
from application_core import Ledger
from backup_core import backup,restore

ROOT=Path(__file__).resolve().parent

def equal(actual,want):
    if actual==want:return True
    try:return abs(Decimal(str(actual))-Decimal(str(want)))<Decimal('.00001')
    except Exception:return False

def run():
    fixture=json.loads((ROOT/'reference_fixture.json').read_text(encoding='utf-8'))
    state=zero();checks=0
    first=[{'a':r[0],'b':r[1],'c':r[2],'u':r[20]} for r in fixture['archive']]
    with tempfile.TemporaryDirectory() as directory:
        path=Path(directory)/'simulation.sqlite';ledger=Ledger(path)
        for events,expected in [(first,fixture['firstLedger']),(fixture['next'],fixture['expectedSecond'])]:
            for index,(event,want) in enumerate(zip(events,expected),11):
                if index==11:state['AE']=0
                state,valid=step(state,event,index)
                actual=ledger.record(str(checks//len(FIELDS)),event)
                for col in FIELDS:
                    checks+=1
                    assert equal(state[col],want[col]),(index,col,state[col],want[col])
                    assert equal(actual[col],want[col]),('stored',index,col,actual[col],want[col])
        assert ledger.store.status()['count']==4818
        before=ledger.store.status()
        assert len(ledger.store.db.execute('SELECT * FROM batches').fetchall())==1
        ledger.close();ledger=Ledger(path)
        assert ledger.store.status()==before
        archive=Path(directory)/'backup.zip';backup(path,archive)
        recovered=Path(directory)/'recovered.sqlite';restore(archive,recovered)
        next_event={'a':'B','b':100,'u':10}
        wanted=ledger.record('next',next_event)
        recovered_ledger=Ledger(recovered)
        assert recovered_ledger.record('next',next_event)==wanted
        assert recovered_ledger.record('next',next_event)==wanted
        assert recovered_ledger.store.status()['count']==4819
        recovered_ledger.close();ledger.close()
    result={'status':'passed','input_rows':5000,'state_fields':checks,
            'integrated_stored_fields':checks,'ending_valid_count':4818,
            'tests':['原有5000行基准逐格核对','计算接入事务存储逐格核对','重开状态保留','备份恢复后下一口与原库一致','重试不重复记账'],
            'limitations':['未完成动态注码和预览界面','未做Windows或真实历史导入','AE为表格指针，换批重置但回合资金连续']}
    (ROOT/'测试结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))

if __name__=='__main__':run()
