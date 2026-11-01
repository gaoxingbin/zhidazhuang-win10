"""Latest 25-edition menu and Player symbol projection regression."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'core')]
from feature_menu_latest import FEATURES
from result_symbols import actual_result,result_symbol
assert len(FEATURES)==34
keys=[key for _,key,_ in FEATURES]
assert len(set(keys))==34
assert keys.index('virtual')<keys.index('zero')<keys.index('reset')
for key in ('virtual','zero','reset','next_round','tiers','clock','backup','restore'):
    assert key in keys
for actual,visible in [('P','B'),('B','P'),('T','T')]:
    assert result_symbol(actual,'P')==visible
    assert actual_result(visible,'P')==actual
    assert result_symbol(actual,'B')==actual
print('LATEST25_MENU_PLAYER_SYMBOLS_PASSED')
