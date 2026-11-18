"""B112 persistent display-only maximum real account assets used per funding cycle.

No historical B/P scan, no change to betting/accounting formulas. The first
observation of a pre-existing account uses the actual screen balance, with the
user-confirmed 2026-11-18 9156 baseline applied once only to the existing
13000-capital account; subsequent funding cycles start at 0.
"""
from decimal import Decimal
from pathlib import Path
from datetime import datetime, timezone
import json
import os
import tempfile

FILE_NAME = "real_asset_usage_112.json"
SCHEMA = 1
KNOWN_INITIAL = Decimal("13000")
KNOWN_SNAPSHOT_MAX = Decimal("9156")
ZERO = Decimal(0)


def money(value):
    number=Decimal(str(value))
    if not number.is_finite():
        raise ValueError("最大动用资产：账户金额必须是有效数字")
    return number


def amount(value):
    return format(value, "f")


def used_balance(reference, balance):
    """User-confirmed current reference minus actual balance; bounded by capital."""
    return min(max(reference,ZERO),max(ZERO,reference-balance))


class RealAssetUsage:
    def __init__(self, root):
        self.path=Path(root)/FILE_NAME
        self.state=None
        if self.path.exists():
            with self.path.open("r",encoding="utf-8") as f:
                data=json.load(f)
            if not isinstance(data,dict) or data.get("schema")!=SCHEMA:
                raise ValueError("最大动用资产历史文件格式错误；为保护旧记录，未自动覆盖")
            active=data.get("active")
            if not isinstance(active,dict) or not isinstance(data.get("closed"),list):
                raise ValueError("最大动用资产历史文件不完整；未自动覆盖")
            # Parse all retained amounts on load; corrupt files must not be reset.
            for value in (active.get("peak"),active.get("reference"),active.get("last_balance")):
                money(value)
            self.state=data

    def _write(self):
        self.path.parent.mkdir(parents=True,exist_ok=True)
        temp=None
        try:
            fd,temp=tempfile.mkstemp(prefix=".asset_usage_",suffix=".tmp",dir=str(self.path.parent))
            with os.fdopen(fd,"w",encoding="utf-8") as f:
                json.dump(self.state,f,ensure_ascii=False,sort_keys=True,indent=2)
                f.flush()
                os.fsync(f.fileno())
            os.replace(temp,self.path)
            temp=None
        finally:
            if temp is not None:
                try:os.unlink(temp)
                except OSError:pass

    def observe(self, *, round_number, hands, balance, initial, closed_rounds=(), history_revision=None):
        """One real account observation, on the existing controller worker.

        On manual/automatic funding-cycle closure, the previously observed peak
        becomes an immutable archived row; next cycle starts at 0 and treats
        its opening real balance as the reference for new spending. A hand
        correction does not retrospectively rewrite a saved peak.
        """
        current=money(balance);original=money(initial)
        if original<0:raise ValueError("初始资产不能为负数")
        number=int(round_number);hands=int(hands)
        if number<1 or hands<0:raise ValueError("资金回合信息无效")
        changed=False
        revision=json.dumps(history_revision,ensure_ascii=False,sort_keys=True)
        now=datetime.now(timezone.utc).isoformat()
        if self.state is None:
            initial_used=used_balance(original,current) if hands else ZERO
            # The existing account screenshot established a 9156 floor today.
            # Do not inject it into brand-new accounts with only 1-4 hands.
            seeded=(original==KNOWN_INITIAL and hands>=5)
            if seeded:
                initial_used=max(initial_used,KNOWN_SNAPSHOT_MAX)
            self.state={"schema":SCHEMA,"closed":[],"initial_observation":now,
                "revision":revision,
                "known_photo_seeded":seeded,
                "active":{"number":number,"reference":amount(original if hands else current),
                    "initial":amount(original),"peak":amount(initial_used),
                    "hands":hands,"last_balance":amount(current),
                    "started_at":now,"last_at":now}}
            changed=True
        else:
            active=self.state["active"]
            old_number=int(active["number"])
            # Historical B/P corrections can change cycle numbering. That is
            # not a user-initiated funding close: retain the observed peak
            # without creating a fictitious archived funding cycle.
            if self.state.get("revision")!=revision:
                self.state["revision"]=revision
                active["number"]=number
                old_number=number
                changed=True
            if number<old_number:
                active["number"]=number
                old_number=number
                changed=True
            if number>old_number:
                # Save the previous cycle once; keep the original recorded peak
                # even if the live account's current balance has recovered.
                match=next((item for item in reversed(closed_rounds)
                            if int(item.get("number",0))==old_number),None)
                record={"number":old_number,"max_assets":str(active["peak"]),
                    "reference":str(active["reference"]),
                    "ending_balance":str(active["last_balance"]),
                    "hands":int(active.get("hands",0)),
                    "ended_at":now,
                    "reason":match.get("type","结算") if match else "结算"}
                if not any(int(row["number"])==old_number for row in self.state["closed"]):
                    self.state["closed"].append(record)
                # A new cycle is anchored to the actual real funds at the
                # previous close; it must NOT instantly return to 9156.
                reference=money(active["last_balance"])
                self.state["active"]={"number":number,"reference":amount(reference),
                    "initial":amount(original),"peak":"0","hands":hands,"last_balance":amount(current),
                    "started_at":now,"last_at":now}
                active=self.state["active"]
                changed=True
            # Initial capital edits change the balance and the reference by
            # the same amount; they are not wins or losses.
            previous_initial=money(active.get("initial",original))
            if previous_initial!=original:
                active["reference"]=amount(money(active["reference"])+original-previous_initial)
                active["initial"]=amount(original)
                changed=True
            # For a new cycle with a first wager, track loss against the
            # post-close real balance, not the original 13000 of the first cycle.
            reference=money(active["reference"])
            previous_peak=money(active["peak"])
            new_peak=max(previous_peak,used_balance(reference,current))
            if number==old_number and original>=0 and old_number==1:
                # Never exceed original capital on the very first cycle.
                new_peak=min(new_peak,original)
            if new_peak!=previous_peak:
                active["peak"]=amount(new_peak)
                changed=True
            if int(active.get("hands",-1))!=hands or active.get("last_balance")!=amount(current):
                active["hands"]=hands
                active["last_balance"]=amount(current)
                active["last_at"]=now
                changed=True
        if changed:self._write()
        active=self.state["active"]
        return {"max_assets":active["peak"],"current_round":int(active["number"]),
                "start_reference":active["reference"],"current_balance":amount(current),
                "known_photo_seeded":self.state.get("known_photo_seeded",False),
                "closed":[dict(row) for row in self.state["closed"]]}
