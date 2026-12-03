from pathlib import Path
import sys,tempfile,unittest
sys.path[:0]=[str(Path(__file__).resolve().parents[1]),str(Path(__file__).resolve().parents[1]/'core')]
from modification_one import Summary,D,net,duration,goal_nodes
from desktop_app import boot as boot_current
# Retained legacy-mode regression; B9-enabled paths have their own independent suite.
def boot(*args,**kwargs):
 c=boot_current(*args,**kwargs);c.modification.set_b9(False,'15')
 # 238: automatic additions default OFF; this legacy suite tests them switched on.
 c.modification.set_auto_virtual_enabled(True);return c
def legacy(v):
 """240: 平均负 is now real-only. The old weighted value equals real loss plus the
 manual and automatic additions spread over the downwind hands; these legacy
 checks keep verifying that every component is still computed unchanged."""
 from decimal import ROUND_HALF_UP
 dw=-int(v['diff']);need=-D(v['real_for_average'])+D(v['manual_target'])+D(v['auto_target'])
 assert v['average']==(str(int((-D(v['real_for_average'])/dw).quantize(D(1),rounding=ROUND_HALF_UP))) if dw>0 and -D(v['real_for_average'])>0 else '—')
 return str(int((need/dw).quantize(D(1),rounding=ROUND_HALF_UP))) if dw>0 and need>0 else '—'
