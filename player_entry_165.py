"""B165: read-only Player captions, independent of actual Banker wagers."""
import json
import os
from pathlib import Path
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pattern_entry_121 import PLAYER_PAT, validate
from casino_road_141 import PATTERNS
from boll_entry_161 import NAME as BOLL
from player_entry_188 import THREE_OVER_EIGHT, PLAYER_STRENGTH

NEW = (
    ('P:BPPBP', '闲闲庄闲', 'BPPBP'),
    ('P:PBBPPBP', '庄庄闲闲庄闲', 'PBBPPBP'),
    ('P:PBPPBPP', '庄闲闲庄闲闲', 'PBPPBPP'),
    ('P:pat', PLAYER_PAT, None),
    ('P:three_over_eight', THREE_OVER_EIGHT, None),
    ('P:strength', PLAYER_STRENGTH, None),
)
FILE = 'player_entry_165.json'

def load(directory):
    try:
        raw = json.loads((Path(directory)/FILE).read_text(encoding='utf-8'))
        return {key: validate(raw.get(key, '')) for key, _, _ in NEW}
    except (OSError, ValueError, TypeError, AttributeError):
        return {key: '' for key, _, _ in NEW}

def save(directory, values):
    out = {key: validate(values.get(key, '')) for key, _, _ in NEW}
    path = Path(directory)/FILE
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix('.tmp')
    with tmp.open('w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)
    return out

def stake(average, manual=''):
    if manual != '':
        return validate(manual)
    try:
        value = Decimal(str(average))
        if value.is_finite() and value >= 0:
            # B178: round automatically calculated Player references to
            # nearest five dollars, half up. Explicit manual values stay exact.
            rounded = (value * Decimal('0.4') / Decimal(5)).quantize(
                Decimal(1), rounding=ROUND_HALF_UP) * Decimal(5)
            return format(rounded, '.0f')
    except (InvalidOperation, ValueError, TypeError):
        pass
    return ''

def quotes(state, average, manual, new_manual, casino_enabled=True, boll_enabled=False, reverse_enabled=None, linked_basis=None, linked_percent=None, unified=''):
    state = state or {}
    out = []
    if casino_enabled:
        matches = state.get('casino_rolling_matches') or ()
        for i, pattern in enumerate(PATTERNS['P'], 1):
            if ('P', pattern) in matches:
                out.append(('闲图形'+str(i), stake(average, manual.get('P:'+pattern, '') or unified)))
        tail = ''.join(c for c in (state.get('casino_rolling_tail') or '') if c in ('B','P'))
        for key, name, pattern in NEW:
            if pattern is not None and tail.endswith(pattern):
                out.append((name, stake(average, new_manual.get(key, '') or unified)))
    indicators = state.get('player_indicator_signals', ())
    for key, name, pattern in NEW:
        if pattern is None and (name in indicators or
                                (name == PLAYER_PAT and state.get('player_pat_signal'))):
            out.append((name, stake(average, new_manual.get(key, '') or unified)))
    from entry_ratio_154 import amount as linked_amount
    for key, flag in (('突破打单跳', 'reverse_single_signal'), ('两庄打闲', 'reverse_double_signal')):
        if state.get(flag) and (reverse_enabled or {}).get(key, True):
            explicit = manual.get(key, '') or unified
            value = (explicit or linked_amount(linked_basis, linked_percent) or ''
                     if linked_percent is not None else stake(average, explicit))
            out.append((key, value))
    if boll_enabled and (state.get('boll_entry_161') or (None,))[0] == 'P':
        out.append(('布林线', stake(average, manual.get(BOLL, '') or unified)))
    return tuple(out)

def pat_quotes(state, average, amounts, unified=''):
    if not (state or {}).get('player_pat_signal'):
        return ()
    return ((PLAYER_PAT, stake(average, amounts.get('P:pat', '') or unified)),)


def pair_quotes(state, average, manual, unified='', enabled=True):
    if not enabled or ('P', 'PPBB') not in ((state or {}).get('casino_rolling_matches') or ()):
        return ()
    return (('闲图形2', stake(average, (manual or {}).get('P:PPBB', '') or unified)),)


def label(items):
    from pair_entry_204 import display_name
    return ' / '.join((display_name(name) if name.endswith('买闲') else display_name(name) + ' 买闲') + (' ' + amount if amount else '')
                      for name, amount in items)

def banker_state(state):
    """Copy presentation input, keeping Player hints out of Banker arbitration."""
    if state is None:
        return None
    result = dict(state)
    if 'casino_rolling_matches' in result:
        result['casino_rolling_matches'] = tuple(
            pair for pair in result['casino_rolling_matches'] or () if pair[0] == 'B')
    return result

def settings(ui, parent, window, *, pat_only=False):
    tk, ttk = ui.app.tk, ui.app.ttk
    box = ttk.LabelFrame(parent, text='买闲图形｜空白=均负40%，手填优先｜仅字幕', padding=(8,6))
    box.pack(fill='x', pady=(0,4))
    box.columnconfigure(0, weight=1)
    fields = {}
    rows = tuple(row for row in NEW if row[1] == PLAYER_PAT) if pat_only else NEW
    for i, (key, name, _) in enumerate(rows):
        ttk.Label(box, text=name, foreground='#1558bb').grid(row=i, column=0, sticky='w')
        var = tk.StringVar(parent, value=ui.player_amounts.get(key,''))
        fields[key] = var
        ttk.Entry(box, textvariable=var, width=12).grid(row=i, column=1, padx=8)
    def store():
        try:
            ui.player_amounts = save(ui.switch_directory, {**ui.player_amounts, **{k:v.get() for k,v in fields.items()}})
        except (OSError, ValueError, TypeError) as exc:
            ui.app.messagebox.showerror('买闲注码保存失败', str(exc), parent=window)
            return
        if hasattr(ui.app, 'view'):
            view = ui.app.view
            ui.update(view.get('six_model'), view['modification']['current'], view.get('three_bead_road'))
    ttk.Button(box, text='保存买闲注码', command=store).grid(row=len(rows),column=0,columnspan=2,sticky='e',padx=8)
    return box
