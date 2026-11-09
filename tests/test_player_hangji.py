"""Rule-switching regression tests for the isolated only-player edition."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
from player_hangji import PlayerState, PlayerHistoryReader
import sqlite3, json


def run(cards):
    s = PlayerState()
    for c in cards:
        s.observe(c)
    return s


def stake(s):
    return s.suggestion('100', True)['stake']

# Only P is the target. B means actual banker and P actual player.
a = run('PBP')
assert a.mode == 'alternate' and stake(a) == '0.1'
a.observe('B')
assert a.mode == 'alternate' and stake(a) == '130'
a.observe('P')
assert a.mode == 'alternate' and stake(a) == '0.1'
# P-B-P-P breaks single-jump: fourth was small, NEXT is dynamic.
a = run('PBPP')
assert a.mode == 'normal' and stake(a) == '130'
# Normal consecutive P -> one B (previous stake unchanged) -> small NEXT.
a = run('PPB')
assert a.mode == 'wait' and stake(a) == '0.1'
a.observe('P')
assert a.mode == 'alternate' and stake(a) == '0.1'
# Two B in a row break alternation into small waiting.
a = run('PBPBB')
assert a.mode == 'wait' and stake(a) == '0.1'
# Four separated P trigger small lock, overriding ordinary alternation.
a = run('BPBPBPBP')
assert a.single_players == 4 and a.mode == 'locked' and stake(a) == '0.1'
for c in 'BBBPBBPBB':
    a.observe(c)
    assert a.mode == 'locked' and stake(a) == '0.1'
a.observe('P')
assert a.mode == 'locked' and stake(a) == '0.1'
a.observe('P')
assert a.mode == 'normal' and stake(a) == '130'
# Natural hand #21 is NOT the 20-deficit virtual layout threshold.
assert run('PBP').suggestion('100', False)['stake'] is None
assert run('PP').suggestion('23.4', True)['stake'] == '30'
assert run('PBP').suggestion('100', True)['stake'] == '0.1'
assert run('PP').suggestion(None, True)['stake'] is None
assert run('PP').suggestion('0.01', True)['stake'] == '0.1'

# Read-only ledger replay; incremental new hands and corrected/revised history.
db = sqlite3.connect(':memory:')
db.execute('CREATE TABLE configuration(key TEXT PRIMARY KEY,value TEXT)')
db.execute('CREATE TABLE events(id INTEGER PRIMARY KEY, state TEXT, valid INTEGER)')
for i,c in enumerate('PBP',1):
    db.execute('INSERT INTO events VALUES(?,?,1)', (i, json.dumps({'E':c})))
r = PlayerHistoryReader(db)
ready = {'reached':[5,10,15,20], 'average_exact':'100'}
assert r.view(ready)['stake'] == '0.1'
assert r.view(ready)['hands'] == 3
db.execute('INSERT INTO events VALUES(4,?,1)', (json.dumps({'E':'B'}),))
assert r.view(ready)['stake'] == '130'
db.execute('UPDATE events SET state=? WHERE id=4', (json.dumps({'E':'P'}),))
db.execute("INSERT OR REPLACE INTO configuration VALUES('history.revision','2')")
assert r.view(ready)['mode'] == 'normal'
assert r.view({'reached':[5,10,15], 'average_exact':'100'})['stake'] is None
print('PLAYER_HANGJI_THREE_MODE_SWITCHING_PASSED')
