"""P215: 只打闲 buy points are the exact mirror of 只打庄 buy points."""
import random
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'core')]

import signal_mirror  # noqa: E402
from app_controller import Controller  # noqa: E402

FLIP = {'B': 'P', 'P': 'B'}


def road(seed=7, hands=400):
    rnd = random.Random(seed)
    return [rnd.choice('BBBBBBPPPPP') for _ in range(hands)]


def play(folder, results, direction, mirrored):
    with patch.object(signal_mirror, 'MIRRORED', mirrored):
        c = Controller(folder)
        with c.ledger.store.db:
            c.ledger.store.db.execute(
                "UPDATE modification_settings SET value=? WHERE key='direction'", (direction,))
        c.modification.cache = c.modification.replay = None
        try:
            for i, r in enumerate(results):
                c.record(r, '0.2' if i % 37 == 5 else str(40 + (i % 3) * 40),
                         entry_rules_206=True)
            return (c.six_model_snapshot(), c.strength_snapshot(len(results)),
                    c.three_bead_page()['groups'] if 'groups' in c.three_bead_page() else c.three_bead_page(),
                    c.kline_read()['symbols'])
        finally:
            c.close(False)


class PlayerMirrorTest(unittest.TestCase):
    def test_player_edition_signals_equal_banker_signals_on_mirrored_road(self):
        results = road()
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as a, \
                tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as b:
            banker = play(a, results, 'B', False)
            player = play(b, [FLIP[r] for r in results], 'P', True)
        six_b, strength_b, bead_b, kline_b = banker
        six_p, strength_p, bead_p, kline_p = player
        self.assertEqual(kline_p, kline_b)
        self.assertEqual(strength_p, strength_b)
        self.assertEqual(six_p, six_b)
        drop = lambda v: {k: x for k, x in v.items() if k != 'latest_event_id'} if isinstance(v, dict) else v
        self.assertEqual(drop(bead_p), drop(bead_b))

    def test_mirror_text_and_symbols(self):
        with patch.object(signal_mirror, 'MIRRORED', True):
            self.assertEqual(signal_mirror.mirror_text('三珠路买庄｜闲转庄'), '三珠路买闲｜庄转闲')
            self.assertEqual(signal_mirror.signal_symbol('B'), 'P')
            self.assertEqual(signal_mirror.signal_direction('P'), 'B')
        with patch.object(signal_mirror, 'MIRRORED', False):
            self.assertEqual(signal_mirror.mirror_text('三珠路买庄'), '三珠路买庄')
            self.assertEqual(signal_mirror.signal_symbol('B'), 'B')

    def test_player_code_hole_counts_player_as_win(self):
        import code_hole_169 as code_hole
        import edition
        view = dict(active=True, banker=4, player=1, net='-300')
        with patch.object(edition, 'DIRECTION', 'P'):
            p = code_hole.projection(view, '100')
        # 闲 1 win, 庄 4 losses: three net losing hands, theory 300, gap 0.
        self.assertEqual(p['wins'], 1)
        self.assertEqual(p['losses'], 4)
        self.assertEqual(p['net_losses'], 3)
        self.assertEqual(p['result'], 0)


if __name__ == '__main__':
    unittest.main()
