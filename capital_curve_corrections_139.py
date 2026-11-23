"""B139: editable absolute-value capital curves without altering the real ledger.

Sources of automatic changes remain the original immutable daily-close snapshots.
Manual starting/current amounts act as read-only chart corrections, saved in a
separate atomic JSON file. Once today's amount is corrected, subsequent daily
closes add their observed delta to the corrected amount (no double counting).
"""
from datetime import datetime
from decimal import Decimal
from pathlib import Path
import json
import os
import tempfile

from daily_close_log_102 import number, shown

SCHEMA = 1
FILE_NAME = "daily_capital_curve_edits_139.json"


def _time(text):
    return datetime.fromisoformat(text).timestamp()


class CapitalCurveEdits:
    def __init__(self, directory):
        self.path = Path(directory) / FILE_NAME
        self.rounds = {}
        self.audit = []
        if self.path.exists():
            data = json.loads(self.path.read_text(encoding="utf-8"))
            if data.get("schema") != SCHEMA or not isinstance(data.get("rounds"), dict):
                raise ValueError("曲线金额修正文件格式错误，未覆盖原文件")
            rounds = data["rounds"]
            for key, item in rounds.items():
                _time(key)
                if not isinstance(item, dict):
                    raise ValueError("曲线金额修正记录无效")
                if "start" in item:
                    validate_amount(item["start"])
                if "now" in item:
                    correction = item["now"]
                    if not isinstance(correction, dict):
                        raise ValueError("曲线当前金额修正记录无效")
                    validate_amount(correction["value"])
                    number(correction["raw_anchor"])
                    _time(correction["anchor_at"])
            self.rounds = rounds
            self.audit = data.get("audit", [])
            if not isinstance(self.audit, list):
                raise ValueError("资金曲线修正日志格式错误")

    def save(self, start_key, current_key, start_amount, current_amount,
             raw_current, anchor_at):
        """One atomic operation for both fields; no calls to funds/ledger APIs."""
        start_amount = shown(validate_amount(start_amount))
        current_amount = shown(validate_amount(current_amount))
        raw_current = shown(number(raw_current))
        _time(start_key)
        _time(current_key)
        _time(anchor_at)
        new = {key: dict(row) for key, row in self.rounds.items()}
        new.setdefault(start_key, {})["start"] = start_amount
        now = {"value": current_amount, "raw_anchor": raw_current,
               "anchor_at": anchor_at}
        new.setdefault(current_key, {})["now"] = now
        audit = self.audit + [{
            "saved_at": datetime.now().astimezone().isoformat(timespec="seconds"),
            "start_round": start_key, "end_round": current_key,
            "start": start_amount, "now": current_amount,
            "raw_anchor": raw_current, "anchor_at": anchor_at,
        }]
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temp = None
        try:
            with tempfile.NamedTemporaryFile("w", encoding="utf-8",
                    dir=self.path.parent, prefix=".capital_edit_", suffix=".tmp",
                    delete=False) as file:
                temp = Path(file.name)
                json.dump({"schema": SCHEMA, "rounds": new,
                           "audit": audit[-200:]}, file, ensure_ascii=False, indent=2)
                file.flush()
                os.fsync(file.fileno())
            os.replace(temp, self.path)
        finally:
            if temp is not None and temp.exists():
                temp.unlink()
        self.rounds, self.audit = new, audit[-200:]


def validate_amount(value):
    val = number(value)
    if val < 0:
        raise ValueError("起始和当前资金应是非负的实际资金金额")
    return val


def raw_segments(rows, rounds):
    """Read existing B119 series and reconstruct original absolute balances."""
    current, history, archived = rounds.series(rows)
    if not history:
        return []
    segments = []
    for base, end, relative in archived:
        start_raw = number(base["balance"])
        segments.append({
            "key": base["closed_at"], "archived": True,
            "points": [(stamp, start_raw + number(delta)) for stamp, delta in relative]})
    baseline = (rounds.ends[-1] if rounds.ends else
                min(rows, key=lambda r: _time(r["closed_at"])))
    start_raw = number(baseline["balance"])
    segments.append({
        "key": baseline["closed_at"], "archived": False,
        "points": [(stamp, start_raw + number(delta)) for stamp, delta in current]})
    return segments


def corrected_segments(raw, edits):
    """Apply independent overrides; propagate future RAW daily changes."""
    result = []
    previous_end = None
    for segment in raw:
        points = segment["points"]
        if not points:
            continue
        raw_first = points[0][1]
        row = edits.rounds.get(segment["key"], {})
        if "start" in row:
            start = number(row["start"])
        else:
            start = previous_end if previous_end is not None else raw_first
        corrected = []
        anchor = row.get("now")
        for stamp, raw_val in points:
            if anchor and _time(stamp) >= _time(anchor["anchor_at"]):
                val = number(anchor["value"]) + (raw_val - number(anchor["raw_anchor"]))
            else:
                val = start + (raw_val - raw_first)
            corrected.append((stamp, val))
        if anchor and _time(anchor["anchor_at"]) <= _time(points[0][0]):
            # If both editable amounts were anchored at the original first
            # closing event, show the starting funds AND corrected "now"
            # amount at that first date. Keep both even after future days
            # arrive so the originally entered start never disappears.
            corrected.insert(0, (points[0][0], start))
        previous_end = corrected[-1][1]
        result.append({**segment, "points": corrected,
                       "start_balance": corrected[0][1],
                       "current_balance": corrected[-1][1],
                       "raw_current": points[-1][1],
                       "anchor_at": points[-1][0]})
    return result


def combined_history(segments):
    points = []
    for segment in segments:
        for stamp, amount in segment["points"]:
            if points and points[-1] == (stamp, amount):
                continue
            points.append((stamp, amount))
    return points
