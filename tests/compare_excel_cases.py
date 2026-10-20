"""Compare actual LibreOffice-recalculated private Excel fixtures with generated app outputs."""
from pathlib import Path
from decimal import Decimal,InvalidOperation
import hashlib,json,sys,zipfile
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'core'))
from xlsx_readonly import read_xlsx
work=Path(sys.argv[1]);native=Path(sys.argv[2]);cases=json.loads((work/'cases.json').read_text(encoding='utf-8'))
report={'status':'running','scope':'generated inputs against native recalculation; no source records imported','cases':[],'approved_formula_differences':[],'limits':['LibreOffice native engine is not Excel/WPS or Windows10 client acceptance','Virtual-only session reset is a program extension; these fixtures use real-round boundaries']}
def equivalent(a,b):
 if a is None:a=''
 if b is None:b=''
 try:
  if a=='' or b=='':return a==b
  return abs(Decimal(str(a))-Decimal(str(b)))<=Decimal('0.0000001')
 except (InvalidOperation,ValueError):return str(a)==str(b)
for test in cases:
 result={'name':test['name'],'checks':0,'failures':[]}
 try:
  path=native/(test['name']+'.xlsx')
  with zipfile.ZipFile(path) as z:
   app=z.read('docProps/app.xml').decode('utf-8')
   if 'LibreOffice' not in app:raise ValueError('Native LibreOffice re-export required; cached artifact values are insufficient')
  sheets=read_xlsx(path);main=sheets['Sheet1'];virtual=sheets['虚拟做盘与逐笔追加']
  def check(label,actual,expected):
   result['checks']+=1
   if not equivalent(actual,expected):result['failures'].append({'field':label,'excel':str(actual),'program':str(expected)})
  def cell(sheet,address):return sheet.get(address,{}).get('value')
  for offset,state in enumerate(test['states'],11):
   for column,value in state.items():
    if not column.startswith('_'):check('Sheet1!'+column+str(offset),cell(main,column+str(offset)),value)
  expected=test['expected'];state=expected['state'];v=expected['virtual'];display=expected['display']
  headers={'B1':expected['funds'],'B2':v['initial'],'D2':state['G'],'D3':state['H'],'D5':state['F'],'D6':v['profit'],'D7':display['current']['average'],'D9':display['current']['text'],'F2':state['S'],'F3':state['J'],'F5':state['K'],'F6':state['L'],'F7':display['history']['average'],'F9':display['history']['text']}
  headers.update({'D4':Decimal(state['H'])/state['G'] if state['G'] else 0,'F4':Decimal(state['J'])/state['S'] if state['S'] else 0,'B4':Decimal(state['L'])/state['S'] if state['S'] else 0})
  for address,value in headers.items():check('Sheet1!'+address,cell(main,address),value)
  for column,key in [('K','current_tiers'),('M','history_tiers')]:
   for row,value in enumerate(test[key],2):check('independent tier '+column+str(row),cell(main,column+str(row)),value)
  for address,value in display['preview'].items():check('preview '+address,cell(main,address),value)
  for address,value in {'B7':v['real_round_profit'],'B8':v['target'],'B10':v['profit'],'B15':0}.items():check('virtual '+address,cell(virtual,address),value)
  cumulative={}
  for row,(owner,value) in enumerate(test['targets'],19):
   cumulative[owner]=cumulative.get(owner,Decimal(0))+Decimal(str(value))
   check('target owner '+str(row),cell(virtual,'E'+str(row)),owner)
   check('target running total '+str(row),cell(virtual,'C'+str(row)),cumulative[owner])
  legacy=Decimal(v['real_assets'])-Decimal(v['target']);modern=Decimal(v['initial'])+Decimal(v['real_round_profit'])-Decimal(v['target'])
  check('original virtual B9 = real funds - target',cell(virtual,'B9'),legacy)
  check('approved new virtual assets = initial + session real profit - target',v['assets'],modern)
  if not equivalent(cell(virtual,'B9'),v['assets']):report['approved_formula_differences'].append({'case':test['name'],'source_B9':str(cell(virtual,'B9')),'program_virtual_assets':v['assets'],'reason':'Explicit 2026-10-20 user rule resets virtual base to initial capital; original B9 includes settled profits/cash'})
  result['native_file_sha256']=hashlib.file_digest(path.open('rb'),'sha256').hexdigest()
 except Exception as error:result['failures'].append({'error':repr(error)})
 result['status']='passed' if not result['failures'] else 'failed';report['cases'].append(result)
report['status']='passed' if all(x['status']=='passed' for x in report['cases']) else 'failed'
(work/'原版Excel原生重算对照报告.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False,indent=2))
if report['status']!='passed':raise SystemExit(1)
