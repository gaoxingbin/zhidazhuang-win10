"""Self-contained checks embedded in the packaged app, not in user data."""
from pathlib import Path
import hashlib,json,os,platform,sys,tempfile,time
from app_controller import Controller
from upgrade_core import Workspace
from backup_core import file_sha256,restore
from health_check import check_database

def write_report(path,result):
    path=Path(path).resolve();path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x',encoding='utf-8') as handle:
        json.dump(result,handle,ensure_ascii=False,indent=2);handle.flush();os.fsync(handle.fileno())

def environment():
    edition=platform.win32_edition() if sys.platform=='win32' else ''
    return {'platform':sys.platform,'os_version':platform.version(),'os_release':platform.release(),'edition':edition,
            'frozen':bool(getattr(sys,'frozen',False)),'architecture':platform.machine(),
            'windows10_client':sys.platform=='win32' and platform.release()=='10' and bool(edition) and 'server' not in edition.lower()}

def profile_check(directory=None):
    workspace=Workspace(directory);workspace.upgrade_to_current();controller=Controller(workspace.root)
    try:
        snapshot=controller.snapshot()
        return {'status':'passed','environment':environment(),'profile':str(workspace.root),'database':str(controller.ledger.path),
                'backup_directory':str(controller.auto.directory),'count':snapshot['state']['S'],'funds':snapshot['funds'],'limit':snapshot['record_limit']}
    finally:controller.close(False)

def database_check(path):
    path=Path(path).resolve();before=file_sha256(path);started=time.perf_counter()
    result=check_database(path,True)
    if file_sha256(path)!=before:raise ValueError('检查期间数据库文件变化，停止报告成功')
    return {'status':result['status'],'environment':environment(),'verification':result,'sha256':before,'bytes':path.stat().st_size,'seconds':time.perf_counter()-started}

def application_check(parent=None):
    if parent is not None:
        parent=Path(parent).resolve();parent.mkdir(parents=True,exist_ok=True)
    directory=Path(tempfile.mkdtemp(prefix='zdb-packaged-check-',dir=parent));checks=[]
    controller=None
    def passed(name,condition):
        checks.append({'test':name,'status':'passed' if condition else 'failed'})
        if not condition:raise AssertionError(name)
    try:
        workspace=Workspace(directory/'profile');workspace.upgrade_to_current();controller=Controller(workspace.root)
        controller.record('B',100);controller.record('P',100)
        passed('庄赢95%、闲输100%、资金和归零',controller.snapshot()['funds']=='1995.00' and controller.snapshot()['state']['F']==0)
        controller.set_tiers([45,100,200,300],[77,100,200,300]);controller.save_preview(1000000,'闲')
        before=controller.snapshot()['state'];controller.record('T')
        passed('预览和和局不记入真实口数或资金',controller.snapshot()['state']==before)
        controller.record('B',100,manual=True);controller.record(None,cash=50)
        passed('手动回合和资金存取',controller.snapshot()['state']['R']==2 and controller.snapshot()['funds']=='2140.00')
        controller.close(False);controller=Controller(workspace.root)
        passed('关闭重开与左右独立设置',controller.snapshot()['funds']=='2140.00' and controller.controls.tiers('current')[0]=='45' and controller.controls.tiers('history')[0]=='77')
        archived=controller.backup_now();controller.export(directory/'history.csv')
        passed('完整备份解压核对与历史导出',archived['verification']['status']=='passed' and (directory/'history.csv').stat().st_size>0)
        controller.close(False);controller=None
        workspace.correct_event(1,'P',50,'打包后自动验收')
        controller=Controller(workspace.root)
        passed('更正后重新计算并保留历史',controller.snapshot()['funds']=='1995.00' and controller.snapshot()['state']['S']==3)
        controller.close(False);controller=None
        workspace.restore_backup(archived['path']);controller=Controller(workspace.root)
        passed('恢复资金、历史和设置',controller.snapshot()['funds']=='2140.00' and controller.controls.tiers('history')[0]=='77')
        passed('八类曲线数据可读取',all(isinstance(controller.chart(s),list) for s in ('current_diff','history_diff','round_profit','history_profit','manual_diff','settled_profit','settled_funds','funds')))
        controller.close(True);controller=None
        # Separate boundary fixture; no preexisting user profile is touched.
        boundary=Controller(directory/'boundary')
        try:
            for index in range(2501):boundary.record('B',1)
            passed('2500口自动归档与2501口同回合接续',boundary.snapshot()['state']['S']==2501 and boundary.snapshot()['state']['R']==1 and len(boundary.batch_rows(2)['rows'])==1 and any(boundary.auto.directory.glob('*.zip')))
        finally:boundary.close(False)
        return {'status':'passed','environment':environment(),'checks':checks,'directory':str(directory),'release_approved':False}
    except Exception as error:
        return {'status':'failed','environment':environment(),'checks':checks,'directory':str(directory),'error':repr(error),'release_approved':False}
    finally:
        if controller and not controller.closed:
            try:controller.close(False)
            except Exception:pass
