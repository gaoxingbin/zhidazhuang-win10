"""Independent settlement checks for the newly authorized reconstructed plan."""
import unittest
from decimal import Decimal as D, ROUND_HALF_UP
from weighted_loss_plan import plan

class PlanningTests(unittest.TestCase):
    def test_baseline_full_path_and_every_positive_addition(self):
        p=plan('1061.85');self.assertEqual(len(p['rows']),20)
        self.assertEqual([x['stake'] for x in p['rows'][:3]],[D('15')]*3)
        self.assertEqual(p['rows'][3]['stake'],D('16.95'))
        loss=D(0);virtual=D(0);adds=[]
        for row in p['rows']:
            loss+=row['stake'];virtual+=row['added']
            self.assertEqual(row['loss_total'],loss);self.assertEqual(row['virtual_total'],virtual)
            if row['hand']>=3:
                self.assertGreater(row['added'],0);adds.append(row['added'])
        self.assertEqual(adds,sorted(adds))
        self.assertEqual(loss,D('458.15'));self.assertEqual(virtual,D('1061.85'))
        self.assertEqual(p['recovery'],D('80'))
        net=(D('80')*D('.95')).quantize(D('.01'),rounding=ROUND_HALF_UP)*20-loss
        self.assertEqual(net,D('1061.85'));self.assertEqual(p['cap_net_if_all_win'],net)
    def test_every_prefix_can_recover_its_net_target_without_double_commission(self):
        p=plan('1061.85')
        for i,row in enumerate(p['rows'][2:],3):
            stake=p['rows'][i]['stake'] if i<20 else p['recovery']
            win=(stake*D('.95')).quantize(D('.01'),rounding=ROUND_HALF_UP)
            self.assertGreaterEqual(win*i-row['loss_total'],row['virtual_total'])
            if stake>D(0):
                below=((stake-D('.01'))*D('.95')).quantize(D('.01'),rounding=ROUND_HALF_UP)
                self.assertLess(below*i-row['loss_total'],row['virtual_total'])
    def test_scaling_uses_shown_cents_and_never_exceeds_cap(self):
        for goal in ('2000','3000','4000','5000'):
            p=plan(goal);virtual=D(0)
            for row in p['rows']:
                virtual+=row['added'];self.assertEqual(virtual,row['virtual_total'])
            self.assertEqual(virtual,D(goal));self.assertLessEqual(p['recovery'],p['baseline_recovery'])
    def test_planning_target_uses_same_input_guard_as_main_preview(self):
        from twenty_hand_target import scale_reference
        for bad in ('0.01','0.35','2000.001','1.000','NaN','Infinity','-1'):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):scale_reference(bad)
                with self.assertRaises(ValueError):plan(bad)
        for valid in ('0.36','1061.85','2000','3000','4000','5000'):
            with self.subTest(valid=valid):
                result=plan(valid);checked=scale_reference(valid)
                self.assertEqual(result['target'],checked['target'])
                self.assertEqual(result['factor'],checked['ratio'])
                self.assertFalse(result['approved_for_betting'])
        tiny=plan('0.36');self.assertTrue(all(r['added']>0 for r in tiny['rows'][2:]))
        self.assertTrue(all(r['stake']<=tiny['baseline_recovery'] for r in tiny['rows']))

    def test_invalid_or_unrepresentably_small_goals(self):
        for goal in ('0','-5','NaN','Infinity','0.001'):
            with self.assertRaises(ValueError):plan(goal)

if __name__=='__main__':unittest.main()
