"""238: 无信号买庄 — display-only hint for the next hand.

239: whenever the hand just recorded in the 本回合 B/P road is 庄 and the next
hand matches none of the formal buy points, show "无信号买庄" and fill its
amount into 下一注 (the small-round average is used because a no-signal bet
should be smaller; every formal buy point keeps its own 本回合 amount).

* Small round in loss: the amount is the small round's 平均输 (the panel's
  平均盈亏 = 实际盈亏 ÷ |庄 − 闲|), rounded half-up to a whole ten.
* Small round in profit, average loss zero, or no average loss (—, 负溢出):
  show the hint only, without an amount.
* A formal buy point always wins: this hint is never shown next to one.

Nothing here touches the ledger or any accounting formula.
"""
from decimal import Decimal as D, ROUND_HALF_UP, InvalidOperation

NAME = '无信号买庄'


def amount(small_round):
    """Whole-ten 平均输 of a losing small round, or '' when none applies."""
    view = small_round or {}
    try:
        net = D(str(view.get('net', '0')))
        banker, player = int(view.get('banker', 0)), int(view.get('player', 0))
    except (InvalidOperation, ValueError, TypeError):
        return ''
    if net >= 0:
        return ''
    from core.asset_stats_148 import average
    try:
        value = abs(D(average(banker - player, net)))
    except (InvalidOperation, ValueError):
        return ''          # '—' or 负溢出: no average loss
    rounded = (value / 10).quantize(D('1'), rounding=ROUND_HALF_UP) * 10
    return str(int(rounded)) if rounded > 0 else ''


def label(small_round, last_banker):
    """239: '无信号买庄 [金额]' when the latest 本回合 hand is 庄, else ''.

    Whether to show is decided by the 本回合 B/P road (the hand just recorded
    must be 庄); the small round only supplies the amount.
    """
    if not last_banker:
        return ''
    view = small_round if isinstance(small_round, dict) and small_round.get('active') else {}
    stake = amount(view)
    return NAME + (' ' + stake if stake else '')
