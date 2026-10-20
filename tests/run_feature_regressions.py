from pathlib import Path
import json,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1];results=[]
for name in ('test_upgrade.py','test_profile_restore.py','test_corrections.py','test_correction_crash.py','test_correction_backup_revision.py','test_backup_space_and_validation.py','test_audit_safety.py','test_windows_delivery.py','test_desktop_actions.py'):
    start=time.perf_counter();p=subprocess.run([sys.executable,ROOT/'tests'/name],cwd=ROOT,capture_output=True,text=True,timeout=300)
    results.append({'test':name,'status':'passed' if p.returncode==0 else 'failed','seconds':time.perf_counter()-start,'stdout':p.stdout[-2000:],'stderr':p.stderr[-2000:]})
    (ROOT/'delivery_reports/新主基准回归.json').write_text(json.dumps({'status':'passed' if all(r['status']=='passed' for r in results) else 'failed','complete':len(results)==9,'results':results},ensure_ascii=False,indent=2),encoding='utf-8')
if any(r['status']=='failed' for r in results):sys.exit(1)
print('feature regressions passed',len(results))
