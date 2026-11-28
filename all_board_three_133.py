"""B133 full-board three-bead overlay: six frozen formulas, every B/P bar.

A NEW independent advisory mode, not a modification of B61 fixed groups.
Preserves exactly the six existing B61 formulas (BBB and PBB excluded).
The pattern of the LAST THREE settled B/P hands predicts Banker on the NEXT
hand. No modulo-three gate; no banker-run gate; ties do not append a B/P bar.
Its stake is independent of the original four-model shared progression.
"""
import json
import os
from pathlib import Path
from six_model_61 import PATTERNS
from pattern_entry_121 import validate

NAME = "全盘三珠路"
SIX = frozenset(PATTERNS)
FILE = "all_board_three_133.json"
DEFAULT_AMOUNT = "20"


def signal(history_tail):
    """Return a matched six-formula token or empty string; history is B/P only."""
    seq = str(history_tail or "")[-3:]
    return seq if len(seq) == 3 and seq in SIX else ""


def load(directory, default=DEFAULT_AMOUNT):
    try:
        raw = json.loads((Path(directory) / FILE).read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            return default
        return validate(raw.get("stake", default))
    except (OSError, ValueError, TypeError):
        return default


def save(directory, value):
    amount = validate(value)
    path = Path(directory) / FILE
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    with tmp.open("w", encoding="utf-8") as handle:
        json.dump({"stake": amount}, handle, ensure_ascii=False)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(tmp,path)
    return amount
