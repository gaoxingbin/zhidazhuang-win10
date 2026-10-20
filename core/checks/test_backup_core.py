import hashlib, json, sqlite3, tempfile, zipfile
from pathlib import Path
from backup_core import backup, restore, integrity

def run():
    passed=[]
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp);source=root/'模拟账本.sqlite';archive=root/'备份.zip'
        db=sqlite3.connect(source)
        db.execute('PRAGMA journal_mode=WAL')
        db.execute('PRAGMA user_version=1')
        db.execute('CREATE TABLE records (seq INTEGER PRIMARY KEY, result TEXT, cents INTEGER, round_no INTEGER)')
        db.executemany('INSERT INTO records VALUES (?,?,?,?)',[(i,'B' if i%2 else 'P',95 if i%2 else -100,(i-1)//2+1) for i in range(1,5001)])
        db.commit()
        expected=db.execute('SELECT COUNT(*),SUM(cents),MAX(seq) FROM records').fetchone()
        backup(source,archive)
        restored=root/'另一个目录'/'恢复.sqlite'
        restore(archive,restored)
        with sqlite3.connect(restored) as r:
            assert r.execute('SELECT COUNT(*),SUM(cents),MAX(seq) FROM records').fetchone()==expected
            assert r.execute('SELECT * FROM records WHERE seq BETWEEN 2498 AND 2502').fetchall()==db.execute('SELECT * FROM records WHERE seq BETWEEN 2498 AND 2502').fetchall()
            r.execute("INSERT INTO records VALUES (5001,'B',95,2501)")
        passed.extend(['WAL模式打开时备份5000条已提交记录','恢复后5000条及2498至2502边界一致','恢复后可写入第5001条'])
        for operation in (lambda:backup(source,archive),lambda:restore(archive,restored)):
            try:operation()
            except ValueError:pass
            else:raise AssertionError('overwrite permitted')
        passed.append('备份和恢复均拒绝覆盖已有文件')
        broken=root/'损坏.zip'
        with zipfile.ZipFile(archive) as z,zipfile.ZipFile(broken,'w') as out:
            out.writestr('manifest.json',z.read('manifest.json'))
            raw=bytearray(z.read('database.sqlite'));raw[-1]^=1
            out.writestr('database.sqlite',raw)
        target=root/'不应生成.sqlite'
        try:restore(broken,target)
        except ValueError:pass
        else:raise AssertionError('corrupt accepted')
        assert not target.exists()
        passed.append('损坏备份被拒绝且不生成目标数据库')
        unsafe=root/'多余路径.zip'
        with zipfile.ZipFile(archive) as z,zipfile.ZipFile(unsafe,'w') as out:
            for n in z.namelist():out.writestr(n,z.read(n))
            out.writestr('../escape','x')
        try:restore(unsafe,target)
        except ValueError:pass
        else:raise AssertionError('extra entry accepted')
        passed.append('额外路径条目被拒绝')
        Path(str(target)+'-wal').write_bytes(b'stale')
        try:restore(archive,target)
        except ValueError:pass
        else:raise AssertionError('stale WAL accepted')
        passed.append('恢复目标残留WAL时被拒绝')
        Path(str(target)+'-wal').unlink()
        try:restore(archive,target,max_bytes=1)
        except ValueError:pass
        else:raise AssertionError('size cap ignored')
        passed.append('恢复大小上限有效')
        assert db.execute('SELECT COUNT(*),SUM(cents),MAX(seq) FROM records').fetchone()==expected
        db.close()
        passed.append('源模拟数据库记录未改变')
    result={'status':'passed','tests':passed,'record_count':5000,'expected_sum_cents':-12500,
            'limitations':['非项目完整数据库结构','未在Windows10测试','未测试断电或物理U盘','不是300万口压力测试']}
    Path(__file__).with_name('测试结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))

if __name__=='__main__':run()
