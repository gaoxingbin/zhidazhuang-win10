"""Latest Excel formula contracts on fresh profiles; no workbook rows imported."""
from pathlib import Path
from decimal import Decimal
import hashlib,json,shutil,sqlite3,sys,tempfile
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'core'))
(ROOT/'delivery_reports').mkdir(exist_ok=True)
from application_core import Ledger
from app_controller import Controller
from ledger_engine import step,zero
from virtual_accounts import enable
from upgrade_core import Workspace,logical_fingerprint
from backup_core import file_sha256
base=Path(tempfile.mkdtemp(prefix='zdb-virtual-tests-'));checks=[]
def passed(name,condition):
    if not condition:raise AssertionError(name)
    checks.append(name)
def real_signature(c):
    s=c.snapshot();return (s['funds'],s['state']['L'],s['state']['K'],s['state']['S'],{k:c.chart(k) for k in ('funds','history_profit','settled_funds','history_diff')})
report={'status':'running','windows_verified':False,'full_3m_migration_verified':False,'directory':str(base),'checks':checks}
try:
    c=Controller(base/'personal');passed('空库不导入Excel18条记录',c.snapshot()['state']['S']==0)
    c.record('P',410);c.append_virtual(220,'one')
    v=c.snapshot();passed('真实亏410追加220后做盘亏630',Decimal(v['virtual']['profit'])==-630 and Decimal(v['funds'])==1590 and Decimal(v['virtual']['assets'])==1370)
    passed('做盘平均差口和动态下限联动',Decimal(v['display']['current']['average'])==-630 and Decimal(v['display']['current']['lower'])==945)
    signature=real_signature(c);c.append_virtual(30,'two');c.append_virtual(40,'three');c.append_virtual(40,'three')
    passed('逐笔累计和提交幂等不重复',Decimal(c.snapshot()['virtual']['target'])==290 and len(c.virtual.rows())==3)
    passed('追加不改变真实口数资金历史和曲线',real_signature(c)==signature)
    before=c.snapshot();c.set_tiers([45,100,400,500],[77,120,600,900]);after=c.snapshot()
    passed('左右注码独立且实时重算',after['tiers']['current'][0]=='45' and after['tiers']['history'][0]=='77' and Decimal(after['display']['current']['upper'])==340 and Decimal(after['display']['history']['upper'])==510)
    c.close(False);c=Controller(base/'personal')
    passed('关闭重开保留虚拟流水和独立设置',Decimal(c.snapshot()['virtual']['target'])==290 and len(c.virtual.rows())==3 and c.snapshot()['tiers']['history'][0]=='77')
    signature=real_signature(c);c.reset_virtual()
    passed('只重做盘保留真实资产庄闲差及历史',real_signature(c)==signature and Decimal(c.snapshot()['virtual']['profit'])==0 and Decimal(c.snapshot()['virtual']['target'])==0)
    c.append_virtual(12);count=c.snapshot()['state']['S'];fund=c.snapshot()['funds'];c.record('P','')
    passed('空金额P计口不变资金',c.snapshot()['state']['S']==count+1 and c.snapshot()['funds']==fund)
    c.record('B',0);passed('零金额B计口',c.snapshot()['state']['S']==count+2)
    c.record('T');passed('和局不计口',c.snapshot()['state']['S']==count+2)
    old=Decimal(c.snapshot()['funds']);c.set_initial(2500)
    passed('有历史也可调初始资产且等额改变真实资金',Decimal(c.snapshot()['funds'])==old+500 and Decimal(c.snapshot()['state']['L'])==-410)
    archive=c.backup_now();passed('虚拟表随备份全量核对',archive['verification']['status']=='passed')
    expected=c.snapshot()['virtual'];c.close(False)
    c.workspace.restore_backup(archive['path']);c=Controller(base/'personal')
    passed('恢复保留真实与虚拟双账',c.snapshot()['virtual']==expected)
    passed('新库健康核对',c.self_check(True)['status']=='passed')
    c.close(False)
    c=Controller(base/'auto');c.record('P',100);c.append_virtual(60);c.record('B',100)
    passed('庄闲归零后新虚拟回合从头且保留真实亏5',Decimal(c.snapshot()['virtual']['target'])==0 and Decimal(c.snapshot()['funds'])==1995 and len(c.virtual.rows())==1)
    c.set_initial(2300)
    import csv
    c.export(base/'rounds-initial.csv','rounds')
    exported=list(csv.reader((base/'rounds-initial.csv').open(encoding='utf-8-sig')))
    passed('初始资产调整后结算图表查询和导出一致',Decimal(c.round_rows()[0]['AC'])==2295 and Decimal(exported[1][5])==2295 and Decimal(c.chart('settled_funds')[-1][1])==2295)
    c.record('P',0);c.append_virtual(20);c.record('P',0,manual=True)
    passed('手动真实回合不带过虚拟目标且保留历史差',Decimal(c.snapshot()['virtual']['target'])==0 and c.snapshot()['state']['K']==-2 and c.snapshot()['state']['S']==4)
    c.close(False)
    legacy=base/'legacy';legacy.mkdir();ledger=Ledger(legacy/'records.sqlite');ledger.record('old-valid',{'a':'B','b':100});ledger.record('old-blank',{'a':'P','b':None});ledger.close()
    oldfile=legacy/'records.sqlite';oldhash=file_sha256(oldfile)
    oldhistory=logical_fingerprint(oldfile)['events'];c=Controller(legacy)
    passed('旧库留存且新库迁移不改变旧事件',file_sha256(oldfile)==oldhash and logical_fingerprint(c.ledger.path)['events']==oldhistory and c.ledger.path!=oldfile)
    c.record('P',None);passed('新旧规则混合不把旧空注重计',c.snapshot()['state']['S']==2 and c.self_check(True)['status']=='passed')
    c.close(False)
    for phase in ('after_backup','after_migration','after_activation'):
        workspace=Workspace(base/('fail-'+phase));original=workspace.active_path();digest=file_sha256(original)
        def hook(p):
            if p==phase:raise OSError('injected '+p)
        try:enable(workspace,hook)
        except OSError:pass
        else:raise AssertionError('fault ignored')
        passed('功能迁移失败安全回退_'+phase,workspace.active_path()==original and file_sha256(original)==digest)
        workspace.audit.close()
    c=Controller(base/'boundary')
    for n in range(2501):
        if n==2499:c.append_virtual(55)
        c.record('B','' if n%2 else 1)
    v=c.snapshot();passed('2500到2501零元计口跨批接续虚拟目标',v['state']['S']==2501 and v['state']['R']==1 and Decimal(v['virtual']['target'])==55 and len(c.batch_rows(2)['rows'])==1)
    passed('跨批全量资金和状态检查',c.self_check(True)['status']=='passed')
    c.close(False)
    c=Controller(base/'boundary-settlement')
    for n in range(2500):c.record('B' if n%2==0 else 'P',0)
    c.append_virtual(25);c.retry_backup()
    passed('批末归零再追加与重试备份不发生同名冲突',c.snapshot()['backup']['status']=='saved' and not c.snapshot()['backup_blocked'])
    c.close(False)
    report.update(status='passed')
except BaseException as error:report.update(status='failed',error=repr(error));raise
finally:
    report['tested_source_sha256']={str(p.relative_to(ROOT)):file_sha256(p) for p in list((ROOT/'core').glob('*.py'))+[ROOT/'desktop_app.py']}
    (ROOT/'delivery_reports/最新主版本接入测试.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print('latest workbook integration passed',len(checks))
