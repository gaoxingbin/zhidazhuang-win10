"""Banker entry filters and third-hand progression, based on settled results."""


def trailing_effective_road(app, state):
    strength = (getattr(app, 'view', {}) or {}).get('strength') or {}
    if not state or strength.get('count') != state.get('count'):
        return b''
    tail = strength.get('results', b'')[-3:]
    return tail.encode('ascii') if isinstance(tail, str) else bytes(tail)


def banker_offer(quote, tail, progression=''):
    if not quote or quote.get('direction') != 'B':
        return quote
    if tail.endswith(b'PPP'):
        return None
    if progression and tail.endswith(b'BB') and not tail.endswith(b'BBB'):
        return dict(quote, amount=progression, automatic_progression=True)
    return quote
