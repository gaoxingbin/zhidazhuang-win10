from pathlib import Path
from decimal import Decimal
import tempfile,json
from automatic_batches import AutomaticLedger
from application_core import Ledger
from backup_core import restore
from dynamic_controls import Controls

def run():
    passed=[]
    with tempfile.TemporaryDirectory() as temporary:
        root=Path(temporary);path=root/'模拟.sqlite';app=AutomaticLedger(path,root/'backups')
        checkpoints=[]
        for n in range(1,12502):
            r=app.record(str(n),{'a':'B','b':100})
            if n%2500==0:
                assert r['backup']['status']=='saved'
                assert r['state']['R']==1 and r['state']['F']==n
                checkpoints.append({'count':n,'round':r['state']['R'],'diff':r['state']['F'],'profit':r['state']['L']})
                recovered=root/('恢复'+str(n)+'.sqlite');restore(r['backup']['file'],recovered)
                check=Ledger(recovered)
                assert check.store.status()['count']==n
                assert check.record('continued',{'a':'B','b':100})['S']==n+1
                check.close()
        assert len(list((root/'backups').glob('*.zip')))==5
        assert app.ledger.store.status()['next_batch']==6
        assert app.ledger.store.status()['next_row']==12
        assert Decimal(app.ledger.store.status()['state']['L'])==12501*95
        passed.extend(['连续12501口进入第六批','2500/5000/7500/10000/12500自动备份','五个边界未结束回合始终为第1回合','五份备份分别恢复后可继续下一口'])
        app.close()
        # Destination failure must not pretend success or erase the committed bet.
        app=AutomaticLedger(root/'失败模拟.sqlite',root/'blocked')
        (root/'blocked').write_text('not a directory')
        for n in range(1,2501):r=app.record(str(n),{'a':'B','b':1})
        assert r['backup']['status']=='failed' and r['backup']['record_committed']
        assert app.ledger.store.status()['count']==2500
        (root/'blocked').unlink()
        assert app.ensure_due_backup()['status']=='saved'
        count=len(list((root/'blocked').glob('*.zip')))
        again=app.record('2500',{'a':'B','b':1})
        assert again['backup']['status']=='saved' and app.ledger.store.status()['count']==2500
        assert len(list((root/'blocked').glob('*.zip')))==count
        backupfile=Path(again['backup']['file']);backupfile.write_bytes(b'broken')
        assert app.ensure_due_backup()['status']=='failed'
        assert backupfile.read_bytes()==b'broken'
        passed.extend(['备份失败如实报告且已记数据保留','修复备份目录后可补做备份','重复提交不重复记账或新建同份备份','已有备份损坏被报告且不覆盖'])
        app.close()
    result={'status':'passed','main_valid_count':12501,'batch_checkpoints':checkpoints,
            'tests':passed,'limits':['本环境SQLite单写入模拟','不是Windows/U盘/断电测试','未实现非边界定时备份和备份保留清理']}
    Path(__file__).with_name('测试结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))

if __name__=='__main__':run()
