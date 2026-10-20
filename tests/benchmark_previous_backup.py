"""Same-host timing control; only protected old modules and a read-only fixture."""
from pathlib import Path
import json,os,sys,tempfile,time
ROOT=Path(__file__).resolve().parents[1]
previous=Path(sys.argv[1]).resolve();source=Path(sys.argv[2]).resolve()
directory=Path(tempfile.mkdtemp(prefix='zdb-previous-backup-benchmark-'));os.environ['ZDB_AUDIT_DIRECTORY']=str(directory/'audit')
sys.path.insert(0,str(previous))
from backup_core import backup,restore,file_sha256
from health_check import check_database
digest=file_sha256(source);started=time.perf_counter()
archive=directory/'previous-full.zip';backup(source,archive);restore(archive,directory/'restored.sqlite')
check=check_database(directory/'restored.sqlite',True)
assert check['status']=='passed' and check['valid_count']==3000000 and file_sha256(source)==digest
report={'status':'passed','seconds':time.perf_counter()-started,'archive_bytes':archive.stat().st_size,'directory':str(directory),'database_sha256':digest,'check':check,'note':'同主机先后执行，缓存与负载仍可能不同；不是严格实验室基准'}
(ROOT/'本轮同环境旧流程对照.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print('same-host old pipeline comparison completed',flush=True)
