"""B121: independent display-only road pattern recognition and preferences."""
import json
import os
from pathlib import Path
from decimal import Decimal, InvalidOperation

NAMES = ("拍拍连", "单拍连", "闲转庄")
FILE = "pattern_entry_121.json"

class PatternModelTracker:
    """Replay non-tie roads, independently of accounting and stake progression."""
    def __init__(self):
        self.symbol = None
        self.length = 0
        self.pat_multi = 0
        self.pat_armed = False
        self.player_phase = 0
        self.player_armed = False

    def _close(self, symbol, length):
        if symbol == "B":
            if length >= 2:
                self.pat_multi += 1
            else:
                # A singleton ends the initial chain or invalidates a live model.
                self.pat_armed = not self.pat_armed and self.pat_multi >= 2
                self.pat_multi = 0
        elif symbol == "P":
            single = length == 1
            if self.player_phase == 0 and single:
                self.player_phase = 1
            elif self.player_phase == 1 and not single:
                self.player_phase = 2
            elif self.player_phase == 2 and single:
                # The first complete triple only establishes the reference.
                # Later complete triples leave the reference armed.
                self.player_armed = True
                self.player_phase = 0
            else:
                self.player_armed = False
                self.player_phase = 1 if single else 0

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

    def player_turn(self):
        return (self.player_armed and self.player_phase == 2
                and self.symbol == "P" and self.length == 1)


def signals(runs, models=None):
    """Existing single-pattern rule plus two independently replayed models."""
    r = tuple(runs)
    if models is None:
        models = PatternModelTracker()
        for symbol, length in r:
            models.consume(symbol, length)
    found = []
    if models.pat():
        found.append(NAMES[0])
    # Preserve B122 single-pattern rule exactly, including the >=3 middle run.
    tail = r[-6:]
    if len(tail) == 6 and all(
        s == want and (n == m if exact else n >= m)
        for (s, n), want, m, exact in zip(
            tail, "PBPBPB", (1,1,1,3,1,1), (0,1,0,0,0,1))
    ):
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
