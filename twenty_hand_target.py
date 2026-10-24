"""81858-1: pure, side-effect-free twenty-hand target and stake calculations.

This module never writes ledger entries. It does not send bets to a platform.
The reference hand-by-hand stakes must be audited before enabling live UI linkage.
"""
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation, DecimalException

CENT = Decimal("0.01")
COMMISSION_MULTIPLIER = Decimal("0.95")
REFERENCE_TARGET = Decimal("1061.85")
REFERENCE_START_STAKE = Decimal("15.00")
REFERENCE_RECOVERY_STAKE = Decimal("80.00")


def money(value):
    """Round monetary values to cents using decimal arithmetic."""
    try:
        number = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError) as exc:
        raise ValueError("金额必须是有效数字") from exc
    if not number.is_finite():
        raise ValueError("金额必须是有限数字")
    try:
        return number.quantize(CENT, rounding=ROUND_HALF_UP)
    except DecimalException as exc:
        raise ValueError("金额超出可计算范围") from exc


def ratio_for_target(target):
    try:
        raw = Decimal(str(target))
    except (InvalidOperation, ValueError, TypeError) as exc:
        raise ValueError("预盈必须是有效金额") from exc
    if not raw.is_finite() or raw <= 0 or raw.as_tuple().exponent < -2:
        raise ValueError("预盈必须是大于零、最多两位小数的金额")
    target = money(raw)
    if target <= 0:
        raise ValueError("预盈必须大于零")
    return target / REFERENCE_TARGET


def scale_reference(target):
    """Reference scaling, not a guarantee of realized profit."""
    factor = ratio_for_target(target)
    minimum_stake = money(REFERENCE_START_STAKE * factor)
    # A positive target can round its proportional starting stake to $0.00.
    # Never present that as a valid wager or verified twenty-hand preview.
    if minimum_stake <= 0:
        raise ValueError("预盈太小，按比例换算后起注不足0.01")
    return {
        "target": money(target),
        "ratio": factor,
        "minimum_stake": minimum_stake,
        "reference_recovery_stake": money(REFERENCE_RECOVERY_STAKE * factor),
    }


def settled_round_loss(settled_profit):
    """Read-only positive loss from settled real profit; winnings are not losses."""
    from decimal import Decimal
    return max(Decimal("0.00"), -money(settled_profit))


def cumulative_real_loss(state):
    """Positive all-history REAL net loss; never use virtual or round-only profit.

    L is the ledger's historical settled real P/L, while I is only the
    current round. An explicit L is required to avoid silently forgetting
    earlier losses when the current round resets.
    """
    from collections.abc import Mapping
    if not isinstance(state, Mapping) or "L" not in state:
        raise ValueError("缺少历史真实盈亏，不能核算累计亏损")
    return settled_round_loss(state["L"])


def weighted_average_loss(realized_loss, target_profit, recovery_hands=20):
    """Required stake per winning banker hand to cover loss and target.

    realized_loss: positive amount already LOST in actual settled bets.
    target_profit: desired NET profit above that loss.
    recovery_hands: number of future winning banker bets assumed.
    Winning banker returns 95% of stake as net profit; losing banker
    forfeits the full stake. This does not predict any future outcomes.
    """
    loss = money(realized_loss)
    target = money(target_profit)
    if isinstance(recovery_hands, bool) or not isinstance(recovery_hands, int) or loss < 0 or target < 0 or recovery_hands <= 0:
        raise ValueError("亏损、目标和回收口数不合法")
    return money((loss + target) / (Decimal(recovery_hands) * COMMISSION_MULTIPLIER))


@dataclass(frozen=True)
class HandRow:
    hand: int
    virtual_increment: Decimal
    virtual_cumulative: Decimal
    actual_stake: Decimal
    actual_loss_if_all_lost: Decimal


def build_twenty_hand_preview(reference_stakes, virtual_increments, target):
    """Scale a VERIFIED twenty-hand template; never invent intermediate stakes.

    reference_stakes and virtual_increments are 20-item audited inputs.
    Virtual profit is a planning figure only, not a real account transaction.
    """
    if len(reference_stakes) != 20 or len(virtual_increments) != 20:
        raise ValueError("必须提供20口已核验的下注和虚增明细")
    factor = ratio_for_target(target)
    stakes = [money(money(v) * factor) for v in reference_stakes]
    increments = [money(money(v) * factor) for v in virtual_increments]
    if any(x <= 0 for x in stakes):
        raise ValueError("20口每一口下注必须大于零")
    if any(x < 0 for x in increments):
        raise ValueError("虚拟追加不能为负数")
    rows = []
    cumulative_virtual = Decimal("0")
    cumulative_loss = Decimal("0")
    for i, (stake, increment) in enumerate(zip(stakes, increments), 1):
        cumulative_virtual += increment
        cumulative_loss += stake
        rows.append(HandRow(i, increment, money(cumulative_virtual),
                            stake, money(cumulative_loss)))
    return rows


