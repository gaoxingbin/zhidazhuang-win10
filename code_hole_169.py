"""B169 independent, read-only small-round stake-gap statistic.
It is not cash, a loss budget, or an input to any betting/accounting rule.
"""
from decimal import Decimal, InvalidOperation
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
        wins=int(view['banker'])
        losses=int(view['player'])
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

def preview_outcome(view, raw, stake, direction, won):
    """Render one hypothetical result from a copy of the round statistics."""
    if not view or not view.get('active') or direction not in ('庄', '闲'):
        return present(None, raw)
    try:
        stake = Decimal(str(stake))
        if not stake.is_finite() or stake <= 0:
            return present(None, raw)
        side = 'banker' if (direction == '庄') == won else 'player'
        change = stake * Decimal('0.95') if won and direction == '庄' else stake
        preview = dict(view)
        preview[side] = int(view[side]) + 1
        preview['net'] = Decimal(str(view['net'])) + (change if won else -change)
        return present(preview, raw)
    except (KeyError, TypeError, ValueError, ArithmeticError):
        return present(None, raw)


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
