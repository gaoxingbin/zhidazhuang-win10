"""2500 generated mixed hands with manual/natural boundaries and target histories."""
from pathlib import Path
import json,sys,tempfile
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'core'))
from app_controller import Controller
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True);c=Controller(Path(tempfile.mkdtemp(prefix='zdb-excel2500-')))
c.set_tiers([55,120,400,800],[77,250,600,1000]);inputs=[];states=[];targets=[]
for i in range(1,2501):
 result='B' if i%7 in (0,1,4) else 'P';stake=None if i%13==0 else 0 if i%17==0 else round(1+(i%40)*.35,2)
 manual=i%113==0;cash=50 if i==499 else -30 if i==1499 else None
 c.record(result,stake,manual,cash);inputs.append([result,stake,1 if manual else None,cash]);states.append(c.snapshot()['state'].copy())
 if i%37==0:
  value=(i%5+1)*10;targets.append([c.snapshot()['virtual']['round'],value]);c.append_virtual(value)
case={'name':'mixed-2500','inputs':inputs,'states':states,'targets':targets,'preview':1000000,'direction':'庄','current_tiers':[55,120,400,800],'history_tiers':[77,250,600,1000],'expected':c.snapshot(1000000,'庄')}
c.close(False);(out/'cases.json').write_text(json.dumps([case],ensure_ascii=False,default=str),encoding='utf-8');print('generated mixed2500 case',len(targets),'targets')
