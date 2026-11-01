"""User-facing symbols only. Persisted B/P always mean actual Banker/Player."""

def result_symbol(actual, direction='B'):
    if direction == 'P' and actual in ('B', 'P'):
        return 'P' if actual == 'B' else 'B'
    return actual


def actual_result(symbol, direction='B'):
    return result_symbol(symbol, direction)


def result_heading(direction='B'):
    return '记号（B=闲赢，P=庄输）' if direction == 'P' else '庄闲（B=庄，P=闲）'
