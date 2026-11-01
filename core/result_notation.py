"""User-facing result notation. Stored events remain canonical Banker/Player.

Player edition: B means Player/win and P means Banker/loss. This boundary
adapter is deliberately an involution; reopening/restoring never rewrites data.
"""
def translate(result, direction):
    if direction not in ('B', 'P'):
        raise ValueError('投注方向无效')
    if result in (None, '', 'T'):
        return result
    if not isinstance(result, str) or result.strip().upper() not in ('B', 'P'):
        raise ValueError('结果只能为B或P')
    result = result.strip().upper()
    return ('P' if result == 'B' else 'B') if direction == 'P' else result

def legend(direction):
    return 'B=闲赢，P=庄输；闲赢全额结算' if direction == 'P' else 'B=庄，P=闲；庄赢按95%结算'
