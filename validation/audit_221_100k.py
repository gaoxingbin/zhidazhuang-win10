"""100,000-hand buy-point audit of 只打庄81858-221.

Every hand goes through the REAL Controller.record (ledger, 0.2 finance-only
rule, incremental buy-point cache) in a throw-away folder; no user data.

For every recorded hand the script checks, independently of the program code:

1. Detection: each Banker / Player condition the program reports equals an
   independent re-implementation written from the rule text, computed from the
   whole effective road (ties and 0.2 excluded, 0.1 included).
2. Display: the 221 presenter (买点明细 + 下一注), with the 买闲总开关 both OFF
   and ON, shows exactly the currently valid buy points: nothing missing,
   nothing left over from the previous hand; 二加一突破 sets 下一注 to 闲 and
   hides 打不同; with nothing valid, 下一注 is empty.
3. Rolling: at checkpoints the incremental state equals a fresh full replay.

Usage: python validation/audit_221_100k.py [hands] [report.json]
"""
import json
import random
import re
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path
from types import SimpleNamespace as NS

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'core')]

FIXED = ('BBP', 'BPB', 'BPP', 'PBP', 'PPB', 'PPP')
CASINO = {
    'B': ('PBP', 'BBPP', 'PBBBP', 'PBBPBBBB', 'PBPBBPBB'),
    'P': ('BPB', 'PPBB', 'BPPPB', 'PPPPPBBB', 'PBPPPBBB'),
}
PLAYER_TAILS = (('闲闲庄闲', 'BPPBP'), ('庄庄闲闲庄闲', 'PBBPPBP'), ('庄闲闲庄闲闲', 'PBPPBPP'))


# --------------------------------------------------------------------------
# Independent reference, written from the rule descriptions.
# --------------------------------------------------------------------------
def groups(road):
    """Completed groups and the current (open) group of an effective road."""
    out = [(m.group(0)[0], len(m.group(0))) for m in re.finditer(r'B+|P+', road)]
    return out[:-1], (out[-1] if out else (None, 0))


def kinds(lengths):
    return ''.join('s' if n == 1 else 'm' for n in lengths)


def trailing(text, char):
    return len(text) - len(text.rstrip(char))


def reference(road):
    done, (side, size) = groups(road)
    bank = kinds([n for s, n in done if s == 'B'])
    play = kinds([n for s, n in done if s == 'P'])
    new_b = side == 'B' and size == 1
    ref = {}
    # 三珠路买庄 (206): fixed groups of three from hand one, six shapes.
    ref['三珠路'] = len(road) % 3 == 0 and len(road) > 0 and road[-3:] in FIXED
    # 打不同: 单庄 + one or more multi-B groups as reference, then 单庄 + new 庄.
    ref['打不同'] = bool(new_b and re.search(r's.*ms$', bank))
    # 二加一: two singles + multi block as reference, then two singles + new 庄.
    two = False
    if new_b and trailing(bank, 's') == 2:
        head = bank[:-2]
        block = trailing(head, 'm')
        if block:
            two = trailing(head[:-block], 's') >= 2
    ref['二加一'] = two
    # 突破打单跳: three single 庄 then the fourth single 庄 → buy 闲.
    ref['突破打单跳'] = new_b and trailing(bank, 's') + 1 >= 4
    # 两庄打闲: current BB while the last completed multi-B group was exactly two.
    multi = [n for s, n in done if s == 'B' and n >= 2]
    ref['两庄打闲'] = side == 'B' and size == 2 and bool(multi) and multi[-1] == 2
    # 拍拍庄 (拍拍连): >=2 multi-B groups, single 庄, >=1 multi group, new 庄.
    ref['拍拍连'] = bool(new_b and re.search(r'mmsm+$', bank))
    # 闲转庄: 单闲 多闲 单闲 reference, then 单闲 多闲 and a new 闲.
    ref['闲转庄'] = bool(side == 'P' and size == 1 and re.search(r'sms(s?ms)*s?m$', play))
    # Rolling casino shapes on the latest effective hands.
    ref['casino'] = tuple((s, p) for s in 'BP' for p in CASINO[s] if road.endswith(p))
    # Player indicators.
    def above(r):
        return r[-3:].count('P') * 8 > r[-8:].count('P') * 3

    def strong(r):
        return len(r) >= 20 and r[-20:].count('P') >= 11 and r[-10:].count('P') >= 6
    indicators = []
    if road.endswith('P'):
        prev = road[:-1]
        if len(prev) >= 8 and above(road) and not above(prev):
            indicators.append('三穿八买闲')
        if strong(road) and not strong(prev):
            indicators.append('庄闲强弱买闲')
    ref['indicators'] = tuple(indicators)
    ref['player_tails'] = tuple(name for name, p in PLAYER_TAILS if road.endswith(p))
    # 单闲买庄: B P BB+ P at the end.
    ref['单闲买庄'] = bool(re.search(r'BPB{2,}P$', road))
    # Any Banker buy point is blocked by three or more consecutive 闲.
    ref['blocked'] = road.endswith('PPP')
    return ref