def validate_reference(reference_stakes, virtual_increments, expected_loss="458.15"):
    """Block activation when the spoken totals conflict with the actual rows."""
    rows = build_twenty_hand_preview(reference_stakes, virtual_increments,
                                     REFERENCE_TARGET)
    return {
        "valid": rows[-1].actual_loss_if_all_lost == money(expected_loss),
        "calculated_loss": rows[-1].actual_loss_if_all_lost,
        "spoken_loss": money(expected_loss),
        "virtual_total": rows[-1].virtual_cumulative,
        "weighted_average_after_20_losses": weighted_average_loss(
            rows[-1].actual_loss_if_all_lost, REFERENCE_TARGET),
    }

def weighted_average_from_row(row, target_profit, recovery_hands=20):
    """Use actual settled-loss scenario only; never virtual additions."""
    if not isinstance(row, HandRow):
        raise ValueError("必须提供有效的逐口记录")
    return weighted_average_loss(row.actual_loss_if_all_lost, target_profit, recovery_hands)


def next_recovery_stake(realized_loss, target_profit, future_winning_hands=20):
    """Read-only target-based estimate; never changes original dynamic tiers.

    This is a scenario of *future consecutive banker wins*, not a prediction
    or an automatically submitted bet.
    """
    return weighted_average_loss(realized_loss, target_profit, future_winning_hands)


def twenty_hand_loss_scenario(settled_loss, target_profit, hand_number):
    """For the first 20 losses only, estimate recovery stake for 20 future wins.

    The input loss is a positive REAL settled-loss amount, excluding virtual
    profit additions. The caller must not infer loss from a display label.
    """
    if isinstance(hand_number, bool) or not isinstance(hand_number, int) or not 1 <= hand_number <= 20:
        raise ValueError("仅支持前20口情景试算")
    loss = money(settled_loss)
    target = money(target_profit)
    if loss < 0 or target < 0:
        raise ValueError("实际亏损与目标盈利不能为负数")
    return {
        "hand": hand_number,
        "target": target,
        "realized_loss": loss,
        "reference_stake": next_recovery_stake(loss, target),
    }

def verified_scaled_rows(reference_stakes, virtual_increments, target, *, source_approved=False):
    """Return 20 scaled rows ONLY after the base $458.15 audit passes.

    Invalid or incomplete plans are rejected instead of being shown as
    trustworthy staking instructions. Virtual additions never alter losses.
    """
    if source_approved is not True:
        raise ValueError("20口逐笔来源未经人工批准，不能启用参考下注明细")
    audit = validate_reference(reference_stakes, virtual_increments)
    # The known spoken first three hands are 15, 15, 15 at reference target.
    # A matching total alone cannot validate a different hand-by-hand plan.
    if tuple(money(x) for x in reference_stakes[:3]) != (Decimal("15.00"),) * 3:
        raise ValueError("前3口基准必须分别为15.00；仅总额一致不足以核验")
    fourth = money(reference_stakes[3])
    if not (Decimal("16.00") < fourth < Decimal("17.00")):
        raise ValueError("第4口基准必须为16点几美元，不能只核对总亏损")
    if not audit["valid"]:
        raise ValueError(
            "20口基准金额未通过核验：实际累计 "
            + str(audit["calculated_loss"]) + "，要求 458.15"
        )
    return build_twenty_hand_preview(reference_stakes, virtual_increments, target)

def recovery_profit_audit(realized_loss, target_profit, recovery_stake, wins=20):
    """Audit hypothetical net profit after wins; does not imply any win odds."""
    loss = money(realized_loss)
    target = money(target_profit)
    stake = money(recovery_stake)
    if isinstance(wins, bool) or not isinstance(wins, int) or wins <= 0 or loss < 0 or target < 0 or stake < 0:
        raise ValueError("回收试算参数不合法")
    # The ledger settles each banker win to cents, not only the final sum.
    actual_net = money(Decimal(wins) * money(stake * COMMISSION_MULTIPLIER) - loss)
    return {
        "net_after_wins": actual_net,
        "target": target,
        "difference_from_target": money(actual_net - target),
        "meets_target": actual_net >= target,
    }

