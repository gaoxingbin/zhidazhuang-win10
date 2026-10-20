"""File identity checks on generated fixtures; no user files."""
import json,os,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'core'))
from file_stamp import file_stamp
with tempfile.TemporaryDirectory(prefix='zdb-stamp-') as directory:
    p=Path(directory)/'source';p.write_bytes(b'original bytes')
    with p.open('rb') as source:
        before=file_stamp(source)
        # Keep raw Python observations to diagnose API differences, without
        # treating unlike API metadata as proof that file content was changed.
        f=os.fstat(source.fileno());s=p.stat()
        observations={'descriptor':[f.st_dev,f.st_ino,f.st_size,f.st_mtime_ns,f.st_ctime_ns],
                      'path':[s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns]}
        for _ in range(20):
            with p.open('rb') as reopened:assert file_stamp(reopened)==before
            assert file_stamp(source)==before
        with p.open('r+b') as writer:writer.truncate(1);writer.flush();os.fsync(writer.fileno())
        assert file_stamp(source)!=before
    replacement=p.with_suffix('.replacement');replacement.write_bytes(b'x')
    with p.open('rb') as source:old=file_stamp(source)
    os.replace(replacement,p)
    with p.open('rb') as source:assert file_stamp(source)!=old
    print(json.dumps({'status':'passed','platform':sys.platform,'checks':['stable source across handles','truncation detected','replacement detected'],'python_stat_observations':observations}))
