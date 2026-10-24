import unittest,random,sys
from pathlib import Path
from decimal import Decimal as D
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'core'))
from target_progression import build_plan,live_advice
class Properties(unittest.TestCase):
    def test_one_thousand_goals_and_mixed_signed_profit_states(self):
        rng=random.Random(81858106185)
        for _ in range(1000):
            goal=D(rng.randrange(10000,500001))/100;p=build_plan(goal)
            deficit=rng.randrange(3,26);peak=rng.randrange(min(20,deficit),21)
            real_cents=rng.randrange(-500000,100000);manual=D(rng.randrange(0,10001))/100
            state={'F':-deficit,'L':str(D(real_cents)/100)};before=state.copy()
            advice=live_advice(state,goal,peak,manual)
            target=int(advice['effective_target']*100);gap=max(0,target-real_cents)
            net_per_win=(gap+deficit-1)//deficit
            # Integer-cent oracle: floor((95*stake+50)/100) >= net_per_win.
            required=max(0,(100*net_per_win-50+94)//95)
            cap=int(p['baseline_recovery']*100);stake=min(required,cap)
            self.assertEqual(int(advice['stake']*100),stake)
            self.assertEqual(state,before)
            self.assertEqual(sum(r['added'] for r in p['rows']),goal)
            self.assertTrue(all(r['added']>0 for r in p['rows'][2:]))
            actual_net=((95*stake+50)//100)*deficit+real_cents
            self.assertEqual('无法达到' in advice['status'],actual_net<target)
if __name__=='__main__':unittest.main()
