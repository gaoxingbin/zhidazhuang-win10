"""B141: independent advisory road patterns; never writes ledger or actual bet."""
import json
import os
from pathlib import Path
from pattern_entry_121 import validate
from all_board_three_133 import NAME as FULL_NAME, signal as full_signal
from seven_entry_132 import FOUR_NAMES, GRAPH_NAMES

NAME = "赌场图形"
PATTERNS = {
    "B": ("PBP", "BBPP", "PBBBP", "PBBPBBBB", "PBPBBPBB"),
    "P": ("BPB", "PPBB", "BPPPB", "PPPPPBBB", "PBPPPBBB"),
}
FILE = "casino_road_141.json"

def matched_patterns(symbols):
    """B142: independently test all ten frozen patterns at every effective hand."""
    tail = "".join(c for c in (symbols or "") if c in "BP")[-8:]
    return tuple((side, p) for side, patterns in PATTERNS.items()
                 for p in patterns if tail.endswith(p))

def direction_for_matches(matches):
    sides = tuple(dict.fromkeys(side for side, _ in matches))
    return sides[0] if len(sides) == 1 else ""

def signal(symbols):
    return direction_for_matches(matched_patterns(symbols))

def load(directory):
    try:
        raw = json.loads((Path(directory) / FILE).read_text(encoding="utf-8"))
        return validate(raw.get("stake", "")), raw.get("enabled", True) is True
    except (OSError, ValueError, TypeError, AttributeError):
        return "", True

def save(directory, amount, enabled):
    amount = validate(amount)
    path = Path(directory) / FILE
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        json.dump({"stake": amount, "enabled": bool(enabled)}, f, ensure_ascii=False)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)
    return amount, bool(enabled)

def hint(state, graph_amounts, full_amount, enabled, road, casino_amount,
         casino_enabled, legacy_selected):
    """Return a display proposal only. Count unique enabled recognizer names."""
    state = state or {}
    enabled = enabled or {}
    active = set()
    if state.get("active", True):
        active.update(n for n in state.get("models", ()) or ()
                      if n in FOUR_NAMES and enabled.get(n, True))
    active.update(n for n in state.get("graph_models", ()) or ()
                  if n in GRAPH_NAMES and enabled.get(n, True))
    if enabled.get(FULL_NAME, True) and full_signal(state.get("full_board_pattern")):
        active.add(FULL_NAME)
    road = road or {}
    # Controller supplies the newest page of the real B/P ledger.
    side = ""
    if casino_enabled:
        if "casino_rolling_matches" in state:
            side = direction_for_matches(state["casino_rolling_matches"])
        elif road.get("last_group"):
            side = signal(road.get("symbols"))
    if side:
        active.add(NAME)
    if "拍拍连" in active:
        chosen = {"name": "拍拍连", "amount": (graph_amounts or {}).get("拍拍连", ""),
                  "direction": "B"}
    elif NAME in active:
        chosen = {"name": NAME, "amount": casino_amount, "direction": side}
    elif legacy_selected:
        chosen = dict(legacy_selected, direction="B")
    else:
        return None
    chosen["count"] = len(active)
    return chosen

def format_hint(proposal, legacy_selected=None):
    if not proposal:
        return ""
    n = proposal["count"]
    suffix = "②③④⑤⑥⑦⑧⑨"[n-2] if 2 <= n <= 9 else ("(%d)" % n if n > 1 else "")
    name = proposal["name"] + suffix
    # Keep the existing compact label when the adjacent actual amount already
    # represents this same old source; otherwise show the independent amount.
    if (legacy_selected and proposal["name"] != NAME
            and legacy_selected["name"] == proposal["name"]
            and str(legacy_selected["amount"]) == str(proposal["amount"])):
        return name
    side = "庄" if proposal["direction"] == "B" else "闲"
    amount = str(proposal.get("amount") or "")
    return name + " 买" + side + (" " + amount if amount else " 未设注码")
