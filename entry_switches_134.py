"""B134 eight independent advisory signal enable switches; no ledger changes.

A separate atomic JSON preference in the existing edition's data folder.
An absent or invalid file defaults to all eight original entry signals ON.
"""
import json
import os
from pathlib import Path

from eight_entry_133 import EIGHT_NAMES
from boll_entry_161 import NAME as BOLL
from single_player_entry_193 import NAME as SINGLE_PLAYER

REVERSE_NAMES = ('突破打单跳', '两庄打闲')
SWITCH_NAMES = EIGHT_NAMES + REVERSE_NAMES + (BOLL, SINGLE_PLAYER)

FILE = "eight_entry_switches_134.json"


def defaults():
    return {**{name: True for name in EIGHT_NAMES + REVERSE_NAMES}, BOLL: False, SINGLE_PLAYER: True}


def load(directory):
    enabled = defaults()
    if directory is None:
        return enabled
    try:
        raw = json.loads((Path(directory) / FILE).read_text(encoding="utf-8"))
        if isinstance(raw, dict):
            for name in SWITCH_NAMES:
                if type(raw.get(name)) is bool:
                    enabled[name] = raw[name]
    except (OSError, ValueError, TypeError):
        pass
    return enabled


def save(directory, values):
    enabled = defaults()
    for name in SWITCH_NAMES:
        val = values.get(name, enabled[name])
        if type(val) is not bool:
            raise ValueError("买点开关必须是开启或关闭")
        enabled[name] = val
    path = Path(directory) / FILE
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    try:
        with temp.open("w", encoding="utf-8") as f:
            json.dump(enabled, f, ensure_ascii=False, sort_keys=True)
            f.flush()
            os.fsync(f.fileno())
        os.replace(temp, path)
    finally:
        if temp.exists():
            temp.unlink()
    return enabled
