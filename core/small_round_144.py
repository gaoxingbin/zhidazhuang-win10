"""B144: local, read-only statistics over committed BP events.
The only write is the independent small-round start marker, never the ledger.
"""
import json
import sqlite3
from decimal import Decimal
from pathlib import Path
from upgrade_core import atomic_json

def summarize(rows, initial):
    hands = banker = player = wins = losses = zero = 0
    gained = lost = Decimal(0)
    stake_sum = Decimal(0)
    stake_hands = 0
    stake_complete = True
    for payload, state in rows:
        p, s = json.loads(payload), json.loads(state)
        result = p.get('a')
        if result not in ('B','P'):
            continue
        hands += 1
        banker += result == 'B'
        player += result == 'P'
        profit = Decimal(str(s['D']))
        # B169: nominal settled stakes, solely for the independent code-hole display.
        if profit != 0:
            try:
                nominal = Decimal(str(p['b']))
                if not nominal.is_finite() or nominal <= 0:
                    raise ValueError('invalid nominal stake')
                stake_sum += nominal
                stake_hands += 1
            except (KeyError, ValueError, TypeError, ArithmeticError):
                stake_complete = False
        if profit > 0:
            wins += 1
            gained += profit
        elif profit < 0:
            losses += 1
            lost -= profit
        else:
            zero += 1
    net = gained-lost
    actual = wins+losses
    return dict(hands=hands, banker=banker, player=player, wins=wins, losses=losses,
                zero=zero, gained=str(gained), lost=str(lost), net=str(net),
                win_rate=str(Decimal(wins)*100/actual if actual else 0),
                loss_rate=str(Decimal(losses)*100/actual if actual else 0),
                banker_rate=str(Decimal(banker)*100/hands if hands else 0),
                player_rate=str(Decimal(player)*100/hands if hands else 0),
                avg_net_loss=str(max(Decimal(0),-net)/hands if hands else 0),
                avg_losing_hand=str(lost/losses if losses else 0),
                initial=str(initial), code_hole_stake_sum=str(stake_sum),
                code_hole_stake_hands=stake_hands, code_hole_complete=stake_complete)

def _anchor(db, count):
    # The stable request ID survives staged corrections and renumbering.
    if count == 0:
        return None
    row = db.execute(
        'SELECT request_id,state FROM events WHERE valid=1 AND global_count=? ORDER BY id DESC LIMIT 1',
        (count,)).fetchone()
    if row is None:
        raise ValueError('missing start event')
    return {'request':row[0], 'balance_delta':_balance_delta(row[1])}

def _balance_delta(raw):
    s = json.loads(raw)
    return str(Decimal(str(s['L'])) + Decimal(str(s['V'])))

class SmallRound:
    def __init__(self, root):
        self.path = Path(root)/'small-round-144.json'

    def restart(self, db, count, funds, revision):
        previous = self.view(db, count, funds, revision)
        cumulative = self.cumulative_profit()
        if previous['active']:
            cumulative += Decimal(previous['net'])
        marker = dict(count=int(count), initial=str(funds), revision=list(revision),
                      cumulative_profit=str(cumulative),
                      anchor=_anchor(db,int(count)))
        last_adjustment = db.execute(
            "SELECT request_id FROM events WHERE valid=0 AND json_extract(payload,'$._quick_result')=1 ORDER BY id DESC LIMIT 1"
        ).fetchone()
        marker['last_adjustment'] = last_adjustment[0] if last_adjustment else None
        atomic_json(self.path, marker)
        return self.view(db, count, funds, revision)

    def cumulative_profit(self):
        try:
            value = Decimal(self._read_marker().get('cumulative_profit', '0'))
            return value if value.is_finite() else Decimal(0)
        except (FileNotFoundError, ValueError, TypeError, AttributeError, ArithmeticError):
            return Decimal(0)

    def _read_marker(self):
        return json.loads(self.path.read_text(encoding='utf-8'))

    def clear_cumulative_profit(self):
        try:
            marker = self._read_marker()
        except FileNotFoundError:
            return '0'
        atomic_json(self.path, dict(marker, cumulative_profit='0'))
        return '0'

    def _recover(self, db, marker, revision, count):
        old_revision = marker['revision']
        start = int(marker['count'])
        if 'anchor' in marker:
            anchor = marker['anchor']
        elif start == 0:
            anchor = None
        elif old_revision == list(revision):
            anchor = _anchor(db,start)
        else:
            # Legacy markers stored the exact previous database path.
            # Read it only if still present; never create or modify it.
            old = Path(old_revision[0]).resolve()
            if not old.is_file() or str(old) == str(Path(revision[0]).resolve()):
                return None
            connection = sqlite3.connect(old.as_uri()+'?mode=ro',uri=True)
            try:
                anchor = _anchor(connection,start)
            finally:
                connection.close()
        initial = Decimal(marker['initial'])
        if old_revision != list(revision):
            if anchor is not None:
                row = db.execute('SELECT global_count,state,valid FROM events WHERE request_id=?',
                                 (anchor['request'],)).fetchone()
                if not row or not row[2]:
                    return None
                start = int(row[0])
                new_delta = _balance_delta(row[1])
                initial += Decimal(new_delta)-Decimal(anchor['balance_delta'])
                anchor = dict(anchor,balance_delta=new_delta)
            elif start != 0:
                return None
        if not 0 <= start <= count:
            return None
        updated = dict(marker,count=start,initial=str(initial),revision=list(revision),anchor=anchor)
        if updated != marker:
            atomic_json(self.path,updated)
        return updated

    def view(self, db, count, funds, revision):
        try:
            if not self.path.exists():
                return dict(summarize((), funds), status='未启动：点击重启', active=False)
            marker = json.loads(self.path.read_text(encoding='utf-8'))
            original_initial = Decimal(marker['initial'])
            try:
                marker = self._recover(db,marker,revision,count)
            except (OSError, ValueError, KeyError, TypeError, ArithmeticError, sqlite3.Error):
                marker = None
            if marker is None:
                # Do not fabricate statistics or erase a prior starting point.
                return dict(summarize((), original_initial), account_assets=str(funds),
                            status='无法核实小回合起点，请核对历史或重启', active=False)
            start = int(marker['count'])
            initial = Decimal(marker['initial'])
            rows = db.execute(
                'SELECT payload,state FROM events WHERE valid=1 AND global_count>? AND global_count<=? ORDER BY global_count,id',
                (start,count))
            stats = summarize(rows, initial)
            last_adjustment = marker.get('last_adjustment')
            anchor = db.execute('SELECT id FROM events WHERE request_id=?', (last_adjustment,)).fetchone()
            adjustments = db.execute(
                "SELECT payload FROM events WHERE id>? AND valid=0 AND global_count>=? AND json_extract(payload,'$._quick_result')=1",
                (anchor[0] if anchor else 0, start))
            net = Decimal(stats['net']) + sum(
                (Decimal(str(json.loads(raw)['u'])) for raw, in adjustments), Decimal(0))
            stats['net'] = str(net)
            stats['avg_net_loss'] = str(max(Decimal(0), -net)/stats['hands'] if stats['hands'] else 0)
            return dict(stats, status='统计中', active=True,
                        cumulative_profit=marker.get('cumulative_profit', '0'),
                        start_count=start, account_assets=str(funds))
        except (OSError, ValueError, KeyError, TypeError, ArithmeticError, sqlite3.Error):
            return dict(summarize((), funds), account_assets=str(funds), status='小回合读取失败，请核对历史或重启', active=False)
