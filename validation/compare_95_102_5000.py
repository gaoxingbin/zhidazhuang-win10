"""Deterministic 5,000-hand accounting comparison: 81858-B-95 vs B-102.

Runs both real Controller paths in separate temporary workspaces; no user data.
Uses one source checkout per subprocess to prevent cross-version module mixing.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import time

HANDS = 5000
SEED = 81858117
KEYS = (
    "count", "diff", "real", "real_for_average", "target",
    "manual_target", "auto_target", "average_need", "profit",
    "average", "average_exact", "dynamic", "max_assets",
    "money_rounds", "max_average", "money_number",
    "money_hands", "money_max_downwind", "money_max_upwind",
    "money_profit", "money_goal", "reserve", "b9", "reached",
)
CHECKPOINTS = {1, 5, 20, 100, 250, 500, 750, 1000, 1250,
               1500, 1750, 2000, 2250, 2500, 2750, 3000,
               3250, 3500, 3750, 4000, 4250, 4500, 4750, 5000}

def summary(view):
    projection = view["modification"]
    return {
        "funds": str(view["funds"]),
        "state": view["state"],
        "current": {k: projection["current"].get(k) for k in KEYS},
        "history": {k: projection["history"].get(k) for k in KEYS},
        "virtual": {k: view["virtual"].get(k) for k in
                    ("initial", "auto_added", "manual_added", "combined_added",
                     "combined_profit", "combined_assets", "target", "profit")},
    }

def run(source, output):
    source = Path(source).resolve()
    sys.path.insert(0, str(source / "core"))
    sys.path.insert(0, str(source))
    from app_controller import Controller
    from edition import NAME, DIRECTION, PROFILE
    assert DIRECTION == "B", "Expected the banker edition"
    assert PROFILE == "ZhiDaZhuang81858-B-77", "Wrong data profile"

    rng = random.Random(SEED)
    results = ["B" if rng.random() < 0.5068 else "P" for _ in range(HANDS)]
    stakes = ("15", "22", "30", "45", "60", "8", "0.1", "50", "75", "100")
    digest = hashlib.sha256()
    checkpoints = {}
    begun = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="81858-5000-isolated-") as data:
        controller = Controller(data)
        try:
            controller.set_initial("45000")
            controller.modification.set("current.goal", "1100")
            controller.modification.set("history.goal", "1100")
            controller.modification.set_b9(True, "15")
            controller.modification.set_reserve_budget("45000")
            actions = []
            for n, outcome in enumerate(results, 1):
                if n == 420:
                    controller.append_virtual("120")
                    actions.append((n,"virtual+120"))
                if n == 950:
                    controller.set_tiers(["30","100","200","300"],["22","110","220","330"])
                    actions.append((n,"tiers"))
                if n == 1200:
                    controller.record(None, cash="300")
                    actions.append((n,"cash+300"))
                if n == 1750:
                    controller.modification.set_b9(True, "22")
                    actions.append((n,"B9 stake=22"))
                if n == 2650:
                    controller.append_virtual("80")
                    actions.append((n,"virtual+80"))
                if n == 3100:
                    if controller.modification.projection()["current"]["money_hands"] > 0:
                        controller.finish_money_round()
                        actions.append((n,"manual funding round close"))
                if n == 3750:
                    controller.record(None, cash="-125")
                    actions.append((n,"cash-125"))
                if n == 4100:
                    controller.modification.set_b9(True, "15")
                    actions.append((n,"B9 stake=15"))
                bet = stakes[(n * 13 + n // 63) % len(stakes)]
                # All 5,000 hands go through Controller.record, including its
                # original ledger, virtual session, backup and snapshot logic.
                view = controller.record(outcome, bet=bet,
                                         manual=(n in (700, 2900, 4400)))
                state = summary(view)
                digest.update(json.dumps(state, ensure_ascii=False,
                                         sort_keys=True, separators=(",",":"),
                                         default=str).encode("utf-8"))
                digest.update(b"\n")
                if n in CHECKPOINTS:
                    checkpoints[str(n)] = state
                if n % 500 == 0:
                    print(f"{NAME}: {n}/{HANDS} hands, "
                          f"balance={state['funds']}, "
                          f"average={state['current']['average']}, "
                          f"money_round={state['current']['money_number']}, "
                          f"elapsed={time.monotonic()-begun:.1f}s",
                          flush=True)
            final = summary(controller.snapshot())
            output_data = {
                "name": NAME, "hands": HANDS, "seed": SEED,
                "B":results.count("B"), "P":results.count("P"),
                "digest":digest.hexdigest(),
                "checkpoints": checkpoints,
                "final":final, "actions":actions,
                "elapsed_seconds": round(time.monotonic()-begun,2),
            }
        finally:
            controller.close(make_backup=False)
    Path(output).write_text(json.dumps(output_data, ensure_ascii=False, sort_keys=True,
                                      indent=2, default=str), encoding="utf-8")
    print(f"FINISHED {NAME}: digest={output_data['digest']}, "
          f"elapsed={output_data['elapsed_seconds']}s", flush=True)

def compare(p95, p102):
    x=json.loads(Path(p95).read_text(encoding="utf-8"))
    y=json.loads(Path(p102).read_text(encoding="utf-8"))
    differences = []
    for field in ("hands","seed","B","P","digest","actions","checkpoints","final"):
        if x[field] != y[field]:
            differences.append(field)
    stats = {
        "baseline": x["name"], "candidate": y["name"],
        "hands_each":HANDS,"total_tested_hands":HANDS*2,
        "B":x["B"],"P":x["P"],
        "equal_every_hand":x["digest"]==y["digest"],
        "equal_all_checkpoints":x["checkpoints"]==y["checkpoints"],
        "equal_final":x["final"]==y["final"],
        "different_fields":differences,
        "final_95": {
            "balance":x["final"]["funds"],
            "count":x["final"]["current"]["count"],
            "updown":x["final"]["current"]["diff"],
            "weighted_avg":x["final"]["current"]["average"],
            "virtual_add":x["final"]["virtual"]["combined_added"],
            "funding_round":x["final"]["current"]["money_number"],
            "historical_profit":x["final"]["history"]["real"],
        },
        "final_102": {
            "balance":y["final"]["funds"],
            "count":y["final"]["current"]["count"],
            "updown":y["final"]["current"]["diff"],
            "weighted_avg":y["final"]["current"]["average"],
            "virtual_add":y["final"]["virtual"]["combined_added"],
            "funding_round":y["final"]["current"]["money_number"],
            "historical_profit":y["final"]["history"]["real"],
        },
        "elapsed_95_seconds":x["elapsed_seconds"],
        "elapsed_102_seconds":y["elapsed_seconds"],
    }
    Path("comparison_95_vs_102_5000.json").write_text(json.dumps(stats, ensure_ascii=False,
                         indent=2), encoding="utf-8")
    print("\nCOMPARISON RESULT\n"+json.dumps(stats, ensure_ascii=False, indent=2),flush=True)
    if differences:
        sys.exit("FAILED: 95 and 102 had different calculated accounting results")
    print("PASS: 95 and 102 matched on all 5000 individual snapshot fingerprints.",
          flush=True)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--run",nargs=2,metavar=("SOURCE","OUTPUT"))
    parser.add_argument("--compare",nargs=2,metavar=("OLD_JSON","NEW_JSON"))
    args=parser.parse_args()
    if args.run: run(*args.run)
    elif args.compare: compare(*args.compare)
    else: parser.error("Must specify --run or --compare")

if __name__=="__main__": main()
