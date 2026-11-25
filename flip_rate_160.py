"""Read-only description of the last 21 effective B/P results."""
from itertools import islice
from baccarat_long_indicators import INDICATOR_RED, INDICATOR_BLUE, INDICATOR_YELLOW

HELP = (
    "翻牌率用于描述近期牌路的长短结构，庄闲强弱用于描述近期庄闲方向。"
    "两者可以结合观察，但不能保证预测下一口结果。\n\n"
    "翻牌率仅作为独立观察指标，不参与任何自动下注计算。"
)


def flip_rate(results):
    """Return the flip count, percentage, shape and color after warm-up."""
    # The strength snapshot stores B/P as ASCII bytes.
    valid = (result for result in reversed(results) if result in (66, 80, "B", "P"))
    recent = [result in (66, "B") for result in islice(valid, 21)]
    if len(recent) < 21:
        return None
    flips = sum(left != right for left, right in zip(recent, recent[1:]))
    if flips >= 12:
        shape, color = "短路", INDICATOR_BLUE
    elif flips >= 9:
        shape, color = "混合", INDICATOR_YELLOW
    else:
        shape, color = "长路", INDICATOR_RED
    return flips, flips * 5, shape, color
