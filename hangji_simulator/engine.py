"""只打庄81858挂机打 — 发牌模拟核心（开发原型）。
注意：本文件仍使用临时15美元下注适配器，未接入最新版电脑版的全部下注算法，
不得将其模拟结果称为11条规则的验证结果。
"""
from __future__ import annotations
from dataclasses import dataclass, asdict
from random import Random
import json
import argparse

def value(card: int) -> int:
    return 0 if card >= 10 else card

def shoe(rng: Random, decks: int = 8):
    cards = [rank for _ in range(decks) for rank in range(1, 14) for _ in range(4)]
    rng.shuffle(cards)
    return cards

def deal(cards):
    if len(cards) < 6:
        raise ValueError("Shoe needs reshuffle")
    p1, b1, p2, b2 = (value(cards.pop()) for _ in range(4))
    p, b = (p1+p2)%10, (b1+b2)%10
    if p >= 8 or b >= 8:
        return "T" if p == b else ("B" if b > p else "P")
    third = None
    if p <= 5:
        third = value(cards.pop())
        p = (p+third)%10
    if third is None:
        draw_b = b <= 5
    else:
        draw_b = (b <= 2 or (b == 3 and third != 8)
                  or (b == 4 and 2 <= third <= 7)
                  or (b == 5 and 4 <= third <= 7)
                  or (b == 6 and 6 <= third <= 7))
    if draw_b:
        b = (b+value(cards.pop()))%10
    return "T" if p == b else ("B" if b > p else "P")

@dataclass
class Round:
    index: int
    start_hand: int
    end_hand: int | None = None
    threshold_hand: int | None = None
    max_capital_required: float = 0
    max_drawdown: float = 0
    net_profit: float = 0
    hands: int = 0
    status: str = "open"

class ProvisionalStake:
    """临时适配器；必须替换成已核对的电脑版B1-B10算法。"""
    def bet(self, outcomes, profit, virtual_additions):
        return 15.0

def simulate(target_hands=10000, initial_capital=40000, seed=1, mode="macau"):
    if target_hands < 1 or initial_capital < 0:
        raise ValueError("invalid simulation parameters")
    if mode not in ("macau", "genting"):
        raise ValueError("mode must be macau or genting")
    rng = Random(seed)
    cards = shoe(rng)
    strategy = ProvisionalStake()
    outcomes = []
    total_profit = 0.0
    peak_capital = initial_capital
    for hand in range(1, target_hands + 1):
        if len(cards) < 6:
            cards = shoe(rng)
        stake = strategy.bet(outcomes, total_profit, 0)
        outcome = deal(cards)
        delta = round(stake * .95, 2) if outcome == "B" else (-stake if outcome == "P" else 0)
        total_profit = round(total_profit + delta, 2)
        outcomes.append(outcome)
        peak_capital = max(peak_capital, initial_capital-total_profit)
    return {"name":"只打庄81858挂机打", "mode":mode,
            "status":"发牌原型，原版下注及70%结算尚未集成",
            "target_hands":target_hands, "actual_hands":target_hands,
            "initial_capital":initial_capital,
            "net_profit_provisional":total_profit,
            "peak_capital_required_provisional":round(peak_capital,2),
            "extra_capital_required_provisional":round(max(0,peak_capital-initial_capital),2),
            "warning":"不得用于判断完整挂机策略是否盈利或必然回归"}

if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--hands",type=int,default=10000)
    parser.add_argument("--capital",type=float,default=40000)
    parser.add_argument("--seed",type=int,default=1)
    parser.add_argument("--mode",choices=["macau","genting"],default="macau")
    args=parser.parse_args()
    print(json.dumps(simulate(args.hands,args.capital,args.seed,args.mode),ensure_ascii=False,indent=2))
