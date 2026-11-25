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

def value(view, raw):
    base=base_value(raw)
    if base is None or not view or not view.get('active'):
        return None
    try:
        net=Decimal(str(view['net']))
        if not net.is_finite():
            return None
        # The confirmed positive-profit example takes precedence over gap.
        if net>0:
            return net
        if not view.get('code_hole_complete'):
            return None
        nominal=Decimal(str(view['code_hole_stake_sum']))
        count=int(view['code_hole_stake_hands'])
        if not nominal.is_finite() or nominal<0 or count<0:
            return None
        return nominal-base*count
    except (KeyError,TypeError,ValueError,ArithmeticError):
        return None

def present(view, raw):
    n=value(view,raw)
    if n is None:
        return '—','#222222'
    if not n:
        return '0','#222222'
    text=format(n,'f')
    if '.' in text:
        text=text.rstrip('0').rstrip('.')
    return text,('#bd1935' if n>0 else '#1558bb')
