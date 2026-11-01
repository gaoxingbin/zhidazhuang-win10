"""Pure read-only interval totals for the displayed B/P rows. Never changes a ledger."""
from decimal import Decimal as D
def summarize(rows):
    if not rows:raise ValueError('请先在B/P表中拖选至少一口')
    unique={int(r['id']):r for r in rows}
    ordered=sorted(unique.values(),key=lambda r:int(r['count']))
    values=[D(str(r['profit'])) for r in ordered]
    wins=[v for v in values if v>0];losses=[v for v in values if v<0]
    total=sum(values,D(0))
    return {
        'start':int(ordered[0]['count']),'end':int(ordered[-1]['count']),
        'count':len(values),'profit':total,
        'win_count':len(wins),'win_total':sum(wins,D(0)),
        'win_average':sum(wins,D(0))/len(wins) if wins else None,
        'loss_count':len(losses),'loss_total':sum(losses,D(0)),
        'loss_average':sum(losses,D(0))/len(losses) if losses else None,
        'mean':total/len(values),'other_count':len(values)-len(wins)-len(losses),
        'is_contiguous':len(values)==int(ordered[-1]['count'])-int(ordered[0]['count'])+1
    }

def report(s):
    def money(value):
        return '—' if value is None else f'{value:,.2f}'
    return (f"选中口数：{s['count']}（第{s['start']}—{s['end']}口）"+('' if s['is_contiguous'] else '\\n含非连续选择：只统计蓝色选中记录')+
            f"\n区间真实净盈亏：{money(s['profit'])}"+
            f"\n盈利：{s['win_count']}口　合计 +{money(s['win_total'])}"+
            f"\n平均每赢一口：+{money(s['win_average'])}"+
            f"\n亏损：{s['loss_count']}口　合计 {money(s['loss_total'])}"+
            f"\n平均每输一口：{money(s['loss_average'])}"+
            f"\n所有选中每口平均净盈亏：{money(s['mean'])}"+
            f"\n持平：{s['other_count']}口")
