"""232: Oracle: the REAL desktop 只打庄81858-241 buy-point presenter (238/239 无信号买庄, 241 注码组合).
Based on entry221_desktop.py; every hand also feeds a random 241 `current` view and small round.

Original 221 notes:

Runs FourEntryTracker + StrengthTracker exactly as the controller does and the
desktop SixModelUI (206 rules, 221 per-hand audit) headless, with a randomised
settings profile: 买闲总开关, 比例联动 (percent and source), per-entry stakes,
统一注码, 第三口庄自动胜进, 赌场图形注码, 布林线开关, individual switches,
强弱 86/85 for the conflict vote. Per hand it records what the screen shows:
买点明细 rows, both captions, 下一注 amount and direction, and ledger source.

Usage: python entry241_desktop.py <desktop241 dir> <seed> <hands> > out.json
"""
import json
import random
import sys
from types import SimpleNamespace as NS

ROOT = sys.argv[1]
sys.path[:0] = [ROOT, ROOT + '/core']

from four_entry_120 import FourEntryTracker  # noqa: E402
from strength_tracker import StrengthTracker  # noqa: E402
from three_bead_road_63 import latest_first_group  # noqa: E402
from six_model_ui_63 import SixModelUI  # noqa: E402
from entry_switches_134 import defaults as switches  # noqa: E402
from entry_amounts_153 import defaults as amount_defaults, KEYS  # noqa: E402
from player_entry_165 import NEW  # noqa: E402
from entry_rules_206 import detail_rows  # noqa: E402


class Var:
    def __init__(self, value=''):
        self.value = value

    def get(self):
        return self.value

    def set(self, value):
        self.value = str(value)


def profile(rng):
    pick = lambda *xs: rng.choice(xs)  # noqa: E731
    enabled = switches()
    for name in enabled:
        if rng.random() < 0.12:
            enabled[name] = not enabled[name]
    if rng.random() < 0.5:
        enabled['布林线买点'] = True
    manual = amount_defaults()
    for key in KEYS:
        if rng.random() < 0.15:
            manual[key] = pick('0', '5', '20', '35', '60', '120', '8.5')
    player = {key: (pick('10', '25', '40') if rng.random() < 0.3 else '') for key, _, _ in NEW}
    unified = {}
    if rng.random() < 0.3:
        unified['B'] = pick('15', '30', '75')
    if rng.random() < 0.3:
        unified['P'] = pick('10', '45')
    return {
        'player_enabled': rng.random() < 0.5,
        'ratio_percent': pick(None, None, 50, 60, 70, 80, 90, 100),
        'ratio_source': pick('average', 'average', 'count', 'amount'),
        'enabled': enabled, 'manual': manual, 'player': player, 'unified': unified,
        'third': pick('', '', '50', '90'),
        'casino_amount': pick('', '', '25'), 'casino_enabled': rng.random() < 0.85,
        'graph': {'拍拍连': pick('', '30'), '单拍连': pick('', '40'), '闲转庄': pick('', '', '50')},
        'stakes': pick(['10', '20', '40'], ['15', '30', '60'], ['20', '40', '']),
        'mode': pick('86版', '85版'),
        'combo': {'checks': {k: rng.random() < 0.6 for k in ('real', 'code_hole', 'manual', 'auto', 'increment')}, 'increment': pick('', '', '12', '7.5')},
        'hole_base': pick('', '15', '30'),
    }


