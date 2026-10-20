from pathlib import Path
import json,queue,subprocess,sys,threading
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'core'))
from upgrade_core import Workspace
from backup_core import file_sha256
if len(sys.argv)>1:
    workspace=Workspace(sys.argv[1])
    def wait(phase):
        if phase=='after_activation':print('READY',flush=True);sys.stdin.read(1)
    workspace.correct_event(1,'P',50,hook=wait);raise AssertionError('expected interruption')
report=json.loads((ROOT/'本轮错口修改测试.json').read_text(encoding='utf-8'))
directory=Path(report['directory'])/'profile';results=[]
for repeat in range(3):
    workspace=Workspace(directory);old=workspace.active_path();digest=file_sha256(old)
    child=subprocess.Popen([sys.executable,__file__,str(directory)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    messages=queue.Queue();threading.Thread(target=lambda:messages.put(child.stdout.readline()),daemon=True).start()
    try:ready=messages.get(timeout=60)
    except queue.Empty:child.kill();child.wait();raise RuntimeError('interruption fixture timed out')
    if ready.strip()!='READY':raise RuntimeError(child.stderr.read())
    child.kill();child.wait(timeout=10)
    reopened=Workspace(directory)
    assert reopened.active_path()==old and file_sha256(old)==digest
    results.append({'repeat':repeat,'status':'passed'})
(ROOT/'本轮错口修改进程中断测试.json').write_text(json.dumps({'status':'passed','results':results,'limits':['受控强制结束，不是物理断电']},ensure_ascii=False,indent=2),encoding='utf-8')
print('correction crash recovery passed 3 repetitions')
