"""81858-102 手动收盘日志：仅在独立 JSON 内存放真实余额与口差快照。

不接触 controller 的 record、cash、virtual 或 ledger，不写入下注计算。
每个本机日历日保留最新一次收盘；备注可独立修改。
"""
from datetime import datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
import json
import os
import tempfile

FILE_NAME = "daily_close_log_102.json"


def number(value):
    """保留精度，拒绝非有限值。"""
    try:
        result = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ValueError("收盘金额不是有效数字") from exc
    if not result.is_finite():
        raise ValueError("收盘金额必须为有限数字")
    return result


def shown(value, sign=False):
    n = number(value)
    s = format(n.normalize(), "f")
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    if s in ("-0", ""):
        s = "0"
    return ("+" if sign and n > 0 else "") + s


def wind(diff):
    diff = int(diff)
    return ("上风" + str(diff) + "口" if diff > 0
            else "下风" + str(-diff) + "口" if diff < 0 else "平衡0口")


def view_snapshot(view, clock=None, note=""):
    """只取已经计算好的真实赌场余额、当前庄闲差和加权均负。"""
    c = view["modification"]["current"]
    now = clock or datetime.now().astimezone()
    avg = c.get("average")
    avg = None if avg in (None, "", "—", "-") else shown(avg)
    return {
        "day": now.date().isoformat(),
        "closed_at": now.isoformat(timespec="seconds"),
        "balance": shown(view["funds"]),
        "diff": int(c["diff"]),
        "money_round": int(c["money_number"]),
        "weighted_average": avg,
        "note": str(note),
    }


def describe(today, yesterday=None):
    """根据两次手动收盘计算；跨回合与零口差时绝不做虚假除法。"""
    result = dict(today)
    result.update(previous_day=None, previous_balance=None,
                  previous_wind=None, balance_change=None,
                  hand_change=None, per_hand=None, relation="—",
                  explanation="第一次收盘，保存真实账户余额和当前口差作为对比基准。")
    if yesterday is None:
        return result
    result["previous_day"] = yesterday["day"]
    result["previous_balance"] = yesterday["balance"]
    result["previous_wind"] = wind(yesterday["diff"])
    change = number(today["balance"]) - number(yesterday["balance"])
    result["balance_change"] = shown(change, sign=True)
    cash_desc = ("真实资产增加" if change > 0 else "真实资产减少" if change < 0
                 else "真实资产未变")
    words = cash_desc + shown(abs(change)) + "元"
    if today["money_round"] != yesterday["money_round"]:
        result["explanation"] = words + "；资金回合已经切换，口数变化及每口均额不作跨回合比较。"
        return result
    hands = int(today["diff"]) - int(yesterday["diff"])
    result["hand_change"] = hands
    word = "改善" if hands > 0 else "恶化" if hands < 0 else "不变"
    words += "；庄闲差" + word + str(abs(hands)) + "口"
    if hands == 0:
        result["explanation"] = words + "；口差没有变化，无法计算每口平均资金变化。"
        return result
    # Keep the actual signed balance change; hand movement is only a magnitude.
    per = change / Decimal(abs(hands))
    rounded = per.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    result["per_hand"] = f"{rounded:+.2f}" if rounded else "0.00"
    words += "；每净变化1口对应资金盈亏" + result["per_hand"] + "元"
    avg = today.get("weighted_average")
    if avg is not None:
        reference = number(avg)
        # Keep the historical comparison with positive weighted mean by magnitude.
        magnitude = abs(per)
        relation = "高于" if magnitude > reference else "低于" if magnitude < reference else "等于"
        result["relation"] = relation
        words += "，" + relation + "当天加权均负" + shown(reference) + "元"
    else:
        words += "；当前加权均负无有效数字，暂不比较"
    if (hands > 0 and change < 0) or (hands < 0 and change > 0):
        words += "；注意：资产变化与口差方向不一致"
    result["explanation"] = words + "。余额变化包括存取款影响，本日志不自动将其认定为下注净盈利。"
    return result


