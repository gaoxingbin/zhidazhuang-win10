"""Cooperating-process writer reservation; OS releases the lock after a crash."""
import os
from pathlib import Path

class WriterLock:
    def __init__(self,database):
        self.path=Path(str(Path(database).resolve())+'.zdb-lock')
        self.path.parent.mkdir(parents=True,exist_ok=True)
        self.handle=self.path.open('a+b')
        self.locked=False
        try:
            if self.path.stat().st_size==0:
                self.handle.write(b'0');self.handle.flush()
            self.handle.seek(0)
            if os.name=='nt':
                import msvcrt
                msvcrt.locking(self.handle.fileno(),msvcrt.LK_NBLCK,1)
            else:
                import fcntl
                fcntl.flock(self.handle.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
            self.locked=True
        except (OSError,BlockingIOError) as error:
            self.handle.close()
            raise RuntimeError('数据库正被另一个写入或恢复实例占用：'+str(database)) from error

    def close(self):
        if self.handle.closed:return
        try:
            if self.locked:
                if os.name=='nt':
                    import msvcrt
                    self.handle.seek(0);msvcrt.locking(self.handle.fileno(),msvcrt.LK_UNLCK,1)
                else:
                    import fcntl
                    fcntl.flock(self.handle.fileno(),fcntl.LOCK_UN)
        finally:self.handle.close()
        # Keep the lock file: unlinking it could split locks across two inodes.

    def __enter__(self):return self
    def __exit__(self,*args):self.close()
