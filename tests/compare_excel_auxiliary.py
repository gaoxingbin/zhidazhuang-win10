"""Read-only comparison of native-recalculated original auxiliary pages/charts."""
from pathlib import Path
from decimal import Decimal,InvalidOperation
import json,sys,zipfile
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'core'))
from app_controller import overview_data
from xlsx_readonly import read_xlsx
work,native=map(Path,sys.argv[1:3]);cases=json.loads((work/'cases.json').read_text());results=[]
def same(a,b):
 if a is None:a=''
 try:return abs(Decimal(str(a))-Decimal(str(b)))<Decimal('.0000001')
 except (InvalidOperation,ValueError):return str(a)==str(b)
for case in cases:
 r={'name':case['name'],'checks':0,'failures':[]};path=native/(case['name']+'.xlsx')
 with zipfile.ZipFile(path) as z:assert 'LibreOffice' in z.read('docProps/app.xml').decode()
 sheets=read_xlsx(path);s=case['expected']['state'];initial=case['expected']['virtual']['initial']
 ended=[q for q in case['states'] if q['W']!=''];last=ended[-1] if ended else None
 data=overview_data(s,initial,last,last['AC'] if last else None)
 def check(sheet,address,value):
  r['checks']+=1;actual=sheets[sheet].get(address,{}).get('value')
  if not same(actual,value):r['failures'].append({'cell':sheet+'!'+address,'excel':str(actual),'program':str(value)})
 maps={
 '长期总览':{3:'history_count',4:'banker',5:'player',6:'banker_rate',7:'player_rate',8:'history_diff',9:'history_profit',10:'initial',11:'funds',12:'zero_returns',13:'manual_diff',14:'round_count',15:'round_profit'},
 '回合盈亏总览':{2:'initial',3:'history_count',4:'next_round',5:'round_capital',6:'round_profit',7:'funds',8:'history_profit',9:'settled_rounds',10:'last_profit',11:'last_funds',12:'cash_total'},
 '历史庄闲总统计':{3:'history_count',4:'banker',5:'player',6:'banker_rate',7:'player_rate',8:'history_diff',9:'lead',10:'lead_count',11:'zero_returns',12:'round_count',13:'round_profit'},
 '当前回合盈亏':{4:'round_profit',5:'last_profit',6:'settled_rounds',7:'history_profit'},
 '历史回合总盈亏':{3:'zero_returns',4:'history_profit',5:'last_profit',6:'settled_rounds',7:'funds'}}
 for sheet,fields in maps.items():
  for row,key in fields.items():check(sheet,'B'+str(row),data[key])
 check('当前回合盈亏','B3',s['F'])
 for sheet in ('当前回合盈亏','历史回合总盈亏'):
  for offset,row in enumerate(ended[-30:],11):
   for col,key in [('A','W'),('B','X'),('C','AD')]:check(sheet,col+str(offset),row[key])
 r['status']='passed' if not r['failures'] else 'failed';results.append(r)
report={'status':'passed' if all(r['status']=='passed' for r in results) else 'failed','cases':results,'scope':'Original five auxiliary pages and actual last30 round/cumulative chart series; original eight chart references inspected read-only','windows10_client':False}
(work/'原版辅助统计及最近30局对照.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(json.dumps(report,ensure_ascii=False,indent=2));sys.exit(0 if report['status']=='passed' else 1)
