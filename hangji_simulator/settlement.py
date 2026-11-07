"""只打庄81858挂机打：B8资金回合70%自动结算与B11查询指标核心。
输入必须来自经过核对的电脑版策略。该模块不擅自推断虚拟追加规则。
金额采用Decimal避免浮点误差；tie不触发输钱结束。
"""
from dataclasses import dataclass, field, asdict
from decimal import Decimal
from typing import Optional

def D(v):
    return Decimal(str(v))

@dataclass
class CapitalRound:
    number: int
    start_hand: int
    start_capital: Decimal
    real_losses: Decimal = Decimal("0")
    virtual_additions: Decimal = Decimal("0")
    recovered: Decimal = Decimal("0")
    net_profit: Decimal = Decimal("0")
    threshold_hand: Optional[int] = None
    end_hand: Optional[int] = None
    max_capital_needed: Decimal = Decimal("0")
    max_weighted_average_loss: Decimal = Decimal("0")
    max_downwind: int = 0
    layout_complete_hand: Optional[int] = None
    details: list = field(default_factory=list)
    def target(self):
        return (self.real_losses + self.virtual_additions) * D("0.70")
    def add_hand(self, hand, result, stake, real_loss_added, virtual_added,
                 recovered_added, weighted_average_loss, downwind,
                 layout_complete=False):
        if self.end_hand is not None:
            raise ValueError("round already closed")
        if result not in ("B", "P", "T"):
            raise ValueError("invalid outcome")
        stake, loss, virt, recovery = map(D, (stake,real_loss_added,virtual_added,recovered_added))
        if min(stake,loss,virt,recovery) < 0:
            raise ValueError("negative amount")
        delta = (stake*D("0.95") if result=="B" else -stake if result=="P" else D("0"))
        self.net_profit += delta
        self.real_losses += loss
        self.virtual_additions += virt
        self.recovered += recovery
        self.max_capital_needed = max(self.max_capital_needed, self.start_capital-self.net_profit)
        self.max_weighted_average_loss = max(self.max_weighted_average_loss,D(weighted_average_loss))
        self.max_downwind = max(self.max_downwind,downwind)
        if layout_complete and self.layout_complete_hand is None:
            self.layout_complete_hand = hand
        # 达标线随账本变化；达标标志一旦置位，不因后续回撤撤销。
        if self.threshold_hand is None and self.target() > 0 and self.recovered >= self.target():
            self.threshold_hand = hand
        self.details.append({"hand":hand,"result":result,"stake":str(stake),
                             "net_profit":str(self.net_profit),"target":str(self.target()),
                             "recovered":str(self.recovered)})
        # 达标的当口若为输钱口，也视为首次达标后输钱，先结算再结束。
        if self.threshold_hand is not None and delta < 0:
            self.end_hand = hand
        return self.end_hand is not None
    def report(self):
        return {"round":self.number,"start_hand":self.start_hand,
                "threshold_hand":self.threshold_hand,"end_hand":self.end_hand,
                "total_hands":(self.end_hand-self.start_hand+1) if self.end_hand else len(self.details),
                "layout_complete_hand":self.layout_complete_hand,
                "layout_to_threshold_hands":(self.threshold_hand-self.layout_complete_hand)
                   if self.threshold_hand is not None and self.layout_complete_hand is not None else None,
                "threshold_to_end_hands":(self.end_hand-self.threshold_hand)
                   if self.end_hand is not None and self.threshold_hand is not None else None,
                "max_downwind":self.max_downwind,
                "max_capital_needed":str(self.max_capital_needed),
                "max_weighted_average_loss":str(self.max_weighted_average_loss),
                "real_losses":str(self.real_losses),
                "virtual_additions":str(self.virtual_additions),
                "recovery_target_70pct":str(self.target()),
                "recovered":str(self.recovered),"net_profit":str(self.net_profit),
                "status":"settled" if self.end_hand is not None else "unfinished",
                "details":self.details}

def test_tracker():
    r=CapitalRound(1,1,D(40000))
    assert not r.add_hand(1,"B",15,2000,2000,2800,100,10,True)
    assert r.threshold_hand == 1
    assert not r.add_hand(2,"B",15,0,0,15,100,10)
    assert r.add_hand(3,"P",15,0,0,0,100,10)
    assert r.end_hand == 3 and r.report()["total_hands"] == 3
    t=CapitalRound(2,4,D(40000))
    assert not t.add_hand(4,"T",15,2000,2000,0,10,1)
    assert t.threshold_hand is None

if __name__=="__main__":
    test_tracker()
    print("B8/B11 tracker tests passed")
