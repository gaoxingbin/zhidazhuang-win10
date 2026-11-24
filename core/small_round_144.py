"""B144: local, read-only statistics over committed BP events.
The only write is the independent small-round start marker, never the ledger.
"""
import json
from decimal import Decimal
from pathlib import Path
from upgrade_core import atomic_json

def summarize(rows, initial):
    hands = banker = player = wins = losses = zero = 0
    gained = lost = Decimal(0)
    for payload, state in rows:
        p, s = json.loads(payload), json.loads(state)
        result = p.get('a')
        if result not in ('B','P'):
            continue
        hands += 1
        banker += result == 'B'
        player += result == 'P'
        profit = Decimal(str(s['D']))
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
                initial=str(initial))

class SmallRound:
    def __init__(self, root):
        self.path = Path(root)/'small-round-144.json'

    def restart(self, db, count, funds, revision):
        marker = dict(count=int(count), initial=str(funds), revision=list(revision))
        atomic_json(self.path, marker)
        return self.view(db, count, funds, revision)

    def view(self, db, count, funds, revision):
        try:
            if not self.path.exists():
                return dict(summarize((), funds), status='未启动：点击重启', active=False)
            marker = json.loads(self.path.read_text(encoding='utf-8'))
            start = int(marker['count'])
            initial = Decimal(marker['initial'])
            if marker['revision'] != list(revision) or not 0 <= start <= count:
                return dict(summarize((), initial), status='历史已变更，请重启小回合', active=False)
            rows = db.execute(
                'SELECT payload,state FROM events WHERE valid=1 AND global_count>? AND global_count<=? ORDER BY global_count,id',
                (start,count))
            return dict(summarize(rows, initial), status='统计中', active=True,
                        start_count=start, account_assets=str(funds))
        except (OSError, ValueError, KeyError, TypeError, ArithmeticError) as exc:
            return dict(summarize((), funds), status='小回合读取失败，请重启', active=False)
