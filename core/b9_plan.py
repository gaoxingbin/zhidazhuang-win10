"""B9 proportional virtual targets. All arithmetic uses unrounded Decimal values."""
from decimal import Decimal as D, ROUND_CEILING, ROUND_HALF_UP
from fractions import Fraction

def target(node, baseline, stake='15'):
    stake=D(str(stake));baseline=D(str(baseline))
    if not stake.is_finite() or stake<=0:raise ValueError('起始注必须为有限正数')
    ceiling=D(130)*stake/D(15)
    if node<30 or node%10:return None
    if node<=100:
        if baseline>=ceiling:return None
        return baseline+(ceiling-baseline)*D(node-20)/D(80)
    return ceiling

def addition(node,baseline,need,denominator,stake='15'):
    goal=target(node,baseline,stake)
    if goal is None or denominator<=0:return D(0)
    # Rational evaluation prevents repeating ratios (50/15,70/15) adding a spurious cent.
    ceiling=Fraction(130)*Fraction(D(str(stake)))/15
    baseline=Fraction(D(str(baseline)))
    exact=baseline+(ceiling-baseline)*Fraction(node-20,80) if node<=100 else ceiling
    gap=max(Fraction(0),exact*denominator-Fraction(D(str(need))))*100
    cents=(gap.numerator+gap.denominator-1)//gap.denominator
    return D(cents)/100

def dynamic(average,stake=None):
    if average is None:return []
    values=[int((average*D(i)/10).quantize(D(1),rounding=ROUND_HALF_UP)) for i in range(13,26)]
    if stake is not None:
        cap=(D(200)*D(str(stake))/D(15)).quantize(D('.01'),rounding=ROUND_HALF_UP)
        values=[v if D(v)<=cap else (int(cap) if cap==int(cap) else str(cap)) for v in values]
    return values

def nodes(stake):
    ratio=Fraction(D(str(stake)))/15
    def money(value):
        value=Fraction(value)*ratio*100
        cents=(2*value.numerator+value.denominator)//(2*value.denominator)
        return D(cents)/100
    early=[(n,money(v)) for n,v in ((5,10),(10,20),(15,70))]
    return tuple(early+[(20,money(1100)-sum((v for _,v in early),D(0)))])