class Requirements(unittest.TestCase):
 def test_edit_and_clear_automatic_virtual_target(self):
  # Windows can keep the audit journal briefly locked after close.
  with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as root:
   c=boot(root)
   for _ in range(5):c.record('P',15)
   c.append_virtual(25)
   before=c.snapshot()
   self.assertEqual(D(before['virtual']['auto_added']),D(10))
   edited=c.set_auto_virtual_total('12.50')
   self.assertEqual(D(edited['virtual']['combined_added']),D('37.50'))
   cleared=c.set_auto_virtual_total(0)
   self.assertEqual(D(cleared['virtual']['combined_added']),D(25))
   self.assertEqual(cleared['funds'],before['funds'])
   self.assertEqual(cleared['state'],before['state'])
   self.assertEqual(cleared['modification']['history']['target'],before['modification']['history']['target'])
   self.assertEqual(cleared['modification']['current']['reached'],[5])
   c.modification.cache=c.modification.replay=None
   self.assertEqual(D(c.snapshot()['virtual']['auto_added']),D(0))
   for _ in range(5):c.record('P',15)
   self.assertEqual(D(c.snapshot()['virtual']['auto_added']),D(20))
   self.assertEqual(D(c.set_virtual_total(0)['virtual']['combined_added']),D(20))
   c.close(False)
 def test_nodes_and_integer_rounding(self):
  s=Summary()
  for _ in range(20):s.record('P',-15)
  v=s.view();self.assertEqual(v['target'],'1100');self.assertEqual(legacy(v),'70');self.assertTrue(v['dynamic'])
  s.record('B',D('14.25'));s.record('P',-15);self.assertEqual(s.target,D(1100))
  doubled=Summary(goal=D(2000))
  for _ in range(20):doubled.record('P',-30)
  self.assertEqual(doubled.target,D(2100));self.assertEqual(legacy(doubled.view()),'135')
  self.assertEqual(goal_nodes(D(2000)),((5,D(20)),(10,D(40)),(15,D(140)),(20,D(1900))))
  self.assertEqual(goal_nodes(D(1000)),((5,D(10)),(10,D(20)),(15,D(70)),(20,D(1000))))
  self.assertEqual(doubled.view()['distribution'][-1]['cumulative'],'2100.00')
 def test_smaller_inputs_do_not_go_negative(self):
  nodes=goal_nodes(D(1500));self.assertEqual([a for _,a in nodes],[D(15),D(30),D(105),D(1425)])
  self.assertEqual(sum((a for _,a in nodes),D(0)),D(1575))
  self.assertTrue(all(a>=0 for _,a in goal_nodes(D(20))))
 def test_ten_losing_hands_and_virtual_only_restart(self):
  c=boot(tempfile.mkdtemp())
  c.modification.set('current.goal','2000')
  for _ in range(10):c.record('P',50)
  view=c.snapshot()
  mod=view['modification']['current']
  self.assertEqual(view['state']['F'],-10)
  self.assertEqual(D(mod['real']),D(-500))
  self.assertEqual(D(mod['target']),D(60)) # 20 + 40 from goal 2000
  self.assertEqual(legacy(mod),'56')
  self.assertTrue(mod['dynamic'])
  self.assertEqual(D(mod['auto_target']),D(60))
  self.assertEqual(D(mod['manual_target']),D(0))
  self.assertEqual(D(view['funds']),D(1500))
  # Manually add 50; this and the automatic 60 must both be counted.
  c.append_virtual(50)
  v=c.snapshot()['modification']['current']
  self.assertEqual(D(v['target']),D(110))
  self.assertEqual(D(v['manual_target']),D(50))
  self.assertEqual(D(v['auto_target']),D(60))
  self.assertEqual(legacy(v),'61')
  self.assertTrue(v['dynamic'])
  self.assertEqual(D(c.snapshot()['funds']),D(1500))
  # A virtual-only reset still leaves actual losses and accrued automatic steps.
  c.reset_virtual()
  reset=c.snapshot()['modification']['current']
  self.assertEqual(D(reset['real']),D(0)) # virtual-only P/L is reset
  self.assertEqual(D(reset['real_for_average']),D(-500)) # actual casino losses remain
  self.assertEqual(D(reset['target']),D(0))
  self.assertEqual(D(reset['auto_target']),D(60))
  self.assertEqual(D(reset['manual_target']),D(0))
  self.assertEqual(D(c.snapshot()['virtual']['profit']),D(0))
  self.assertEqual(legacy(reset),'56')
  c.append_virtual(50)
  view=c.snapshot();mod=view['modification']['current']
  self.assertEqual(D(mod['real']),D(0))
  self.assertEqual(D(mod['real_for_average']),D(-500))
  self.assertEqual(D(mod['target']),D(50))
  self.assertEqual(D(mod['manual_target']),D(50))
  self.assertEqual(D(mod['auto_target']),D(60))
  self.assertEqual(mod['diff'],-10)
  self.assertEqual(legacy(mod),'61')
  self.assertTrue(mod['dynamic'])
  self.assertEqual(D(view['funds']),D(1500))
  # Already reached 5/10 stages must not automatically charge again.
  c.record('P',50)
  self.assertEqual(D(c.snapshot()['modification']['current']['target']),D(50))
  self.assertEqual(D(c.snapshot()['modification']['current']['auto_target']),D(60))
  c.close(False)
 def test_62_loss_auto_goal_visible_after_virtual_only_reset(self):
  root=tempfile.mkdtemp();c=boot(root)
  c.set_initial(8000)
  c.modification.set('current.goal','1000')
  amounts=[D('0.10'),D('3286'),D('25')]+[D('0.10')]*59
  self.assertEqual(len(amounts),62)
  for bet in amounts:c.record('P',str(bet))
  v=c.snapshot()
  self.assertEqual(D(v['funds']),D('4683.00'))
  self.assertEqual(v['state']['F'],-62)
  self.assertEqual(D(v['modification']['current']['real_for_average']),D('-3317.00'))
  self.assertEqual(D(v['virtual']['auto_added']),D(1100))
  self.assertEqual(D(v['virtual']['manual_added']),D(0))
  self.assertEqual(D(v['virtual']['combined_added']),D(1100))
  self.assertEqual(D(v['virtual']['combined_assets']),D(3583))
  self.assertEqual(legacy(v['modification']['current']),'71')
  self.assertTrue(v['modification']['current']['dynamic'])
  self.assertEqual([x['addition'] for x in v['virtual']['auto_stage_rows']],['10','20','70','1000'])
  self.assertEqual([x['cumulative'] for x in v['virtual']['auto_stage_rows']],['10','30','100','1100'])
  self.assertTrue(all(x['completed'] for x in v['virtual']['auto_stage_rows']))
  self.assertEqual(len(c.virtual.rows()),0) # no duplicate automatic DB entries
  c.reset_virtual()
  v=c.snapshot()
  self.assertEqual(D(v['virtual']['target']),D(0))
  self.assertEqual(D(v['virtual']['profit']),D(0))
  self.assertEqual(D(v['virtual']['auto_added']),D(1100))
  self.assertEqual(D(v['virtual']['combined_assets']),D(3583))
  self.assertEqual(D(v['funds']),D(4683))
  self.assertEqual(legacy(v['modification']['current']),'71')
  # The user's manual entry must add once, not once in each panel.
  c.append_virtual(200)
  v=c.snapshot()
  self.assertEqual(D(v['virtual']['manual_added']),D(200))
  self.assertEqual(D(v['virtual']['auto_added']),D(1100))
  self.assertEqual(D(v['virtual']['combined_added']),D(1300))
  self.assertEqual(D(v['virtual']['combined_assets']),D(3383))
  self.assertEqual(legacy(v['modification']['current']),'74')
  self.assertTrue(v['modification']['current']['dynamic'])
  self.assertEqual(D(v['funds']),D(4683))
  c.set_virtual_total(200)
  self.assertEqual(D(c.snapshot()['virtual']['combined_added']),D(1300)) # no second manual entry
  c.modification.set('current.goal','2000')
  v=c.snapshot()
  self.assertEqual(D(v['virtual']['auto_added']),D(2100))
  self.assertEqual(D(v['virtual']['manual_added']),D(200))
  self.assertEqual(D(v['virtual']['combined_added']),D(2300))
  self.assertEqual(D(v['funds']),D(4683))
  c.modification.set('current.goal','1000')
  self.assertEqual(D(c.snapshot()['virtual']['auto_added']),D(1100))
  self.assertEqual(D(c.snapshot()['virtual']['combined_added']),D(1300))
  c.set_virtual_total(0)
  v=c.snapshot()
  self.assertEqual(D(v['virtual']['auto_added']),D(1100))
  self.assertEqual(D(v['virtual']['manual_added']),D(0))
  self.assertEqual(D(v['virtual']['combined_added']),D(1100))
  self.assertEqual(D(v['funds']),D(4683))
  c.close(False)
  c=boot(root)
  self.assertEqual(D(c.snapshot()['virtual']['auto_added']),D(1100))
  self.assertEqual(D(c.snapshot()['funds']),D(4683))
  c.close(False)
 def test_direction(self):
  self.assertEqual(net('B',100,'B'),D(95));self.assertEqual(net('P',100,'P'),D(100));self.assertEqual(net('B',100,'P'),D(-100))
 def test_repeated_peak(self):
  s=Summary()
  for r in 'BBP BPP'.replace(' ',''):s.record(r,0)
  self.assertEqual([(x['peak'],x['to_peak'],x['to_zero']) for x in s.returns],[(2,2,4),(2,4,2)])
 def test_money_boundary_is_not_bp_zero(self):
  s=Summary();s.record('P',-100);s.virtual(200);s.record('B',95)
  self.assertEqual(len(s.returns),1);self.assertEqual(len(s.money_rounds),0);self.assertEqual(s.money_peak,D(100))
  s.record('B',305);self.assertEqual(s.money_rounds[0]['max_assets'],'100')
 def test_clock(self):
  for n,h,m in [(1050,10,'30'),(1500,15,'0'),(1540,15,'24')]:
   t=duration(n,100);self.assertEqual((t['hours'],t['minutes']),(h,m))
  self.assertEqual(duration(1100,110)['hours'],10)
 def test_persistence_and_independent_parameters(self):
  root=tempfile.mkdtemp();c=boot(root)
  c.modification.set('history.goal','2000')
  for _ in range(20):v=c.record('P',15)
  self.assertEqual(v['modification']['current']['target'],'1100');self.assertEqual(D(v['modification']['history']['target']),D(2100));self.assertEqual(D(v['funds']),D(1700))
  c.modification.set('current.goal','2000')
  self.assertEqual(D(c.snapshot()['modification']['current']['target']),D(2100))
  self.assertEqual(D(c.snapshot()['funds']),D(1700))
  c.modification.set('current.goal','1000')
  self.assertEqual(D(c.snapshot()['modification']['current']['target']),D(1100))
  c.modification.set('clock.rate','100');c.modification.finish_clock();c.record('B',100)
  clock=c.snapshot()['modification']['clock'];self.assertEqual([x['count'] for x in clock],[1,20])
  c.modification.set('clock.rate','110');self.assertEqual(c.snapshot()['modification']['clock'][1]['rate'],'100')
  c.close(False);c=boot(root);self.assertEqual(c.snapshot()['modification']['clock'][0]['count'],1);self.assertEqual(c.modification.interval(1,20)['profit'],'-300');c.close(False)
 def test_wage_losses_and_stages(self):
  c=boot(tempfile.mkdtemp());c.record('P',100);c.modification.set('wage.rate','100');c.record('B',100)
  self.assertIsNone(c.snapshot()['modification']['wage_total']['hourly'])
  c.modification.set('wage.rate','90');c.record('B',100)
  v=c.snapshot()['modification'];self.assertEqual([x['count'] for x in v['wages']],[2,1]);self.assertEqual(v['wage_total']['profit'],'90.00');c.close(False)
if __name__=='__main__':unittest.main()

