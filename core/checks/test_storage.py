from pathlib import Path
import json,sqlite3,tempfile
from storage_core import Store

def run():
    passed=[]
    with tempfile.TemporaryDirectory() as temporary:
        path=Path(temporary)/'模拟.sqlite'
        store=Store(path)
        for n in range(1,5002):
            store.append(str(n),{'result':'B' if n%2 else 'P','amount':100},
                         {'S':n,'F':7,'R':91,'L':n*95},True)
        assert store.status()['count']==5001
        assert store.status()['next_batch']==3 and store.status()['next_row']==12
        rows=store.db.execute('SELECT batch_no,first_count,last_count,closing_state FROM batches ORDER BY batch_no').fetchall()
        assert [(r[0],r[1],r[2]) for r in rows]==[(1,1,2500),(2,2501,5000)]
        assert all(json.loads(r[3])['F']==7 and json.loads(r[3])['R']==91 for r in rows)
        passed.extend(['5001条连续写入及第三批位置正确','2500及5000自动保存批次期末状态','分批不修改传入的未结束回合状态'])
        store.append('5001',{'result':'B','amount':100},{'S':5001,'F':7,'R':91,'L':5001*95},True)
        assert store.status()['events']==5001
        passed.append('重复提交同一条不会重复记账')
        before=store.status()
        for key,state in [('bad',{'S':5003}),('5001',{'S':5001})]:
            try:store.append(key,{'different':True},state,True)
            except ValueError:pass
            else:raise AssertionError('bad accepted')
        assert store.status()==before
        passed.append('跳号或重复编号内容冲突拒绝并回滚')
        store.append('cash',{'cash_cents':10000},{'S':5001,'F':7,'R':91,'L':5001*95,'V':10000},False)
        assert store.status()['count']==5001 and store.status()['events']==5002
        passed.append('非有效口事件可保存且不增加有效口数')
        expected=store.status();store.close();store=Store(path)
        assert store.status()==expected
        assert len(store.page(2498,5))==5
        passed.append('关闭重开后状态保留且可查询跨批边界')
        # Abort a transaction after insertion: reopening must not expose the row.
        store.db.execute('BEGIN IMMEDIATE')
        store.db.execute("INSERT INTO events(request_id,payload,state,global_count,valid) VALUES('uncommitted','{}','{}',5002,1)")
        store.close();store=Store(path)
        assert store.status()==expected
        passed.append('未提交写入关闭连接后不进入历史')
        assert store.db.execute('PRAGMA integrity_check').fetchall()==[('ok',)]
        store.close()
    result={'status':'passed','tests':passed,'limits':['存储模块，不是完整计算引擎','5001条模拟，不是用户历史','未做Windows或断电实测']}
    Path(__file__).with_name('测试结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))

if __name__=='__main__':run()
