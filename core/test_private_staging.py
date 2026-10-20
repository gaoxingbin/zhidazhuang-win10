from pathlib import Path
import tempfile,sqlite3,json
from unittest.mock import patch
import backup_core as core

def run():
    with tempfile.TemporaryDirectory(prefix='zdb-private-stage-test-') as temporary:
        root=Path(temporary);export=root/'exchange';export.mkdir()
        source=root/'source.sqlite'
        db=sqlite3.connect(source);db.execute('CREATE TABLE records(id PRIMARY KEY,payload)')
        db.executemany('INSERT INTO records VALUES(?,?)',[(i,'record') for i in range(1000)]);db.commit();db.close()
        actual_temporary_directory=tempfile.TemporaryDirectory;seen=[]
        def track(*args,**kwargs):
            result=actual_temporary_directory(*args,**kwargs);seen.append(Path(result.name).parent.resolve());return result
        archive=export/'backup.zip';restored=export/'restored.sqlite'
        with patch('backup_core.tempfile.TemporaryDirectory',side_effect=track):
            manifest=core.backup(source,archive);core.restore(archive,restored)
        assert len(seen)==2 and all(p!=export.resolve() for p in seen)
        # SQLite's backup API can legitimately update destination header fields.
        # Match the verified snapshot hash and logical rows, not source bytes.
        assert core.file_sha256(restored)==manifest['database_sha256']
        a=sqlite3.connect(source);b=sqlite3.connect(restored)
        try:assert a.execute('SELECT * FROM records ORDER BY id').fetchall()==b.execute('SELECT * FROM records ORDER BY id').fetchall()
        finally:a.close();b.close()
        rejected=export/'must-not-publish.zip'
        with patch('backup_core._verify_copy',side_effect=ValueError('injected mismatch')):
            try:core.backup(source,rejected)
            except ValueError:pass
            else:raise AssertionError('mismatch accepted')
        assert not rejected.exists()
        assert not list((export/'.rsync-tmp').iterdir())
    report={'status':'passed','tests':['备份原始快照不在交换目录构建','恢复原始快照不在交换目录构建','恢复字节与已校验快照一致且记录内容与源库一致','发布前校验失败不产生目标','失败临时文件清理'],
            'limits':['不证明历史损坏的唯一写入者','未验证Windows或实际断电']}
    with Path(__file__).with_name('私有暂存与发布校验测试.json').open('x',encoding='utf-8') as f:json.dump(report,f,ensure_ascii=False,indent=2)
    print(json.dumps(report,ensure_ascii=False))

if __name__=='__main__':run()