# --------------------------------------------------------------------------
class Var:
    def __init__(self, value=''):
        self.value = value

    def get(self):
        return self.value

    def set(self, value):
        self.value = str(value)


def presenter(folder, player_enabled):
    from six_model_ui_63 import SixModelUI
    from entry_switches_134 import defaults as switches
    from entry_amounts_153 import defaults
    ui = SixModelUI.__new__(SixModelUI)
    app = NS(bet=Var(''), direction=Var('庄'))
    ui.app = app
    app.six_model_ui = ui
    ui.switch_directory = folder
    ui.enabled = {name: True for name in switches()}  # every buy point ON
    ui.entry_amounts = defaults()
    ui.entry_amounts.update({'突破打单跳': '60'})
    ui.ratio_percent = None
    ui.ratio_average = '100'
    ui.ratio_source = 'average'
    ui.ratio_sources = {'count': '200', 'amount': '300'}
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
    ui.player_enabled = player_enabled
    ui._last_auto_amount = None
    return ui


def expected_banker(ref, state):
    """Banker 买点明细 names the 206/221 rules must show for the next hand."""
    if ref['blocked']:
        return set()
    names = set()
    if ref['三珠路']:
        names.add('三珠路买庄')
    if ref['打不同'] and not ref['突破打单跳']:
        names.add('打不同')
    if ref['二加一']:
        names.add('二加一')
    if ref['拍拍连']:
        names.add('拍拍连')
    if ref['闲转庄']:
        names.add('闲转庄')
    for i, p in zip('一二三四五', CASINO['B']):
        if ('B', p) in ref['casino']:
            shape = ''.join('庄' if c == 'B' else '闲' for c in p)
            names.add(f'赌场图形第{i}式（{shape}）')
    if ref['单闲买庄']:
        names.add('单闲买庄')
    boll = (state or {}).get('boll_entry_161')
    if boll and boll[0] == 'B':
        names.update('布林线' + t + '买庄' for t in boll[1] if t != '中轨')
    return names


def expected_player(ref, state, player_enabled):
    names = set()
    if ref['突破打单跳']:
        names.add('突破打单跳')
    if player_enabled:
        if (state or {}).get('player_pat_signal'):
            names.add('拍拍闲')
        if ('P', 'PPBB') in ref['casino']:
            names.add('闲图形2')
        boll = (state or {}).get('boll_entry_161')
        if boll and boll[0] == 'P':
            names.add('布林线' + '／'.join(boll[1]))
    return names


KEYS = ('count', 'models', 'graph_models', 'casino_rolling_tail', 'casino_rolling_matches',
        'reverse_single_signal', 'reverse_double_signal', 'player_indicator_signals',
        'player_pat_signal', 'boll_entry_161', 'pat_success_count', 'full_board_pattern')


