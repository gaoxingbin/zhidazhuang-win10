"""B169 independent, read-only small-round stake-gap statistic.
It is not cash, a loss budget, or an input to any betting/accounting rule.
"""
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
import json
import os
import re

FILE = 'code-hole-169.json'

def valid_edit(value):
    return re.fullmatch(r'[0-9]{0,12}(?:\.[0-9]{0,2})?',value) is not None

def base_value(raw):
    try:
        if not valid_edit(str(raw)):
            return None
        n=Decimal(str(raw))
        return n if n.is_finite() and n>0 else None
    except (InvalidOperation,ValueError,TypeError):
        return None

def load(directory):
    if directory is None:
        return ''
    try:
        raw=str(json.loads((Path(directory)/FILE).read_text(encoding='utf-8'))['base'])
        return raw if base_value(raw) is not None else ''
    except (OSError,ValueError,KeyError,TypeError):
        return ''

def save(directory, raw):
    if directory is None or (raw!='' and base_value(raw) is None):
        return
    path=Path(directory)/FILE
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix('.tmp')
    with tmp.open('w',encoding='utf-8') as f:
        json.dump({'base':raw},f,ensure_ascii=False)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp,path)

OVERFLOW = '负溢出'
WIN_OVERFLOW = '胜溢出'

def projection(view, raw):
    """Compare signed settled net against the baseline implied by all B/P outcomes.
    This is a descriptive statistic, not a cash balance or wagering input.
    """
    if not view or not view.get('active'):
        return None
    try:
        net=Decimal(str(view['net']))
        # P215: the winning side follows the edition (只打闲: 闲 wins).
        from edition import DIRECTION
        win_key,loss_key=('player','banker') if DIRECTION=='P' else ('banker','player')
        wins=int(view[win_key])
        losses=int(view[loss_key])
        if not net.is_finite() or min(wins,losses)<0:
            return None
        base=base_value(raw)
        count=losses-wins
        theoretical=base*max(0,count) if base is not None else None
        if count<0:
            result=WIN_OVERFLOW if net<0 else net
        elif count==0:
            result=OVERFLOW if net<0 else net
        elif theoretical is None:
            result=None
        else:
            gap=-net-theoretical
            result=OVERFLOW if gap>0 else gap
        return dict(net=net,wins=wins,losses=losses,net_losses=count,
                    theoretical=theoretical,result=result)
    except (KeyError,TypeError,ValueError,ArithmeticError):
        return None

def value(view, raw):
    p=projection(view,raw)
    return p['result'] if p is not None else None

def present(view, raw):
    n=value(view,raw)
    if n is None:
        return '—','#222222'
    if n==OVERFLOW:
        return OVERFLOW,'#1558bb'
    if n==WIN_OVERFLOW:
        return WIN_OVERFLOW,'#bd1935'
    if not n:
        return '0','#222222'
    text=format(n,'f')
    if '.' in text:
        text=text.rstrip('0').rstrip('.')
    return text,('#bd1935' if n>0 else '#1558bb')

def average_present(view, raw):
    """Read-only average code-hole: the small-round code-hole divided by the
    current downwind count (losing hands minus winning hands).
    Example: code-hole 300 over 10 downwind hands gives 30.
    Shows '—' when there is no downwind (level or upwind)."""
    if not view or not view.get('active'):
        return '—', '#222222'
    try:
        p = projection(view, raw)
        if p is None:
            return '—', '#222222'
        n = p['result']
        if not isinstance(n, Decimal):
            return present(view, raw)
        downwind = p['net_losses']
        if downwind <= 0:
            return '—', '#222222'
        rounded = (n / downwind).quantize(Decimal('1'), rounding=ROUND_HALF_UP)
        return str(int(rounded)), ('#bd1935' if rounded > 0 else '#1558bb' if rounded < 0 else '#222222')
    except (KeyError, TypeError, ValueError, ArithmeticError):
        return '—', '#222222'
