"""Read-only formula comparison; no workbook authoring or source mutation."""
from pathlib import Path
import hashlib,json,sys
import openpyxl
source=Path(sys.argv[1]);directory=Path(sys.argv[2]);before=hashlib.file_digest(source.open('rb'),'sha256').hexdigest()
cases=json.loads((directory/'cases.json').read_text(encoding='utf-8'));results=[]
for case in cases:
 a=openpyxl.load_workbook(source,data_only=False,read_only=True);b=openpyxl.load_workbook(directory/(case['name']+'.xlsx'),data_only=False,read_only=True)
 differences=[];count=0
 try:
  for ws in a:
   for left,right in zip(ws.iter_rows(),b[ws.title].iter_rows(max_row=ws.max_row,max_col=ws.max_column)):
    for original,current in zip(left,right):
     if original.data_type=='f':
      count+=1
      if original.value!=current.value:differences.append([ws.title,original.coordinate,original.value,current.value])
 finally:a.close();b.close()
 results.append({'case':case['name'],'formulas':count,'mismatches':len(differences),'examples':differences[:20],'status':'passed' if not differences else 'failed'})
assert hashlib.file_digest(source.open('rb'),'sha256').hexdigest()==before
report={'status':'passed' if all(x['status']=='passed' for x in results) else 'failed','source_sha256':before,'source_unchanged':True,'cases':results}
(directory/'原公式保留检查.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(report,ensure_ascii=False))
if report['status']!='passed':raise SystemExit(1)