def minimum_recovery_stake(realized_loss, target_profit, wins=20):
    """Round UP to cents so the hypothetical net reaches the target."""
    from decimal import ROUND_CEILING
    loss = money(realized_loss)
    target = money(target_profit)
    if isinstance(wins, bool) or not isinstance(wins, int) or wins <= 0 or loss < 0 or target < 0:
        raise ValueError("回收金额参数不合法")
    exact = (loss + target) / (Decimal(wins) * COMMISSION_MULTIPLIER)
    stake = exact.quantize(CENT, rounding=ROUND_CEILING)
    # Per-hand commission rounding can differ from rounding 20 wins together.
    # Adjust to the smallest cent stake that actually meets the goal.
    def net_at(value):
        return money(Decimal(wins) * money(value * COMMISSION_MULTIPLIER) - loss)
    while net_at(stake) < target:
        stake += CENT
    while stake >= CENT and net_at(stake - CENT) >= target:
        stake -= CENT
    return stake

# Previously discussed trial figures, NOT a source-approved staking plan.
# The 17th stake is 26.04 (not 26.69); the latter makes the total 458.80.
TRIAL_REFERENCE_STAKES = (
    "15.00", "15.00", "15.00", "16.96", "18.33",
    "19.33", "20.18", "20.91", "21.55", "22.13",
    "22.65", "23.13", "23.56", "23.97", "24.39",
    "23.66", "26.04", "28.28", "30.41", "47.67",
)


def unverified_trial_loss(target):
    """Sum EACH proportional stake rounded to cents, as displayed in rows.

    This remains an unapproved historical arithmetic example, not a source
    approved betting schedule or a real ledger loss. Multiplying the total
    458.15 first and rounding once can disagree with twenty rounded rows.
    """
    factor=ratio_for_target(target)
    return money(sum((money(money(stake)*factor) for stake in TRIAL_REFERENCE_STAKES),
                     Decimal("0")))


def trial_reference_audit():
    """Arithmetic-only audit: not permission to display approved stakes."""
    total = sum((money(x) for x in TRIAL_REFERENCE_STAKES), Decimal("0"))
    return {
        "count": len(TRIAL_REFERENCE_STAKES),
        "total": money(total),
        "matches_spoken_total": money(total) == Decimal("458.15"),
        "source_approved": False,
    }


def next_reference_hand(current_round_count):
    """Map CURRENT round's settled hand count to advisory index (1..20).

    History totals must never be used; after round reset, zero means hand 1.
    """
    if isinstance(current_round_count, bool) or not isinstance(current_round_count, int):
        raise ValueError("当前回合口数必须为整数")
    if current_round_count < 0:
        raise ValueError("当前回合口数不能为负")
    index = current_round_count + 1
    return index if index <= 20 else None

def capped_recovery_scenario(realized_loss, target_profit, wins=20):
    """Read-only feasibility check with the scaled $80 reference maximum.

    The cap is $80 at the $1061.85 reference target, scaled in the same
    proportion as the initial $15 stake when the target changes. Do not
    exceed it to make the display claim an otherwise unattainable goal.
    Each hypothetical banker WIN rounds the 95% proceeds separately to
    cents, matching the actual ledger's per-hand settlement convention.
    The result is a hypothetical ALL-WINS scenario, never a prediction.
    """
    loss = money(realized_loss)
    if loss < 0:
        raise ValueError("实际亏损不能为负数")
    if isinstance(wins, bool) or not isinstance(wins, int) or wins <= 0:
        raise ValueError("回收口数必须是正整数")
    scaled = scale_reference(target_profit)
    cap = scaled["reference_recovery_stake"]
    desired = scaled["target"]
    unbounded = minimum_recovery_stake(loss, desired, wins)
    banker_win_net = money(cap * COMMISSION_MULTIPLIER)
    final_net = money(Decimal(wins) * banker_win_net - loss)
    feasible = final_net >= desired
    return {
        "target": desired,
        "realized_loss": loss,
        "wins_assumed": wins,
        "reference_cap": cap,
        "unbounded_required_stake": unbounded,
        "net_if_all_win_at_cap": final_net,
        "meets_target_at_cap": feasible,
        "status": "可达到（仅全部假设获胜时）" if feasible else "目标暂时无法达到",
    }
