"""B121: independent display-only road pattern recognition and preferences."""
import json
import os
from pathlib import Path
from decimal import Decimal, InvalidOperation

NAMES = ("拍拍连", "单拍连", "闲转庄")
FILE = "pattern_entry_121.json"

def signals(runs):
    """Input is the existing non-tie run list; never mutate it or bet."""
    r = tuple(runs)
    found = []
    def match(symbols, low, exact):
        if len(r) < len(symbols):
            return False
        tail = r[-len(symbols):]
        return all(s == want and (n == m if e else n >= m)
                   for (s,n),want,m,e in zip(tail,symbols,low,exact))
    if match("BPBPBPB", (2,1,2,1,2,1,1), (0,0,0,0,0,0,1)):
        found.append(NAMES[0])
    # The user gave three consecutive B as the middle example;
    # minimum two has not been confirmed. Use the conservative >=3 rule.
    if match("PBPBPB", (1,1,1,3,1,1), (0,1,0,0,0,1)):
        found.append(NAMES[1])
    if match("BPBPBP", (2,1,2,2,1,1), (0,1,0,0,0,1)):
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
