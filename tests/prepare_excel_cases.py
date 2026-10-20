"""Prepare generated inputs and program outputs; never imports spreadsheet records."""
from pathlib import Path
import json,sys,tempfile
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'core'))
from app_controller import Controller
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True);cases=[]
definitions=[('mixed', [('B',100,0,None),('P',20,0,None),('B',0,0,None),(None,None,0,None),('B',50,1,None),('P',None,0,None),('P',12.34,0,None),('B',9.99,0,None),(None,None,0,50),('B',10000,0,None),('P',210,1,None),('B',100,0,None),('P',0,0,None)],[],{1:30,5:40,10:50,13:[60,50,100]},'闲'),('natural-reset', [('B',210,0,None),('P',1.10,0,None)],[60,50,100],{},'庄'),('zero-and-manual',[('P',None,0,None),('B',0,0,None),('P',0,0,None),(None,None,1,100),('P',10,1,None),('B',5,0,None),('B',12.34,0,None)],[],{2:60},'庄')]
for name,rows,initial_targets,appends,direction in definitions:
 c=Controller(Path(tempfile.mkdtemp(prefix='zdb-formula-generated-')));c.set_tiers([55,120,400,800],[77,250,600,1000]);targets=[]
 for value in initial_targets:targets.append([c.snapshot()['virtual']['round'],value]);c.append_virtual(value)
 inputs=[];states=[]
 for i,(result,bet,manual,cash) in enumerate(rows,1):
  c.record(result,bet,manual=bool(manual),cash=cash);inputs.append([result,bet,manual if manual else None,cash]);states.append(c.snapshot()['state'].copy())
  if i in appends:
   for value in appends[i] if isinstance(appends[i],list) else [appends[i]]:
    targets.append([c.snapshot()['virtual']['round'],value]);c.append_virtual(value)
 snap=c.snapshot(1000000,direction)
 cases.append({'name':name,'inputs':inputs,'states':states,'targets':targets,'preview':1000000,'direction':direction,'current_tiers':[55,120,400,800],'history_tiers':[77,250,600,1000],'expected':snap})
 c.close(False)
(out/'cases.json').write_text(json.dumps(cases,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
print('prepared generated Excel comparison cases',len(cases))