def make_ui(cfg):
    ui = SixModelUI.__new__(SixModelUI)
    app = NS(bet=Var(''), direction=Var('庄'))
    app.pattern_entry_ui = NS(values=dict(cfg['graph']))
    app.full_board_amount = '20'
    app.strength_panel = NS(mode=Var(cfg['mode']))
    app.view = {}
    ui.app = app
    app.six_model_ui = ui
    ui.switch_directory = None
    ui.enabled = dict(cfg['enabled'])
    ui.entry_amounts = dict(cfg['manual'])
    ui.player_amounts = dict(cfg['player'])
    ui.unified_amounts = dict(cfg['unified'])
    ui.third_banker_amount = cfg['third']
    ui.casino_amount, ui.casino_enabled = cfg['casino_amount'], cfg['casino_enabled']
    ui.full_board_manual_stake = ''
    ui.ratio_percent = cfg['ratio_percent']
    ui.ratio_source = cfg['ratio_source']
    ui.ratio_average = '—'
    ui.ratio_sources = {'count': '—', 'amount': '—'}
    ui.ratio_panel = None
    ui._ratio_refreshing = False
    ui._ratio_inputs = None
    ui._last_signal_signature = None
    ui.road = None
    ui.signal_label = None
    ui.inline = NS(configure=lambda **kw: None)
    for name in ('pat_count_label', 'text', 'compact_amount', 'compact_source',
                 'compact_bank_caption', 'compact_player_caption'):
        setattr(ui, name, Var())
    ui.rules_206 = True
    ui.player_enabled = cfg['player_enabled']
    ui._last_auto_amount = None
    ui.stakes = ('10', '20', '40')
    ui._stake_combo = NS(settings=cfg['combo'], refresh=lambda *a: None)
    app.small_round_ui = NS(code_hole_base=Var(cfg['hole_base']))
    return ui


def main():
    seed, hands = int(sys.argv[2]), int(sys.argv[3])
    rng = random.Random(seed)
    cfg = profile(rng)
    ui = make_ui(cfg)
    tracker = FourEntryTracker(tuple(cfg['stakes']))
    strength = StrengthTracker()
    symbols = []
    ops, out = [], []
    bias = 0.5
    basis_pool = ('—', '0', '12', '37.5', '70', '123.45', '480', '1005')
    for i in range(hands):
        if i % 150 == 0:
            bias = rng.choice((0.3, 0.5, 0.5, 0.7))
        basis = {'average': rng.choice(basis_pool), 'count': rng.choice(basis_pool),
                 'amount': rng.choice(basis_pool)}
        ui.ratio_sources = {'count': basis['count'], 'amount': basis['amount']}
        from decimal import Decimal as D
        q = lambda: rng.choice((None, None, D('0'), D('12.5'), D('33.3333333333333333333333333'), D('70'), D('101.25')))  # noqa: E731
        current = {'average_exact': q(), 'manual_average': q(), 'auto_average': q(), 'count_dynamic': [], 'dynamic': []}
        b, p = rng.randint(0, 30), rng.randint(0, 30)
        small = {'active': rng.random() < 0.8, 'banker': b, 'player': p, 'net': D(rng.choice((-1234, -560, -15, 0, 80, -7))) + rng.choice((D('0'), D('0.5'))),
                 'wins': b, 'losses': p}
        state = tracker.preview()
        total = state['count']
        first = latest_first_group(total, 90)
        road = {'symbols': ''.join(symbols[first * 3:total])}
        sv = strength.view()
        sv['results'] = bytes(strength.results)
        ui.app.view = {'strength': sv, 'small_round': small}
        ui.update(state, current, road)
        details = [list(row) for row in detail_rows(ui._banker_quotes, ui._player_quotes)]
        shown = {'bank': ui.compact_bank_caption.get(), 'player': ui.compact_player_caption.get(),
                 'details': details, 'bet': ui.app.bet.get(), 'dir': ui.app.direction.get(),
                 'source': ui.selected_source}
        out.append(shown)
        edit = None
        if rng.random() < 0.15:
            edit = rng.choice(('', '5', '33', '100'))
            ui.app.bet.set(edit)
        sym = 'B' if rng.random() < bias else 'P'
        r = rng.random()
        stake = ui.app.bet.get() or '10'
        if r < 0.05:
            stake = '0.2'
        elif r < 0.25:
            stake = '0.1'
        shown['text'] = ui.text.get(); shown['compact_source'] = ui.compact_source.get(); shown['ratio_average'] = ui.ratio_average
        ops.append({'current': {k: (None if v is None else str(v)) for k, v in current.items() if k.endswith('average') or k == 'average_exact'}, 'small': {**small, 'net': str(small['net'])}, 'basis': basis, 'edit': edit, 'sym': sym, 'stake': stake, 'source': ui.selected_source})
        if stake == '0.2':
            continue
        tracker.consume(sym, stake, 'B', ui.selected_source, entry_rules_206=True)
        strength.consume(sym)
        symbols.append(sym)
    json.dump({'cfg': cfg, 'ops': ops, 'out': out}, sys.stdout, ensure_ascii=False)


if __name__ == '__main__':
    main()