def run(hands, report_path):
    from app_controller import Controller
    from four_entry_120 import FourEntryTracker
    from entry_rules_206 import banker_state
    rng = random.Random(81858221)
    stakes = ('0.1',) * 6 + ('0.2',) + ('15', '30', '45', '60', '100', '8')
    road = ''
    counts = Counter()
    mismatches = []
    started = time.monotonic()

    def bad(n, kind, detail):
        counts['mismatch:' + kind] += 1
        if len(mismatches) < 40:
            mismatches.append({'hand': n, 'kind': kind, 'road_tail': road[-16:], 'detail': detail})

    with tempfile.TemporaryDirectory(prefix='audit221-', ignore_cleanup_errors=True) as data, \
            tempfile.TemporaryDirectory(prefix='audit221ui-', ignore_cleanup_errors=True) as ui_folder:
        controller = Controller(data)
        uis = {False: presenter(ui_folder, False), True: presenter(ui_folder, True)}
        try:
            for n in range(1, hands + 1):
                x = rng.random()
                outcome = 'B' if x < 0.4586 else 'P' if x < 0.9048 else 'T'
                stake = rng.choice(stakes)
                view = controller.record(outcome, bet=stake)
                counts['hand:' + outcome] += 1
                if outcome == 'T':
                    continue
                if stake == '0.2':
                    counts['finance_only_0.2'] += 1
                    if view.get('finance_only_record') is not True:
                        bad(n, '0.2-not-finance-only', stake)
                    continue
                if stake == '0.1':
                    counts['stake_0.1_in_pattern'] += 1
                road += outcome
                state = view['six_model']
                ref = reference(road)
                if state['count'] != len(road):
                    bad(n, 'count', [state['count'], len(road)])
                if state['casino_rolling_tail'] != road[-8:]:
                    bad(n, 'tail', [state['casino_rolling_tail'], road[-8:]])
                b206 = banker_state(state)
                got = {
                    '三珠路': '三珠路' in (b206['models'] or ()) or (ref['blocked'] and ref['三珠路']),
                    '打不同': '打不同' in state['models'],
                    '二加一': '二加一' in state['models'],
                    '突破打单跳': state['reverse_single_signal'],
                    '两庄打闲': state['reverse_double_signal'],
                    '拍拍连': '拍拍连' in state['graph_models'],
                    '闲转庄': '闲转庄' in state['graph_models'],
                    'casino': tuple(state['casino_rolling_matches']),
                    'indicators': tuple(state['player_indicator_signals']),
                    'player_tails': tuple(name for name, p in PLAYER_TAILS
                                          if state['casino_rolling_tail'].endswith(p)),
                    'blocked': state['casino_rolling_tail'].endswith('PPP'),
                }
                for key, value in got.items():
                    if value != ref[key]:
                        bad(n, 'detect:' + key, {'program': value, 'reference': ref[key]})
                for key in ('三珠路', '打不同', '二加一', '突破打单跳', '两庄打闲', '拍拍连', '闲转庄', '单闲买庄'):
                    if ref[key]:
                        counts['signal:' + key] += 1
                for side, p in ref['casino']:
                    counts['signal:赌场图形' + side + ':' + p] += 1
                for name in ref['indicators'] + ref['player_tails']:
                    counts['signal:' + name] += 1
                if state.get('player_pat_signal'):
                    counts['signal:拍拍闲'] += 1
                if state.get('boll_entry_161'):
                    counts['signal:布林线' + state['boll_entry_161'][0]] += 1
                if ref['blocked']:
                    counts['blocked_PPP'] += 1
                # ---- display layer (买点明细 / 下一注) for both switch settings
                road_view = view['three_bead_road']
                single_seen = bool(re.search(r'BPB{2,}P$', ''.join(road_view.get('symbols') or '')))
                if single_seen != ref['单闲买庄']:
                    bad(n, 'detect:单闲买庄', {'program': single_seen, 'reference': ref['单闲买庄'],
                                             'page_symbols': len(road_view.get('symbols') or '')})
                for player_on, ui in uis.items():
                    ui.update(state, None, road_view)
                    banker = {q['name'] for q in ui._banker_quotes}
                    player = {name for name, _ in ui._player_quotes}
                    want_b = expected_banker(ref, state)
                    want_p = expected_player(ref, state, player_on)
                    tag = 'ON' if player_on else 'OFF'
                    if banker != want_b:
                        bad(n, 'display-banker-' + tag, {'shown': sorted(banker), 'expected': sorted(want_b)})
                    if player != want_p:
                        bad(n, 'display-player-' + tag, {'shown': sorted(player), 'expected': sorted(want_p)})
                    direction = ui.app.direction.get()
                    if direction != ('闲' if ref['突破打单跳'] else '庄'):
                        bad(n, 'next-direction-' + tag, direction)
                    if ref['突破打单跳'] and ui.app.bet.get() != '60':
                        bad(n, 'next-amount-breakthrough-' + tag, ui.app.bet.get())
                    if not banker and not ref['突破打单跳'] and ui.app.bet.get() != '':
                        bad(n, 'next-not-cleared-' + tag, ui.app.bet.get())
                    if '打不同' in ui.compact_bank_caption.get() and ref['突破打单跳']:
                        bad(n, 'different-shown-with-breakthrough-' + tag, ui.compact_bank_caption.get())
                if ref['突破打单跳']:
                    counts['next_bet_player_breakthrough'] += 1
                if not want_b and not ref['突破打单跳']:
                    counts['hands_with_no_buy_point'] += 1
                # ---- rolling == fresh replay
                if n % 10000 == 0 or n == hands:
                    fresh = FourEntryTracker(controller.six_model_stakes())
                    for c in road:
                        fresh_state = fresh.consume(c)
                    for key in KEYS:
                        a, b = state.get(key), fresh_state.get(key)
                        if (tuple(a) if isinstance(a, (list, tuple)) else a) != \
                                (tuple(b) if isinstance(b, (list, tuple)) else b):
                            bad(n, 'replay:' + key, {'rolling': str(a), 'fresh': str(b)})
                    counts['replay_checkpoints'] += 1
                    print(f'{n}/{hands} hands, effective={len(road)}, '
                          f'mismatches={sum(v for k, v in counts.items() if k.startswith("mismatch"))}, '
                          f'{time.monotonic() - started:.0f}s', flush=True)
        finally:
            controller.close(make_backup=False)
    total_bad = sum(v for k, v in counts.items() if k.startswith('mismatch'))
    report = {
        'edition': __import__('edition').NAME, 'hands': hands, 'effective_hands': len(road),
        'seed': 81858221, 'mismatches_total': total_bad, 'counts': dict(sorted(counts.items())),
        'first_mismatches': mismatches, 'elapsed_seconds': round(time.monotonic() - started, 1),
    }
    Path(report_path).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({k: report[k] for k in ('edition', 'hands', 'effective_hands', 'mismatches_total')},
                     ensure_ascii=False))
    return total_bad


if __name__ == '__main__':
    hands = int(sys.argv[1]) if len(sys.argv) > 1 else 100000
    out = sys.argv[2] if len(sys.argv) > 2 else 'audit_221_100k.json'
    sys.exit(1 if run(hands, out) else 0)
