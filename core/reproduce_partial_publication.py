"""Controlled mirror-race model, not proof of the original incident's writer."""
from pathlib import Path
import sqlite3,tempfile,threading,time,os,json
from backup_core import publish_new,file_sha256

def valid(path):
    try:
        c=sqlite3.connect(path.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
        try:return c.execute('PRAGMA integrity_check').fetchall()==[('ok',)] and c.execute('SELECT COUNT(*) FROM records').fetchone()[0]==10000
        finally:c.close()
    except sqlite3.DatabaseError:return False

def experiment(folder,source,atomic):
    target=folder/('atomic.sqlite' if atomic else 'old.sqlite')
    mirror=folder/('atomic-mirror' if atomic else 'old-mirror')
    captured=threading.Event();failure=[]
    def watch():
        deadline=time.monotonic()+15
        try:
            while time.monotonic()<deadline:
                if target.exists():
                    size=target.stat().st_size
                    if (atomic and size>0) or (not atomic and 8192<size<source.stat().st_size):
                        mirror.write_bytes(target.read_bytes());captured.set();return
                time.sleep(.0002)
            failure.append('observer timed out')
        except Exception as exc:failure.append(str(exc))
    worker=threading.Thread(target=watch);worker.start()
    if atomic:publish_new(source,target)
    else:
        with source.open('rb') as src,target.open('xb') as dst:
            while True:
                block=src.read(4096)
                if not block:break
                dst.write(block);dst.flush();time.sleep(.0002)
            os.fsync(dst.fileno())
    worker.join();assert not failure,failure;assert captured.is_set()
    # Model a delayed older replica replay after publication completed.
    os.replace(mirror,target)
    return {'capture_size':target.stat().st_size,'source_size':source.stat().st_size,
            'database_valid_after_replay':valid(target),'bytes_equal_after_replay':file_sha256(target)==file_sha256(source)}

def run():
    with tempfile.TemporaryDirectory() as d:
        folder=Path(d);source=folder/'source.sqlite'
        c=sqlite3.connect(source);c.execute('CREATE TABLE records(id INTEGER PRIMARY KEY,payload TEXT)')
        c.executemany('INSERT INTO records VALUES(?,?)',[(n,'x'*200) for n in range(10000)]);c.commit();c.close()
        old=experiment(folder,source,False);atomic=experiment(folder,source,True)
        assert not old['database_valid_after_replay'] and not old['bytes_equal_after_replay']
        assert atomic['database_valid_after_replay'] and atomic['bytes_equal_after_replay']
    report={'status':'passed','old_direct_publication':old,'new_atomic_publication':atomic,
            'conclusion':'复现半成品被采集再回放会破坏库；一次性完整发布消除此模型中的半成品采集窗口',
            'limit':'受控竞态模型，未证明原事故确由目录同步造成，不代表断电或Windows系统测试通过'}
    Path(__file__).with_name('半成品发布竞态复现.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False))

if __name__=='__main__':run()
