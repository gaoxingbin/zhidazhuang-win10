"""Presentation symbols only. Persisted raw B/P always mean actual Banker/Player."""
def result_symbol(actual,direction='B'):
    if direction=='P' and actual in ('B','P'):
        return 'P' if actual=='B' else 'B'
    return actual

def actual_result(symbol,direction='B'):
    return result_symbol(symbol,direction)

def result_heading(direction='B'):
    return '记号（B=闲赢，P=庄输）' if direction=='P' else '庄闲（B=庄，P=闲）'



# P215: mirror helpers live in the root module signal_mirror.py.
try:
    from signal_mirror import MIRRORED, SIGNAL_DIRECTION, signal_symbol, signal_direction, mirror_text
except ImportError:  # pragma: no cover - isolated core tools without the edition file
    MIRRORED = False
    SIGNAL_DIRECTION = 'B'
    def signal_symbol(actual): return actual
    def signal_direction(direction): return direction
    def mirror_text(text): return text
