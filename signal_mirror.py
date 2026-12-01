"""P215: 只打闲 mirror for buy-point / road / K-line displays only.

Money and the ledger always use the real direction. Only the signal engines
read a mirrored road (庄<->闲), so every Banker rule becomes the matching
Player rule, and their visible text swaps 庄/闲 to match. In 只打庄 every
function here is a no-op.
"""
from edition import DIRECTION as _EDITION

MIRRORED = _EDITION == 'P'
SIGNAL_DIRECTION = 'B'
_SWAP = str.maketrans({'庄': '闲', '闲': '庄'})


def signal_symbol(actual):
    """Raw B/P as seen by the buy-point engines of this edition."""
    if MIRRORED and actual in ('B', 'P'):
        return 'P' if actual == 'B' else 'B'
    return actual


def signal_direction(direction):
    """An event's wager side, in the same mirrored view."""
    return signal_symbol(direction) if direction in ('B', 'P') else direction


def mirror_text(text):
    """Swap 庄/闲 in buy-point text for the Player edition; no-op otherwise."""
    if not MIRRORED or not isinstance(text, str):
        return text
    return text.translate(_SWAP)
