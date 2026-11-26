"""B121: independent display-only road pattern recognition and preferences."""
import json
import os
from pathlib import Path
from decimal import Decimal, InvalidOperation

NAMES = ("拍拍连", "单拍连", "闲转庄")
PLAYER_PAT = "拍拍闲"
FILE = "pattern_entry_121.json"

class PatternModelTracker:
    """Replay non-tie roads, independently of accounting and stake progression."""
    def __init__(self):
        self.symbol = None
        self.length = 0
        self.pat_multi = 0
        self.pat_armed = False
        self.player_pat_reference = 0
        self.player_pat_ready = False
        self.player_pat_active = False
        self.player_phase = 0
        self.player_armed = False
        self.player_overlap = False
        self.single_phase = 0
        self.single_armed = False
        self.single_overlap = False

    def _close(self, symbol, length):
        if symbol == "B":
            # A confirmed singleton/multi/singleton triple is a reference,
            # never an entry on its first occurrence. A multi-B group
            # means any completed run of at least two bankers.
            if self.single_phase == 0 and length == 1:
                self.single_phase = 1
                self.single_overlap = False
            elif self.single_phase == 1 and length >= 2:
                self.single_phase = 2
                self.single_overlap = False
            elif self.single_phase == 2 and length == 1:
                self.single_armed = True
                # The last confirmed singleton is also the first singleton
                # of the next overlapping triple. No artificial group gap.
                self.single_phase = 1
                self.single_overlap = True
            elif self.single_phase == 1 and length == 1 and self.single_overlap:
                # Preserve the previously supported disjoint continuation:
                # one fresh singleton may take over the shared endpoint.
                self.single_overlap = False
            else:
                self.single_armed = False
                self.single_phase = 1 if length == 1 else 0
                self.single_overlap = False
            if length >= 2:
                self.pat_multi += 1
            else:
                # The singleton closes the preceding multi-B chain.
                # Expire the old reference, then independently check whether
                # the just-completed chain qualifies as a fresh reference.
                # Earlier history must not veto a newly completed model.
                self.pat_armed = self.pat_multi >= 2
                self.pat_multi = 0
        elif symbol == "P":
            if self.player_pat_active:
                if length == 1:
                    self.player_pat_active = False
                    self.player_pat_ready = False
                    self.player_pat_reference = 0
            elif self.player_pat_ready:
                if length >= 2:
                    self.player_pat_active = True
            elif length >= 2:
                self.player_pat_reference = min(2, self.player_pat_reference + 1)
            else:
                self.player_pat_ready = self.player_pat_reference == 2
                self.player_pat_reference = 0

            single = length == 1
            if self.player_phase == 0 and single:
                self.player_phase = 1
                self.player_overlap = False
            elif self.player_phase == 1 and not single:
                self.player_phase = 2
                self.player_overlap = False
            elif self.player_phase == 2 and single:
                # The confirmed last singleton is also a possible next start.
                self.player_armed = True
                self.player_phase = 1
                self.player_overlap = True
            elif self.player_phase == 1 and single and self.player_overlap:
                # Preserve the previously confirmed non-overlapping example.
                self.player_overlap = False
            else:
                self.player_armed = False
                self.player_phase = 1 if single else 0
                self.player_overlap = False

    def consume(self, symbol, length=1):
        if symbol in ("T", None):
            return
        if self.symbol == symbol:
            self.length += length
        else:
            if self.symbol is not None:
                self._close(self.symbol, self.length)
            self.symbol, self.length = symbol, length

    def pat(self):
        return (self.pat_armed and self.pat_multi >= 1
                and self.symbol == "B" and self.length == 1)

    def player_pat(self):
        return self.player_pat_active and self.symbol == "P" and self.length == 1

    def single_pat(self):
        return (self.single_armed and self.single_phase == 2
                and self.symbol == "B" and self.length == 1)

    def player_turn(self):
        return (self.player_armed and self.player_phase == 2
                and self.symbol == "P" and self.length == 1)


def signals(runs, models=None):
    """Three independently replayed patterns; first complete model is reference only."""
    r = tuple(runs)
    if models is None:
        models = PatternModelTracker()
        for symbol, length in r:
            models.consume(symbol, length)
    found = []
    if models.pat():
        found.append(NAMES[0])
    if models.single_pat():
        found.append(NAMES[1])
    if models.player_turn():
        found.append(NAMES[2])
    return tuple(found)

def validate(raw):
    raw = str(raw).strip()
    if not raw:
        return ""
    if len(raw) > 20:
        raise ValueError("注码最多20个字符")
    try:
        amount = Decimal(raw)
    except InvalidOperation as exc:
        raise ValueError("请输入非负数字或留空") from exc
    if not amount.is_finite() or amount < 0 or not all(c in "0123456789." for c in raw):
        raise ValueError("请输入非负数字或留空")
    return raw

def load(directory):
    try:
        raw = json.loads((Path(directory) / FILE).read_text(encoding="utf-8"))
    except (OSError, ValueError, TypeError):
        raw = {}
    if not isinstance(raw, dict):
        raw = {}
    out = {}
    for name in NAMES:
        try:
            out[name] = validate(raw.get(name, ""))
        except ValueError:
            out[name] = ""
    return out

def save(directory, values):
    clean = {name: validate(values.get(name, "")) for name in NAMES}
    path = Path(directory) / FILE
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        json.dump(clean, f, ensure_ascii=False)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)
    return clean

def display(active, values):
    return " / ".join(name + (" " + values[name] if values.get(name) else "")
                      for name in NAMES if name in active)