class DailyCloseLog:
    def __init__(self, data_directory):
        self.path = Path(data_directory) / FILE_NAME
        self.rows = []
        self.load_error = None
        self._load()

    def _load(self):
        if not self.path.exists():
            return
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            if data.get("schema") != 1 or not isinstance(data.get("rows"), list):
                raise ValueError("收盘日志文件格式错误")
            rows = data["rows"]
            days = set()
            for row in rows:
                day = row["day"]
                if day in days:
                    raise ValueError("存在重复日期")
                days.add(day)
                datetime.strptime(day, "%Y-%m-%d")
                number(row["balance"])
                int(row["diff"])
                int(row["money_round"])
                if row.get("weighted_average") is not None:
                    number(row["weighted_average"])
                if not isinstance(row.get("note", ""), str):
                    raise ValueError("备注格式错误")
            self.rows = sorted(rows, key=lambda row: row["day"])
        except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as exc:
            # Do not overwrite a damaged file; user can restore it externally.
            self.load_error = "日志读取失败，已禁止覆盖原文件：" + str(exc)

    def _store(self):
        if self.load_error:
            raise ValueError(self.load_error)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = None
        try:
            with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=self.path.parent,
                                             prefix=".daily_close_", suffix=".tmp",
                                             delete=False) as output:
                temporary = Path(output.name)
                json.dump({"schema": 1, "rows": self.rows}, output,
                          ensure_ascii=False, indent=2)
                output.flush()
                os.fsync(output.fileno())
            os.replace(temporary, self.path)
        finally:
            if temporary and temporary.exists():
                temporary.unlink()

    def close(self, view, now=None, note=""):
        if self.load_error:
            raise ValueError(self.load_error)
        row = view_snapshot(view, clock=now, note=note)
        if self.rows and row["day"] < self.rows[-1]["day"]:
            raise ValueError("系统日期早于现有收盘日期，请核对电脑日期。")
        old = next((item for item in self.rows if item["day"] == row["day"]), None)
        if old and not note:
            row["note"] = old.get("note", "")
        # The manual snapshot is authoritative for the already settled hand.
        row["close_source"] = "manual"
        request = (view.get("commission") or {}).get("last_request")
        if request:
            row["auto_close_request"] = request
        before = self.rows
        self.rows = sorted([item for item in before if item["day"] != row["day"]] + [row],
                           key=lambda item: item["day"])
        try:
            self._store()
        except Exception:
            self.rows = before
            raise
        return self.history()[-1]

    def close_automatic(self, snapshot, request, closed_at):
        """One row per play date; later sessions replace the snapshot, keep notes."""
        if self.load_error:
            raise ValueError(self.load_error)
        row=dict(snapshot, closed_at=closed_at.isoformat(timespec="seconds"),
                 auto_close_request=request)
        old=next((item for item in self.rows if item["day"]==row["day"]),None)
        if old and old.get("auto_close_request")==request:
            return False
        # A later manual/automatic close must never be replaced by an older one.
        if old:
            previous=datetime.fromisoformat(old["closed_at"])
            if previous.tzinfo is None:previous=previous.astimezone()
            if previous>closed_at:
                return False
            if old.get("close_source") == "manual" and snapshot.get("closed_at"):
                played = datetime.fromisoformat(snapshot["closed_at"])
                if played.tzinfo is None:
                    played = played.astimezone()
                if played <= previous:
                    return False
            row["note"]=old.get("note","")
        before=self.rows
        self.rows=sorted([item for item in before if item["day"]!=row["day"]]+[row],
                         key=lambda item:item["day"])
        try:
            self._store()
        except Exception:
            self.rows=before
            raise
        return True

    def save_note(self, day, note):
        if self.load_error:
            raise ValueError(self.load_error)
        if len(note) > 10000:
            raise ValueError("备注最多10000字")
        for row in self.rows:
            if row["day"] == day:
                old = row.get("note", "")
                row["note"] = note
                try:
                    self._store()
                except Exception:
                    row["note"] = old
                    raise
                return
        raise ValueError("找不到指定的收盘日期")

    def history(self):
        return [describe(row, self.rows[i-1] if i else None)
                for i, row in enumerate(self.rows)]
