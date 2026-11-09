"""Display-only whole-number formatting; never use for bets or persisted accounting."""
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import re


def whole(value):
    """Round halves away from zero: 92.3 -> 92, 92.5 -> 93, -92.5 -> -93."""
    if value is None or str(value).strip() in ('', '—'):
        return '—' if value is None else str(value)
    try:
        amount=Decimal(str(value))
        if not amount.is_finite():return str(value)
        rounded=amount.quantize(Decimal('1'), rounding=ROUND_HALF_UP)
        return '0' if rounded.is_zero() else format(rounded, '.0f')
    except (InvalidOperation, ValueError, TypeError):
        return str(value)

def ledger_amount(value):
    """Preserve the explicit 0.1 stake/profit exception in the hand ledger."""
    try:
        number=Decimal(str(value))
        if abs(number)==Decimal('0.1'):return '-0.1' if number<0 else '0.1'
    except (InvalidOperation,ValueError,TypeError):pass
    return whole(value)


def whole_text(text):
    """Format numbers in read-only detail reports; retain rate multipliers and fee factors."""
    def render(match):
        before=text[:match.start()]
        after=text[match.end():]
        if before.endswith('×') or after.startswith('倍'):
            return match.group(0)
        if match.group(0)=='0.1' and (after.startswith('记录') or after.startswith('占位') or after.startswith('计')):
            return match.group(0)
        return whole(match.group(0))
    return re.sub(r'(?<![\d.])[-+]?\d+\.\d+(?![\d.])',render,str(text))

