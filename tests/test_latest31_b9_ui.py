"""Exercise actual desktop live() previews against separately committed next-hand models."""
import sys,copy,json
from pathlib import Path
from types import SimpleNamespace as N
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT),str(ROOT/'core')]
from core.modification_one import Summary,D,net
from modification_ui import ModificationUI
class Value:
 def __init__(self,v=''):self.v=v
 def get(self):return self.v
 def set(self,v):self.v=v
checks=0
for stake in (D(15),D(30),D(45),D(50),D(60),D(70)):
 s=Summary(b9_enabled=True,b9_stake=stake);h=Summary()
 for n in range(1,132):
  s.record('P',-stake)
  extra=D(s.b9_rows[-1]['addition']) if s.b9_rows and s.b9_rows[-1]['count']==s.count else D(0)
  h.record('P',-stake,extra)
  if n not in (19,20,29,30,39,49,59,69,79,89,99,100,109,119,129):continue
  app=N(bet=Value(str(stake)),sides={k:{'average':Value(),'interval':Value()} for k in ('current','history')},preview_totals={k:Value() for k in ('win','loss')},preview_averages={k:Value() for k in ('win','loss')},history_totals={k:Value() for k in ('win','loss')},history_averages={k:Value() for k in ('win','loss')})
  ui=N(app=app,data={'current':s.view(),'history':h.view(),'settings':{'current.goal':'1000','history.goal':'1000'}},goal=Value('1000'),dynamic=Value())
  ModificationUI.live(ui)
  assert app.sides['current']['average'].get()==s.view()['average']
  assert app.sides['current']['interval'].get()==' / '.join(map(str,s.view()['dynamic'][:3]))
  for kind,result in [('win','B'),('loss','P')]:
   expected=copy.deepcopy(s);expected.record(result,net(result,stake))
   extra=D(expected.b9_rows[-1]['addition']) if expected.b9_rows and expected.b9_rows[-1]['count']==expected.count else D(0)
   hist=copy.deepcopy(h);hist.record(result,net(result,stake),extra)
   assert D(app.preview_totals[kind].get())==D(expected.view()['profit']),(stake,n,kind)
   assert app.preview_averages[kind].get()==expected.view()['average'],(stake,n,kind)
   assert D(app.history_totals[kind].get())==D(hist.view()['profit']),(stake,n,kind,'history')
   assert app.history_averages[kind].get()==hist.view()['average']
   checks+=1
  json.dumps(ui.data) # No Decimal leaked into displayed/exported snapshot.
print('LATEST31_B9_ACTUAL_UI_PREVIEW_PASSED',checks)
