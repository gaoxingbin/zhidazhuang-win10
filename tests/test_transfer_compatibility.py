"""Whole-data interoperability using actual source cores in isolated subprocesses."""
from pathlib import Path
import argparse,json,os,subprocess,sys,tempfile
ROOT=Path(__file__).resolve().parents[1]
WORKER=r'''
import sys,json,sqlite3
from pathlib import Path
sys.path.insert(0,sys.argv[1])
from app_controller import Controller
from upgrade_core import Workspace
from backup_core import file_sha256
root=Path(sys.argv[2]);mode=sys.argv[3]
if mode=='create':
 c=Controller(root);c.set_initial(12345);c.set_tiers([45,110,250,400],[77,180,350,550])
 for n in range(1,38):c.record('P' if n%4==0 else 'B',10 if n%3 else 0,manual=n==17)
 c.record(None,cash=125);c.record(None,cash=-20)
 c.append_virtual('123.45');c.append_virtual('77.50');c.save_preview(12345,'闲')
 c.ledger.store.db.execute('CREATE TABLE compatibility_note(id INTEGER PRIMARY KEY,label TEXT,raw BLOB)')
 c.ledger.store.db.execute('INSERT INTO compatibility_note VALUES(1,?,?)',(sys.argv[4],b'\x00\xff'));c.ledger.store.db.commit()
 expected={'state':c.snapshot()['state'],'virtual':c.snapshot()['virtual'],'funds':c.snapshot()['funds'],'tiers':c.snapshot()['tiers'],'charts':{s:c.chart(s) for s in ('funds','history_diff','current_diff','history_profit','round_profit')}}
 archive=c.backup_now()['path'];database=c.ledger.path;c.close(False)
 expected.update(archive=archive,database=str(database),source_sha256=file_sha256(database))
 (root/'expected.json').write_text(json.dumps(expected,ensure_ascii=False,default=str),encoding='utf-8')
else:
 from complete_transfer import import_complete,complete_fingerprint
 expected=json.loads(Path(sys.argv[4]).read_text(encoding='utf-8'))
 c=Controller(root);c.record('P',25);prior=c.ledger.path;c.close(False);old_digest=file_sha256(prior)
 workspace=Workspace(root);result=import_complete(workspace,expected['archive'])
 assert file_sha256(prior)==old_digest and Path(result['safety_backup']).is_file()
 assert complete_fingerprint(workspace.active_path())==complete_fingerprint(expected['database'])
 c=Controller(root);now=c.snapshot()
 for key in ('state','virtual','funds','tiers'):assert now[key]==expected[key],key
 assert json.loads(json.dumps({s:c.chart(s) for s in expected['charts']},default=str))==expected['charts']
 assert c.ledger.store.db.execute("SELECT value FROM configuration WHERE key='preview.amount'").fetchone()[0]=='12345'
 c.record('B',10);assert c.snapshot()['state']['S']==38;c.close(False)
 assert file_sha256(expected['database'])==expected['source_sha256']
'''
def main():
 p=argparse.ArgumentParser();p.add_argument('--peer-root',type=Path);args=p.parse_args();checks=[]
 sources={'0.522':ROOT/'core'}
 targets={'0.522':ROOT/'core'}
 if args.peer_root:
  for name,folder in [('0.51','peer051'),('0.52','peer052'),('0.511','peer0511'),('0.521','peer0521')]:
   core=args.peer_root/folder/'core'
   if not (core/'app_controller.py').is_file():raise ValueError('Missing peer source: '+str(core))
   sources[name]=core
  targets['0.511']=sources['0.511']
  for name in ['ledger_engine.py','app_controller.py','dynamic_controls.py','virtual_accounts.py','storage_core.py','automatic_batches.py']:
   assert (ROOT/'core'/name).read_bytes()==(sources['0.52']/name).read_bytes(),name
  # User authorized a display-only redesign: keep every accounting/storage
  # module byte-identical to actual 0.521, except version/profile identity.
  for old in (sources['0.521']).glob('*.py'):
   if old.name in ('version_policy.py','complete_transfer.py'):continue
   assert (ROOT/'core'/old.name).read_bytes()==old.read_bytes(),old.name
  before=(sources['0.521'].parent/'desktop_app.py').read_text(encoding='utf-8')
  after=(ROOT/'desktop_app.py').read_text(encoding='utf-8')
  # A manually scrollable history list and isolated install location are
  # expressly authorized presentation changes. Verify that all other Desktop
  # business handlers remain byte-identical to the trusted peer implementation.
  def without_viewport_method(code):
   start=code.index('    def render_rows(self,data):')
   end=code.index('    def record(self,result):',start)
   return code[:start]+code[end:]
  expected=before.replace('ZhiDaZhuang16-Compact-v0521','ZhiDaZhuang16-Compact-v0522-LedgerToggle')
  addition="    def turnover(self):\n        from turnover_periods import show\n        show(self)\n\n"
  assert after.count(addition)==1,'Expected read-only turnover entry point missing'
  setup="    from turnover_periods import initialize\n    initialize(controller.ledger.store.db)\n"
  assert after.count(setup)==1
  # Keep accounting/storage byte checks above. Only normalize the reviewed
  # ledger-view refresh hook, toggle, viewport and smoke-test additions.
  toggle="    def toggle_turnover(self):\n        window=getattr(self,'turnover_window',None)\n        if window is not None and window.winfo_exists() and window.state()!='withdrawn':\n            self.turnover_hide()\n        else:self.turnover()\n\n"
  refresh="        if hasattr(self,'schedule_turnover_refresh'):self.schedule_turnover_refresh()\n"
  assert after.count(toggle)==1 and after.count(refresh)==1
  normalized=after.replace(addition,'').replace(setup,'').replace(toggle,'').replace(refresh,'')
  new_smoke="""                elif stage[0]==9:
                    canvases=[child for window in root.winfo_children() for child in window.winfo_children() if child.winfo_class()=='Canvas']
                    assert canvases and any(canvas.find_all() for canvas in canvases)
                    app.turnover()
                elif stage[0]==10:
                    assert app.turnover_window.state()=='normal' and len(app.turnover_tree.get_children())==3
                    app.toggle_turnover()
                elif stage[0]==11:
                    assert app.turnover_window.state()=='withdrawn'
                    app.turnover()
                else:
                    assert app.turnover_window.state()=='normal' and len(app.turnover_tree.get_children())==3
                    app.turnover_hide()
"""
  old_smoke="""                else:
                    canvases=[child for window in root.winfo_children() for child in window.winfo_children() if child.winfo_class()=='Canvas']
                    assert canvases and any(canvas.find_all() for canvas in canvases)
"""
  assert normalized.count(new_smoke)==1
  normalized=normalized.replace(new_smoke,old_smoke)
  assert without_viewport_method(normalized).rstrip()==without_viewport_method(expected).rstrip(),'Original business handlers changed'

 def call(core,profile,mode,extra):
  result=subprocess.run([sys.executable,'-c',WORKER,str(core.resolve()),str(profile),mode,str(extra)],capture_output=True,text=True,timeout=180)
  if result.returncode:raise RuntimeError(result.stdout+result.stderr)
 with tempfile.TemporaryDirectory() as directory:
  home=Path(directory)
  for source,core in sources.items():call(core,home/('source-'+source),'create',source)
  for source in sources:
   for target,core in targets.items():
    call(core,home/(source+'-to-'+target),'import',home/('source-'+source)/'expected.json')
    checks.append({'source':source,'target':target,'status':'passed'})
    print(source+' -> '+target+' complete import/export passed',flush=True)
 report={'status':'passed','platform':sys.platform,'actual_peer_sources':bool(args.peer_root),'checks':checks,'preserved':['all tables and schema','B/P and zero stake records','cash','real and virtual funds','round history','independent tiers','preview settings','five chart series','source bytes','target safety backup','next global hand']}
 (ROOT/'delivery_reports/v0522-compatibility.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
if __name__=='__main__':main()

