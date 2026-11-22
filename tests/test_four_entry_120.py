import unittest
from four_entry_120 import FourEntryTracker

class FourEntry120Tests(unittest.TestCase):
    def tracker(self, sequence, stakes=("40","80","160")):
        t = FourEntryTracker(stakes)
        for c in sequence: t.consume(c, 0)
        return t

    def test_jump_continues_and_breaks(self):
        t = self.tracker("PPBPBP")
        self.assertIn("单跳", t.modes())
        t.consume("B")
        self.assertNotIn("单跳", t.modes())
        t.consume("P", 0)
        self.assertIn("单跳", t.modes())
        t.consume("P")
        self.assertNotIn("单跳", t.modes())
        t = self.tracker("PPBPBPBB")
        self.assertNotIn("单跳", t.modes())

    def test_different_references_repeat(self):
        t = self.tracker("PPBPPBBPPBPB")
        self.assertIn("打不同", t.modes())
        t.consume("B")
        self.assertNotIn("打不同", t.modes())
        for c in "PPBPPPB": t.consume(c, 0)
        self.assertIn("打不同", t.modes())

    def test_two_plus_one_repeat(self):
        t = self.tracker("PPBPBPPBBPPBPBPPB")
        self.assertIn("二加一", t.modes())
        t.consume("B")
        self.assertNotIn("二加一", t.modes())
        for c in "PBPBPB": t.consume(c, 0)
        self.assertIn("二加一", t.modes())

    def test_shared_positive_progression_three_and_loss(self):
        t = self.tracker("PPBPBP")
        for amount, next_tier in [("40",1),("80",2),("160",0)]:
            self.assertEqual(t.preview()["stake"], amount)
            t.consume("B")
            self.assertEqual(t.tier,next_tier)
            t.consume("P", 0)
        self.assertEqual(t.completed_wins,1)
        t.consume("B")
        t.consume("P",0)
        t.consume("P")
        self.assertEqual(t.tier,0)

    def test_two_and_sparse_stakes_ties_and_unplaced(self):
        t=self.tracker("PPBPBP",("40","","80"))
        t.consume("T")
        self.assertEqual(t.tier,0)
        t.consume("B",0)
        t.consume("P",0)
        self.assertEqual(t.tier,0)
        t.consume("B")
        t.consume("P",0)
        self.assertEqual(t.preview()["stake"],"80")
        t.consume("B")
        self.assertEqual(t.tier,0)
        self.assertEqual(t.completed_wins,1)

    def test_overlap_is_one_bet(self):
        t=self.tracker("PPBPBP")
        self.assertIn("单跳",t.modes())
        self.assertIn("三珠路",t.modes())
        t.consume("B")
        self.assertEqual(t.bets,1)
        self.assertEqual(t.tier,1)

    def test_seven_modes_on_same_mixed_road(self):
        import random
        from six_model_61 import SixModelTracker
        from pattern_entry_121 import PatternModelTracker, signals, NAMES, display
        rng = random.Random(126)
        t = FourEntryTracker(("40", "80", "160"))
        legacy = SixModelTracker(("40", "80", "160"))
        graph = PatternModelTracker()
        counts = dict.fromkeys(("三珠路", "单跳", "打不同", "二加一") + NAMES, 0)
        prior = set()
        switches = 0
        for s in rng.choices("BP", k=20000):
            t.consume(s, 0)
            legacy.consume(s)
            graph.consume(s)
            four = set(t.modes())
            three = set(signals(t.runs, t.pattern_models))
            self.assertEqual("三珠路" in four, bool(legacy.preview()["pattern"]))
            self.assertEqual(three, set(signals(t.runs, graph)))
            self.assertEqual(t.tier, 0)
            self.assertEqual(t.bets, 0)
            combined = four | three
            for name in combined:
                counts[name] += 1
            if prior and combined and prior != combined:
                switches += 1
            prior = combined
            self.assertEqual(display(three, dict(zip(NAMES, ("200", "40", "160")))),
                             " / ".join(n + " " + v for n, v in zip(NAMES, ("200", "40", "160")) if n in three))
        self.assertTrue(all(counts.values()), counts)
        self.assertGreater(switches, 0)

    def test_different_photo_1739_to_1759(self):
        from pattern_entry_121 import signals, NAMES
        seq = "PBBBPPPB PBBBPBBBPPBPB".replace(" ", "")
        self.assertEqual(len(seq), 21)
        t = FourEntryTracker(("40", "80", "160"))
        for hand, s in enumerate(seq, 1739):
            t.consume(s, 0)
            if hand in (1746, 1748, 1757, 1758):
                self.assertNotIn("打不同", t.modes(), hand)
        self.assertEqual(t.count, 21)
        self.assertIn("打不同", t.modes())
        self.assertEqual(t.preview()["stake"], "40")
        t.consume("P", 0)
        self.assertNotIn("打不同", t.modes())

    def test_different_with_many_multi_groups_and_interleaved_patterns(self):
        from pattern_entry_121 import signals, NAMES
        for groups in (1, 2, 3, 15, 30):
            t = self.tracker("PBP")
            for k in range(groups):
                for s in "B" * (2 + k % 4) + "PP":
                    t.consume(s, 0)
            t.consume("B", 0)
            self.assertNotIn("打不同", t.modes())
            t.consume("P", 0)
            self.assertNotIn("打不同", t.modes())
            t.consume("B", 0)
            self.assertIn("打不同", t.modes(), groups)
            # All three graph recognizers remain identical to a separate
            # direct replay; the four-mode reference may not reset them.
            before = signals(t.runs, t.pattern_models)
            t.consume("T", 0)
            self.assertEqual(before, signals(t.runs, t.pattern_models))
            self.assertIn("打不同", t.modes())
            t.consume("B", 0)
            self.assertNotIn("打不同", t.modes())
        t = self.tracker("PBBPBBPBPB")
        self.assertNotIn("打不同", t.modes())  # initial multi chain lacks preceding singleton

    def test_rolling_all_seven_snapshot_and_switch(self):
        from pattern_entry_121 import signals
        import random
        # Concrete expected examples from frozen rules, not just hit counts.
        cases = (
            ("PPBPBP", "三珠路"),
            ("PPBPBP", "单跳"),
            ("PBBBPPPBPBBBPBBBPPBPB", "打不同"),
            ("PPBPBPPBBPPBPBPPB", "二加一"),
            ("PBBBPBBPBPPPPBBBBBBBBPB", "拍拍连"),
            ("PBPBBBBPBPPPPBBBPB", "单拍连"),
            ("PBBBPPPBBPBBBPBBPP PBP".replace(" ",""), "闲转庄"),
        )
        for seq, name in cases:
            t=self.tracker(seq)
            s=t.preview()
            self.assertIn(name,s["all_models"],(seq,name,s))
            self.assertEqual(s["graph_models"],signals(t.runs,t.pattern_models))
            self.assertEqual(s["all_models"],tuple(s["models"])+s["graph_models"])
            self.assertEqual(t.consume("T",0),s)
        t=self.tracker(cases[2][0])
        self.assertIn("打不同",t.preview()["all_models"])
        s=t.consume("P",0)
        self.assertNotIn("打不同",s["all_models"])
        self.assertIn("单跳",s["all_models"])
        # Rebuild at arbitrary cuts, compare all signals on every next hand.
        road="".join(random.Random(129).choices("BP",k=1500))
        t=FourEntryTracker()
        for n,s in enumerate(road,1):
            v=t.consume(s,0)
            self.assertEqual(v["all_models"],tuple(v["models"])+v["graph_models"])
            if n%37==0:
                copy=self.tracker(road[:n],t.stakes)
                self.assertEqual(v,copy.preview())
            self.assertEqual(t.bets,0)
