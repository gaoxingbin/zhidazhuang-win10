"""Reproduce Player backup rejection without real user data."""
from pathlib import Path
from decimal import Decimal
import json, sqlite3, sys, tempfile, unittest
from unittest.mock import patch
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'core')]
from desktop_app import boot
from health_check import check_database
from backup_core import restore


class PlayerVirtualReset(unittest.TestCase):
    def controller(self, root, direction):
        with patch('edition.DIRECTION', direction):
            return boot(root)

    def test_reset_delete_and_zero_backup_reopen_restore(self):
        for direction in ('B', 'P'):
            for operation in ('reset', 'delete', 'revise_delete', 'zero'):
                with self.subTest(direction=direction, operation=operation), tempfile.TemporaryDirectory() as root:
                    c = self.controller(root, direction)
                    try:
                        for result in ('P', 'P', 'P', 'B'):
                            c.record(result, 15)
                        before = c.snapshot()
                        self.assertEqual(Decimal(before['funds']), Decimal('2030') if direction == 'P' else Decimal('1969.25'))
                        c.append_virtual(100, 'manual-100')
                        if operation == 'reset':
                            c.reset_virtual()
                        elif operation == 'delete':
                            c.remove_virtual_entries(['manual-100'])
                        elif operation == 'revise_delete':
                            c.revise_virtual('manual-100', None)
                        else:
                            c.set_virtual_total(0)
                        after = c.snapshot()
                        self.assertEqual(Decimal(after['virtual']['target']), 0)
                        self.assertEqual((after['funds'], after['state']), (before['funds'], before['state']))
                        self.assertEqual(c.self_check(True)['status'], 'passed')
                        archive = c.backup_now()
                        expected = after['virtual']
                        c.close(False)
                        c.workspace.audit.close()
                        c = self.controller(root, direction)
                        self.assertEqual(c.snapshot()['virtual'], expected)
                        c.close(False)
                        c.workspace.restore_backup(archive['path'])
                        c.workspace.audit.close()
                        c = self.controller(root, direction)
                        self.assertEqual(c.snapshot()['virtual'], expected)
                        self.assertEqual(c.self_check(True)['status'], 'passed')
                    finally:
                        if not c.closed:
                            c.close(False)
                        c.workspace.audit.close()

    def test_mixed_history_and_corruption_still_rejected(self):
        with tempfile.TemporaryDirectory() as root:
            c = self.controller(root, 'P')
            try:
                # The original engine defaults absent _direction to Banker.
                c.ledger.record('legacy', {'a': 'B', 'b': 15})
                c.record('P', 15)
                c.record('B', 15)
                self.assertEqual(c.self_check(True)['status'], 'passed')
                archive = c.backup_now()
            finally:
                c.close(False)
                c.workspace.audit.close()
            for mutation in ('wrong_profit', 'invalid_direction'):
                with self.subTest(mutation=mutation):
                    copy = Path(root) / (mutation + '.sqlite')
                    restore(archive['path'], copy)
                    db = sqlite3.connect(copy)
                    row = db.execute('SELECT id,payload,state FROM events ORDER BY id DESC LIMIT 1').fetchone()
                    payload, state = json.loads(row[1]), json.loads(row[2])
                    if mutation == 'wrong_profit':
                        state['D'] = '14.25'
                    else:
                        payload['_direction'] = 'invalid'
                    with db:
                        db.execute('UPDATE events SET payload=?,state=? WHERE id=?', (json.dumps(payload), json.dumps(state), row[0]))
                    db.close()
                    self.assertEqual(check_database(copy)['status'], 'failed')


if __name__ == '__main__':
    unittest.main()
