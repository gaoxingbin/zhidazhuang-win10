"""Conservative preflight; actual write errors must still be handled safely."""
from pathlib import Path
import os,shutil,tempfile
def require_backup_space(source,destination):
    size=Path(source).stat().st_size
    temporary=Path(tempfile.gettempdir());target=Path(destination).parent
    while not target.exists():target=target.parent
    # Snapshot + worst-case compressed archive, then publication staging.
    allocations=[(temporary,size*2+64*1024**2),(target,size+32*1024**2)]
    volumes={}
    for path,needed in allocations:
        device=os.stat(path).st_dev
        if device not in volumes:volumes[device]=[path,0]
        volumes[device][1]+=needed
    checks=[]
    for path,needed in volumes.values():
        free=shutil.disk_usage(path).free
        if free<needed:raise OSError('备份可用空间不足，原数据库和已有备份保持保留；需要约'+str(needed//1024**2)+'MiB，可用'+str(free//1024**2)+'MiB')
        checks.append({'directory':str(path),'required_bytes':needed,'free_bytes':free})
    return checks
