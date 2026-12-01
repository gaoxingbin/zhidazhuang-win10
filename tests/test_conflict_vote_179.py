import itertools
import unittest
from conflict_vote_179 import choose, ConflictVotes, resolved_captions, PREFIX


class ConflictVote179Tests(unittest.TestCase):
    def test_all_81_color_combinations(self):
        for s, f, c, l in itertools.product((-1, 0, 1), repeat=4):
            expected = s if s != 0 and s == f else (
                1 if sum(x == 1 for x in (f, c, l)) >= 2 else
                -1 if sum(x == -1 for x in (f, c, l)) >= 2 else 0)
            self.assertEqual(choose(s, f, c, l), expected, (s,f,c,l))

    def test_priority_and_neutral(self):
        self.assertEqual(choose(1,1,-1,-1),1)
        self.assertEqual(choose(-1,-1,1,1),-1)
        self.assertEqual(choose(-1,1,1,-1),1)
        self.assertEqual(choose(1,-1,1,-1),-1)
        self.assertEqual(choose(0,0,1,1),1)
        self.assertEqual(choose(1,-1,0,1),0)
        self.assertEqual(choose(0,0,0,0),0)

    def test_same_colors_as_real_dashboard_and_replay(self):
        t = ConflictVotes()
        b = dict(results=b"B"*60,double_signal=1,fusion_signal=-1)
        self.assertEqual(t.read(b),(1,1,1,1))
        self.assertEqual(t.read(b,"85版"),(-1,1,1,1))
        p = dict(results=b"P"*60,double_signal=-1)
        self.assertEqual(t.read(p),(-1,1,1,-1))
        self.assertEqual(t.read(p),ConflictVotes().read(p))
        self.assertEqual(t.read(dict(results=b"BP",double_signal=0)),(0,0,0,0))
        self.assertIsNone(t.read({}))

    def test_captions_only_when_actual_conflict(self):
        bank = PREFIX+"买庄 二加一 100"
        player = "闲图形1 买闲 65"
        self.assertEqual(resolved_captions(bank,player,(1,1,-1,-1)),
                         (PREFIX+"选择买庄｜买庄 二加一 100",""))
        self.assertEqual(resolved_captions(bank,player,(1,-1,-1,1)),
                         ("",PREFIX+"选择买闲｜"+player))
        self.assertEqual(resolved_captions(bank,player,(1,-1,0,1)),
                         (PREFIX+"待确认｜买庄 二加一 100",player))
        self.assertEqual(resolved_captions(bank,player,None),(bank,player))
        self.assertEqual(resolved_captions("买庄 二加一 100","",(-1,-1,-1,-1)),
                         ("买庄 二加一 100",""))
        self.assertEqual(resolved_captions("",player,(1,1,1,1)),("",player))

    def test_live_presenter_does_not_change_actual_ledger_direction(self):
        import tempfile
        from types import SimpleNamespace
        from test_entry_source_155 import presenter, state, Var
        with tempfile.TemporaryDirectory() as folder:
            ui=presenter(folder)
            ui.compact_bank_caption=Var()
            ui.compact_player_caption=Var()
            # Long Player run keeps both indicators red. End with only one
            # Player so the 205 filter admits the pre-existing Banker cue.
            ui.app.view={"strength":dict(count=60,results=b"P"*58+b"BP",double_signal=-1)}
            s=state(count=60,player_pat_signal=True,casino_rolling_matches=(("P","BPB"),))
            ui.update(s)
            self.assertIn("选择买庄",ui.compact_bank_caption.get())
            self.assertEqual(ui.compact_player_caption.get(),"")
            actual=ui.app.bet.get()
            self.assertEqual(ui.app.direction.get(),"庄")
            # Force a synthetic vote of blue to verify only visible advisory
            # changes; the production history calculation is tested above.
            ui._conflict_votes=SimpleNamespace(read=lambda *args: (-1,-1,1,1))
            ui.refresh_dual_caption()
            self.assertIn("选择买闲",ui.compact_player_caption.get())
            self.assertEqual(ui.compact_bank_caption.get(),"")
            self.assertEqual(ui.app.bet.get(),actual)
            self.assertEqual(ui.app.direction.get(),"庄")
