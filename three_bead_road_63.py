"""63: read-only fixed-triple B/P road from the SAME canonical original ledger.

All grouping starts with global effective hand #1. Ties never occupy a cell.
The output contains absolute hand positions so page boundaries and corrections
cannot shift the three-bead columns.
"""
GROUP_SIZE = 3
PAGE_GROUPS = 90

def latest_first_group(count, page_groups=PAGE_GROUPS):
    if not isinstance(count, int) or count < 0:
        raise ValueError("有效口数必须是非负整数")
    if not isinstance(page_groups, int) or page_groups < 1 or page_groups > 300:
        raise ValueError("每页组数应在1到300之间")
    total = (count + 2) // GROUP_SIZE
    return max(0, total - page_groups)

def road_view(first_group, symbols, count, page_groups=PAGE_GROUPS):
    if not isinstance(first_group, int) or first_group < 0:
        raise ValueError("三珠路起始组数不能为负")
    if not isinstance(count, int) or count < 0:
        raise ValueError("总口数无效")
    if not isinstance(page_groups,int) or page_groups < 1 or page_groups > 300:
        raise ValueError("三珠路页容量无效")
    symbols = ''.join(symbols)
    if any(c not in "BP" for c in symbols):
        raise ValueError("只允许原始庄B和闲P，和牌不参与绘制")
    start = first_group * GROUP_SIZE + 1
    visible = max(0, min(count, start+page_groups*GROUP_SIZE-1)-start+1)
    if len(symbols) != visible:
        raise ValueError("账本三珠路页存在缺口，禁止显示可能错位的图形")
    return {
        "first_group": first_group,
        "page_groups": page_groups,
        "total_groups": (count+2)//GROUP_SIZE,
        "total_hands": count,
        "start_hand": start,
        "symbols": symbols,
        "last_group": (count+2)//GROUP_SIZE <= first_group + page_groups,
        "current_partial": count%GROUP_SIZE,
    }

def columns(view):
    """Each tuple is a fixed original group (1-based group ID, 3 cells).

    Do not roll overlapping windows and never silently compress away a result.
    """
    symbols = view["symbols"]
    return [
        (view["first_group"]+j+1, tuple(symbols[j*3:j*3+3].ljust(3, " ")))
        for j in range((len(symbols)+2)//3)
    ]
