"""Past-only explanations for independently confirmed 3-grid and 5-grid waves.

Confirmed historical extrema and exact hand/price locations are displayed,
without ever implying that a future bounce or reversal must occur.
"""
from math import isfinite

from auto_wave_fib_96 import nearby_levels


def pivot_name(pivot):
    return "高点" if pivot.kind == "high" else "低点"


def wave_detail(model, threshold, end_index, name=None):
    """Return a user-readable description and current nearby S/R references.

    end_index is the index of an already completed effective B/P hand.
    Never consult events beyond it, including when examining older history.
    """
    title = name or ("3格小浪" if threshold == 3 else "5格大浪")
    if not 0 <= end_index < model.count:
        return f"{title}：尚无已完成庄闲记录。"
    tracker = model.minor_wave if threshold == 3 else model.major_wave
    segment = tracker.segment_at(end_index)
    if segment is None:
        return f"{title}：还没有两处已确认的高低点，暂不能计算完整波段。"
    start, end = segment
    current = int(model.closes[end_index])
    distance = end.price - start.price
    direction = "上涨" if distance > 0 else "下跌"
    scenario = "上升后的下调，观察下方支撑参考位" if distance > 0 else "下降后的反弹，观察上方阻力参考位"
    level_data = nearby_levels(segment, current, show_all=True)
    below = sorted(((price, ratio) for ratio, price in level_data if price <= current),
                   key=lambda z: z[0], reverse=True)
    above = sorted(((price, ratio) for ratio, price in level_data if price >= current),
                   key=lambda z: z[0])
    def fmt_levels(points):
        return "、".join(f"{p:.2f}（{ratio:g}）" for p, ratio in points[:2]) if points else "暂无对应参考位"
    point_a = f"第{start.index+1}口" if start.index >= 0 else "第0口起始点"
    point_b = f"第{end.index+1}口"
    ref_ratio = ((current - end.price) / (start.price - end.price)) if distance else 0.0
    return (
        f"{title}｜{direction}{abs(distance)}格，经历{end.index-start.index}口\n"
        f"起点：{point_a}，{pivot_name(start)} {start.price:+d}格；"
        f"终点：{point_b}，{pivot_name(end)} {end.price:+d}格\n"
        f"转折在第{end.confirmed_at+1}口才确认（反向至少{threshold}格）；"
        f"当前观察到第{end_index+1}口，收盘 {current:+d}格，回撤/延伸比例 {ref_ratio:.3f}\n"
        f"方向说明：{scenario}\n"
        f"下方支撑参考：{fmt_levels(below)}；"
        f"上方阻力参考：{fmt_levels(above)}"
    )


def level_side(current, price):
    """Relative position describes support/resistance, never betting odds."""
    if price < current:
        return "支撑参考"
    if price > current:
        return "阻力参考"
    return "当前位"
