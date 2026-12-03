"""Oracle: desktop 215 buy-point caption (206 rules, default settings, 买闲总开关 off).
Replays FourEntryTracker exactly as the controller does, then runs the presenter
steps of SixModelUI._sync_original_bet / refresh_dual_caption with default settings.
Output per hand: caption, suggested amount, ledger source, autofill action."""
import sys, json, random, re
import os; R=os.environ.get('DESKTOP') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0]=[R,os.path.join(R,'core')]
from four_entry_120 import FourEntryTracker
from entry_rules_206 import banker_state, banker_quotes, bollinger_state
from entry_ratio_154 import proposal as ratio_proposal
from entry_switches_134 import defaults as switch_defaults
from entry_amounts_153 import defaults as amount_defaults
from pattern_entry_121 import NAMES as GRAPH_NAMES
from single_player_entry_193 import NAME as SINGLE, signal as single_signal
from boll_entry_161 import quote as boll_quote
from upgrade_ui_181 import apply_unified
from banker_rules_205 import banker_offer
from rolling_entry_143 import input_amount, ledger_source
from three_bead_road_63 import latest_first_group

def presenter(state, symbols, enabled, manual, graph, casino_amount='', casino_enabled=True, progression=''):
    total = state['count']; first = latest_first_group(total, 90)
    road = {'symbols': ''.join(symbols[first*3:total])}
    bank_state = banker_state(state)
    selected = ratio_proposal(bank_state, graph, '20', enabled, road, casino_amount, casino_enabled, manual, '—', None)
    single = enabled.get(SINGLE, True) and single_signal(road)
    if single:
        selected = dict(name=SINGLE, direction='B', count=1 + (selected or {}).get('count', 0), amount=manual.get(SINGLE, '') or '', entry_amount_override=True, manual_stake=bool(manual.get(SINGLE, '')))
    boll = boll_quote(bollinger_state(state, False), enabled, manual, '—', None)
    if boll and boll['direction'] == 'P': boll = None
    if selected and selected.get('direction') == 'P': selected = None
    if selected is None and boll and boll['direction'] == 'B': selected = boll
    selected, _, boll = apply_unified(selected, (), boll, {})
    recent = state.get('casino_rolling_tail', '')[-3:].encode('ascii')
    selected = banker_offer(selected, recent, progression); boll = banker_offer(boll, recent, progression)
    if recent.endswith(b'PPP'): single = False
    quotes = banker_quotes(bank_state, enabled, graph, manual, casino_amount, casino_enabled, '—', None, None, recent, progression, single, boll)
    caption = ' / '.join(q['name'] + ' ' + (q.get('amount') or '未设注码') + ('（自动胜进）' if q.get('automatic_progression') else '') for q in quotes)
    manual_choice = len(quotes) > 1
    return dict(caption=caption, suggested=None if manual_choice else input_amount(selected), source=ledger_source(selected))

if __name__ == '__main__':
    seed, n = int(sys.argv[1]), int(sys.argv[2]); rnd = random.Random(seed)
    enabled = switch_defaults(); manual = amount_defaults(); graph = {k: '' for k in GRAPH_NAMES}
    cfg = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
    enabled.update(cfg.get('enabled', {})); manual.update(cfg.get('manual', {})); graph.update(cfg.get('graph', {}))
    casino_amount = cfg.get('casinoAmount', ''); casino_enabled = cfg.get('casinoEnabled', True); progression = cfg.get('progression', '')
    t = FourEntryTracker(tuple(cfg.get('stakes', ('10', '20', '40')))); symbols = []; ops = []; out = []
    bias = 0.5
    for i in range(n):
        if i % 200 == 0: bias = rnd.choice([0.3, 0.5, 0.5, 0.7])
        state = t.preview(); p = presenter(state, symbols, enabled, manual, graph, casino_amount, casino_enabled, progression)
        out.append(p)
        sym = 'B' if rnd.random() < bias else 'P'
        r = rnd.random()
        stake = (p['suggested'] if p['suggested'] else '10') if r < 0.6 else ('0.2' if r < 0.65 else ('0' if r < 0.7 else str(rnd.randint(1, 30) * 10)))
        ops.append([sym, stake, p['source']])
        if stake == '0.2': continue
        t.consume(sym, stake, 'B', p['source'], entry_rules_206=True); symbols.append(sym)
    json.dump({'ops': ops, 'out': out, 'cfg': cfg}, sys.stdout, ensure_ascii=False)
