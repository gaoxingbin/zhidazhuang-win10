"""Eight-column, read-only 20-hand detail formatting.

The Tk Treeview columns are ordered as:
hand, stake, win_net, virtual, cumulative, loss, weighted, minimum.
Unverified trial stakes must never appear under virtual-target columns.
This module does not touch real ledgers, account balances, or betting inputs.
"""
from decimal import Decimal

from twenty_hand_target import (
    HandRow, money, minimum_recovery_stake, weighted_average_from_row,
)

COLUMN_KEYS = (
    "hand", "stake", "win_net", "virtual",
    "cumulative", "loss", "weighted", "minimum",
)


def trial_table_values(hand, stake, cumulative_loss):
    """Historical unapproved trial: only stake and all-loss sum are known."""
    if type(hand) is not int or not 1 <= hand <= 20:
        raise ValueError("试算口数必须为1至20")
    wager = money(stake)
    loss = money(cumulative_loss)
    if wager <= 0 or loss < wager:
        raise ValueError("试算金额不合法")
    return (
        hand, str(wager), "未核验", "—",
        "—", str(loss), "—", "—",
    )


def verified_table_values(row, target):
    """Format an already source-approved HandRow; approval is gated by caller."""
    if not isinstance(row, HandRow):
        raise ValueError("需要已核验的逐口记录")
    return (
        row.hand,
        str(row.actual_stake),
        str(money(row.actual_stake * Decimal("0.95"))),
        str(row.virtual_increment),
        str(row.virtual_cumulative),
        str(row.actual_loss_if_all_lost),
        str(weighted_average_from_row(row, target)),
        str(minimum_recovery_stake(row.actual_loss_if_all_lost, target)),
    )
