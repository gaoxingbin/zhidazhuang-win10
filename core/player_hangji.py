"""Only-player (P) idle-play stake *suggestions*, not casino automation.

Raw ledger B/P symbols are preserved. The advisor reads settled hands and
never places a bet or writes a historical ledger event.
"""
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation
import json

SMALL = Decimal('0.1')
MULTIPLIER = Decimal('1.3')
MODES = {'normal': '正常动态／连闲', 'alternate': '闲庄闲单跳',
         'wait': '0.1观察等待', 'locked': '第四单闲0.1锁定'}


class PlayerState:
    def __init__(self):
        self.mode = 'normal'
        self.previous = None
        self.last = None
        self.streak = 0
        self.single_players = 0
        self.hands = 0

    def observe(self, actual):
        """Observe one *finished* hand; never rewrite the preceding stake."""
        if actual not in ('B', 'P'):
            return
        preceding = self.last
        self.hands += 1
        self.streak = self.streak + 1 if actual == preceding else 1
        if actual == 'P':
            if self.streak >= 2:
                # Second consecutive P settles on its old stake.
                # The *next* hand becomes dynamic, even if locked.
                self.single_players = 0
                self.mode = 'normal'
            else:
                self.single_players += 1
                if self.mode != 'locked' and self.single_players >= 4:
                    self.mode = 'locked'
                elif self.previous == 'P' and preceding == 'B' and self.mode != 'locked':
                    self.mode = 'alternate'
        else:
            if self.mode != 'locked':
                # First B was already staked/settled; decide the NEXT bet.
                if self.mode != 'alternate' or self.streak >= 2:
                    self.mode = 'wait'
        self.previous, self.last = self.last, actual

    def suggestion(self, average_exact, layout_complete):
        """A proposed NEXT stake only; layout threshold is evaluated elsewhere."""
        ready = bool(layout_complete)
        response = {'mode': self.mode, 'mode_label': MODES[self.mode],
                    'ready': ready, 'stake': None, 'hands': self.hands,
                    'single_players': self.single_players,
                    'reason': '下风20口布局尚未完成'}
        if not ready:
            return response
        small = self.mode in ('wait', 'locked') or (self.mode == 'alternate' and self.last == 'P')
        if small:
            response.update(stake='0.1', reason='0.1小额模式')
            return response
        try:
            avg = Decimal(str(average_exact))
        except (InvalidOperation, TypeError, ValueError):
            avg = Decimal(0)
        if not avg.is_finite() or avg <= 0:
            response['reason'] = '等待有效加权平均负，不修改当前注额'
            return response
        proposed = (avg * MULTIPLIER).quantize(Decimal('1'), rounding=ROUND_HALF_UP)
        # A nonzero stake must never round to zero.
        response.update(stake=str(max(SMALL, proposed)), reason='当前加权平均负×1.3')
        return response


class PlayerHistoryReader:
    """Incremental read-only replay, invalidated after a history correction."""
    def __init__(self, db):
        self.db = db
        self.state = PlayerState()
        self.last_id = 0
        self.last_tip = None
        self.last_revision = None

    def view(self, current):
        row = self.db.execute("SELECT value FROM configuration WHERE key='history.revision'").fetchone()
        revision = row[0] if row else None
        tip = self.db.execute('SELECT id,state,valid FROM events ORDER BY id DESC LIMIT 1').fetchone()
        highest = tip[0] if tip else 0
        # If the latest row changed in place, replay rather than reuse stale mode.
        if (revision != self.last_revision or highest < self.last_id or
                (highest == self.last_id and tip != self.last_tip)):
            self.state = PlayerState()
            self.last_id = 0
        for eid, raw in self.db.execute('SELECT id,state FROM events WHERE valid=1 AND id>? ORDER BY id',
                                        (self.last_id,)):
            self.state.observe(json.loads(raw)['E'])
        self.last_id = highest
        self.last_tip = tip
        self.last_revision = revision
        # The current B9 starting stake may scale the 20-deficit layout.
        # The program marks its completion by reaching stage 20.
        ready = 20 in current.get('reached', ())
        return self.state.suggestion(current.get('average_exact'), ready)
