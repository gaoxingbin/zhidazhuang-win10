from pathlib import Path
from contextlib import nullcontext
from unittest.mock import patch
import json,sqlite3,sys,tempfile,shutil,traceback
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'core'))
from app_controller import Controller
from ledger_engine import step,zero
from backup_core import restore
from health_check import check_database

passed=[]
def report_error(kind,value,tb):
    (ROOT/'录入控制测试异常.json').write_text(json.dumps({'status':'failed','error':str(value),'traceback':''.join(traceback.format_exception(kind,value,tb)),'passed_before_failure':passed,'test_directory':globals().get('directory')},ensure_ascii=False,indent=2),encoding='utf-8')
    sys.__excepthook__(kind,value,tb)
sys.excepthook=report_error
with nullcontext(tempfile.mkdtemp(prefix='zdb-controller-test-')) as directory:
    controller=Controller(directory);controller.set_initial('2500')
    db=controller.ledger.store.db;state=zero()
    # Fixture setup only: UI ingestion is exercised explicitly around the boundary.
    with db:
        for number in range(1,2498):
            event={'a':'B','b':100};state,valid=step(state,event,number+10,'2500');state['_input_row']=number+10
            db.execute('INSERT INTO events VALUES(?,?,?,?,?,?)',(number,'fixture-'+str(number),json.dumps(event,sort_keys=True),json.dumps(state,sort_keys=True),number,1))
    controller.record('P','100');controller.record('T');controller.record('B','100')
    assert controller.snapshot()['state']['S']==2499
    controller.record('P','100')
    assert controller.snapshot()['backup']['status']=='saved'
    before_round=controller.snapshot()['state']['R']
    controller.record('B','100')
    assert controller.snapshot()['state']['S']==2501 and controller.snapshot()['state']['R']==before_round
    assert controller.snapshot()['state']['_input_row']==11
    passed.append('2498至2501边界、和局不计口、换批不归零')
    controller.record('P','50',manual=True)
    assert controller.snapshot()['state']['R']==before_round+1
    assert controller.round_rows()[0]['Y']=='手动提前结算'
    controller.record(None,cash='100')
    assert controller.snapshot()['funds']=='239755.00'
    passed.append('手动重开回合、现金存入与独立资金算术核对')
    controller.set_tiers(['45','110','220','330'],['77','150','400','900'])
    previous=controller.snapshot()['state'].copy();controller.save_preview('1000000','庄')
    assert controller.snapshot()['state']==previous and controller.controls.tiers('history')[0]=='77'
    assert controller.controls.tiers('current')[0]=='45'
    passed.append('左右注码独立与超区间预览不记账')
    rows=controller.batch_rows(2)['rows'];assert [r['count'] for r in rows]==[2501,2502]
    graph=controller.chart('history_profit',2498,2502,500);assert len(graph)==5
    passed.append('跨批历史查询与有效点曲线不漏画')
    for series in ('current_diff','history_diff','round_profit','history_profit','manual_diff','settled_profit','settled_funds','funds'):
        controller.chart(series)
    passed.append('八类曲线数据服务可查询')
    report=controller.self_check(True);assert report['status']=='passed'
    passed.append('逐口资金、历史统计与批次全量自检')
    backup=controller.backup_now();assert backup['verification']['status']=='passed'
    for kind in ('history','rounds','cash'):controller.export(Path(directory)/(kind+'.csv'),kind)
    passed.append('已验证完整备份与三类历史导出')
    original=controller.ledger.store.audit.record
    def fail_after_commit(event,*args,**kwargs):
        if event=='transaction_committed':raise OSError('injected audit failure after commit')
        return original(event,*args,**kwargs)
    count=controller.snapshot()['state']['S']
    with patch.object(controller.ledger.store.audit,'record',side_effect=fail_after_commit):
        result=controller.record('B','10',request_id='known-request')
    assert result['backup_blocked'] and result['state']['S']==count+1
    controller.retry_backup()
    controller.record('B','10',request_id='known-request')
    assert controller.snapshot()['state']['S']==count+1
    passed.append('提交后审计失败自动核对、停止录入及同编号重试不重复记账')
    controller.close(False)
    reopened=Controller(directory);assert reopened.controls.tiers('current')[0]=='45' and reopened.controls.tiers('history')[0]=='77';reopened.close(False)
    passed.append('重启保留个人独立注码')
    for journal in Path(directory).rglob('*.jsonl'):
        destination=ROOT/'controller_test_audit'/journal.relative_to(directory);destination.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(journal,destination)
(ROOT/'录入控制与自动检查测试.json').write_text(json.dumps({'status':'passed','tests':passed,'limits':['Tk窗口尚未显示测试','夹具前2497条为一次性直接建库，不冒充逐口录入压力测试']},ensure_ascii=False,indent=2),encoding='utf-8')
print('controller tests passed',len(passed))
