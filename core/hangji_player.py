"""只打闲81858-挂机打：只生成下一注金额，不连接赌场或自动发出投注。

真实结果始终使用原始 B=庄、P=闲；不能用界面中的赢/输倒置标签。
只有本轮达到庄比闲多20口、并由原版追加算法完成20口布局后，纪律才启用。
"""
from collections import deque
from decimal import Decimal
import json


class PlayerHangji:
    """可从不可变记录重放的有限状态机；追加口数时增量计算，改历史则重建。"""

    def __init__(self, db):
        self.db = db
        self.invalidate()

    def invalidate(self):
        self.last_id = 0
        self.last_state = None
        self.round_no = None
        self.armed = False
        self.mode = "dynamic"
        self.recent = deque(maxlen=3)
        self.single_count = 0

    def observe(self, result, adverse_diff, round_no):
        if result not in ("B", "P"):
            return
        if round_no != self.round_no:
            self.round_no = round_no
            self.armed = False
            self.mode = "dynamic"
            self.recent.clear()
            self.single_count = 0

        before = tuple(self.recent)
        self.recent.append(result)

        # 只在原版下风20口布局完成的节点之后启动。此口的下注已发生，
        # 不重新计算旧注；下一个开牌前才应用新的动态纪律。
        if not self.armed:
            if adverse_diff >= 20:
                self.armed = True
                self.mode = "dynamic"
                self.single_count = 0
            return

        # 多庄夹单闲：必须下一口开庄，才能确认前一口闲属于单闲。
        # 已锁定时不能因“闲—庄—闲”提前解除锁定。
        if self.mode == "locked":
            if len(self.recent) >= 2 and tuple(self.recent)[-2:] == ("P", "P"):
                self.mode = "dynamic"
                self.single_count = 0
            return

        previous = before[-1] if before else None
        if result == "P" and previous == "P":
            self.single_count = 0
        elif result == "B" and len(before) >= 2 and before[-2:] == ("B", "P"):
            self.single_count += 1
            if self.single_count >= 4:
                self.mode = "locked"
                return

        if self.mode == "jump":
            if previous == result:
                self.mode = "dynamic" if result == "P" else "waiting"
        elif self.mode == "waiting":
            if result == "P":
                self.mode = "dynamic"
        else:
            if result == "B":
                self.mode = "waiting"

        # 没有“第四个单闲锁定”时，最新三口闲庄闲优先进入单跳。
        if len(self.recent) == 3 and tuple(self.recent) == ("P", "B", "P"):
            self.mode = "jump"

    def sync(self):
        if self.last_id:
            old = self.db.execute("SELECT state FROM events WHERE id=?", (self.last_id,)).fetchone()
            if not old or old[0] != self.last_state:
                self.invalidate()
        rows = self.db.execute(
            "SELECT id,payload,state FROM events WHERE valid=1 AND id>? ORDER BY id",
            (self.last_id,)
        )
        for eid, raw_payload, raw_state in rows:
            payload = json.loads(raw_payload)
            state = json.loads(raw_state)
            self.observe(payload.get("a"), int(state["F"]), state["R"])
            self.last_id = eid
            self.last_state = raw_state

    def view(self, current):
        self.sync()
        reached = current.get("reached", ())
        layout_finished = (20 in reached or "20" in reached)
        values = current.get("dynamic", ())
        enabled = bool(self.armed and layout_finished and values and Decimal(str(values[0])) > 0)
        if not enabled:
            return {"enabled": False, "mode": "布局中", "next_stake": None,
                    "instruction": "布局完成前保留原有人工下注；本纪律不改变已经记录的注额"}
        if self.mode == "locked":
            amount, desc = "0.1", "第四单闲已确认：持续押闲0.1，直到连续两闲"
        elif self.mode == "waiting":
            amount, desc = "0.1", "连庄等待：押闲0.1，等待第一个闲"
        elif self.mode == "jump":
            if self.recent[-1] == "P":
                amount, desc = "0.1", "闲庄闲单跳：下一口预测庄，押闲0.1"
            else:
                amount, desc = str(values[0]), "闲庄闲单跳：下一口预测闲，按均负×1.3押闲"
        else:
            amount, desc = str(values[0]), "正常动态/连闲：按均负×1.3押闲"
        return {"enabled": True, "mode": self.mode, "next_stake": amount,
                "instruction": desc, "single_count": self.single_count}
