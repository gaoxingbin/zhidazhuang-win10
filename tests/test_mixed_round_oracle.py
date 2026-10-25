"""Seeded mixed B/P ledger oracle, including real/virtual isolation.

Uses only newly created temporary profiles. Complements (does not replace)
the 3-million-hand all-B and deterministic 4B/1P capacity tests: those
patterns rarely or never exercise B=P round resets. This is NOT a Windows 10
physical-client certificate or an assertion of gambling profitability.
"""
import json
import random
import sqlite3
import sys
import tempfile
import unittest
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "core"))
from app_controller import Controller
from ledger_engine import step, zero
from history_edit import prepare_edit, finish_edit, verify_replay
from backup_core import file_sha256, restore
from health_check import check_database

CENT = Decimal("0.01")
STAKES = ("0", "0.01", "0.03", "1.01", "12.34", "15", "80", "100.05")


class MixedRoundOracleTests(unittest.TestCase):
    def test_seeded_round_resets_commission_cash_and_virtual_separation(self):
        for seed in (7, 17, 31, 53, 97, 151):
            with self.subTest(seed=seed), tempfile.TemporaryDirectory() as folder:
                c = Controller(Path(folder) / "synthetic")
                try:
                    rng = random.Random(seed)
                    count = banker = round_number = previous_diff = 0
                    historical_diff = 0
                    historical_profit = Decimal("0")
                    cumulative_round_profit = Decimal("0")
                    cash_total = Decimal("0")
                    virtual_entries = 0
                    automatic_resets = 0
                    for hand in range(1, 181):
                        outcome = "P" if rng.random() < 0.55 else "B"
                        stake = Decimal(rng.choice(STAKES))
                        manual = hand % 31 == 0
                        delta = ((stake * Decimal("0.95")).quantize(
                            CENT, rounding=ROUND_HALF_UP)
                            if outcome == "B" else -stake)
                        restart = previous_diff == 0 or manual
                        if count == 0:
                            round_number = 1
                        elif restart:
                            round_number += 1
                        new_diff = (0 if restart else previous_diff) + (
                            1 if outcome == "B" else -1)
                        if new_diff == 0:
                            automatic_resets += 1
                        cumulative_round_profit = (
                            delta if count == 0 or restart
                            else cumulative_round_profit + delta)
                        historical_profit += delta
                        historical_diff += 1 if outcome == "B" else -1
                        banker += outcome == "B"
                        count += 1
                        view = c.record(outcome, str(stake), manual=manual)
                        state = view["state"]
                        self.assertEqual(state["S"], count)
                        self.assertEqual(state["J"], banker)
                        self.assertEqual(state["K"], historical_diff)
                        self.assertEqual(state["F"], new_diff)
                        self.assertEqual(state["R"], round_number)
                        self.assertEqual(Decimal(str(state["D"])), delta)
                        self.assertEqual(Decimal(str(state["L"])), historical_profit)
                        self.assertEqual(Decimal(str(state["T"])),
                                         cumulative_round_profit)
                        self.assertEqual(Decimal(str(view["funds"])),
                                         Decimal("2000") + historical_profit + cash_total)
                        previous_diff = new_diff
                        if hand % 29 == 0:
                            adjustment = Decimal("-3.25" if hand % 2 else "7.50")
                            before = c.snapshot()
                            after = c.record(None, cash=str(adjustment))
                            cash_total += adjustment
                            self.assertEqual(after["state"]["S"], before["state"]["S"])
                            self.assertEqual(after["state"]["L"], before["state"]["L"])
                            self.assertEqual(Decimal(str(after["funds"])),
                                             Decimal("2000") + historical_profit + cash_total)
                        if hand % 37 == 0:
                            before = c.snapshot()
                            after = c.append_virtual("12.34")
                            virtual_entries += 1
                            self.assertEqual(after["state"], before["state"])
                            self.assertEqual(after["funds"], before["funds"])
                        if hand % 47 == 0:
                            before = c.snapshot()
                            after = c.record("T")
                            self.assertEqual(after["state"], before["state"])
                    self.assertGreater(automatic_resets, 0)
                    self.assertEqual(c.ledger.store.db.execute(
                        "SELECT COUNT(*) FROM virtual_entries").fetchone()[0],
                        virtual_entries)
                    self.assertEqual(c.self_check(True)["status"], "passed")
                    final = c.snapshot()
                    c.close(False)
                    c = Controller(Path(folder) / "synthetic")
                    reopened = c.snapshot()
                    self.assertEqual(reopened["state"], final["state"])
                    self.assertEqual(reopened["funds"], final["funds"])
                    self.assertEqual(c.ledger.store.db.execute(
                        "SELECT COUNT(*) FROM virtual_entries").fetchone()[0],
                        virtual_entries)
                finally:
                    c.close(False)


    def test_real_event_retry_ids_cannot_double_book_after_round_reset(self):
        """An explicit invalid retry ID must not become a new real bet."""
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder) / "synthetic-real-idempotency"
            c = Controller(root)
            try:
                before = c.snapshot()
                db = c.ledger.store.db
                events = db.execute("SELECT COUNT(*) FROM events").fetchone()[0]
                sessions = db.execute("SELECT COUNT(*) FROM virtual_sessions").fetchone()[0]
                for invalid in ("", "   ", 0, False, [], {}):
                    with self.subTest(request_id=repr(invalid)):
                        with self.assertRaises(ValueError):
                            c.record("B", "1.00", request_id=invalid)
                        after = c.snapshot()
                        self.assertEqual(after["state"], before["state"])
                        self.assertEqual(after["funds"], before["funds"])
                        self.assertEqual(db.execute(
                            "SELECT COUNT(*) FROM events").fetchone()[0], events)
                        self.assertEqual(db.execute(
                            "SELECT COUNT(*) FROM virtual_sessions").fetchone()[0], sessions)
                request = "synthetic-real-bet-retry-001"
                c.record("B", "1.00", request_id=request)
                c.record("P", "1.00")  # automatic B=P reset
                settled = c.snapshot()
                count = db.execute("SELECT COUNT(*) FROM events").fetchone()[0]
                # A retry after B=P must not create a ghost virtual session
                # for the next round, even if the real event is idempotent.
                session_count = db.execute(
                    "SELECT COUNT(*) FROM virtual_sessions").fetchone()[0]
                retry = c.record("B", "1.00", request_id=request)
                self.assertEqual(retry["state"], settled["state"])
                self.assertEqual(retry["funds"], settled["funds"])
                self.assertEqual(db.execute(
                    "SELECT COUNT(*) FROM events").fetchone()[0], count)
                self.assertEqual(db.execute(
                    "SELECT COUNT(*) FROM virtual_sessions").fetchone()[0],
                    session_count)
                with self.assertRaises(ValueError):
                    c.record("B", "2.00", request_id=request)
                self.assertEqual(db.execute(
                    "SELECT COUNT(*) FROM events").fetchone()[0], count)
                self.assertEqual(db.execute(
                    "SELECT COUNT(*) FROM virtual_sessions").fetchone()[0],
                    session_count)
                c.close(False)
                c = Controller(root)
                again = c.record("B", "1.00", request_id=request)
                self.assertEqual(again["state"], settled["state"])
                self.assertEqual(again["funds"], settled["funds"])
                self.assertEqual(c.ledger.store.db.execute(
                    "SELECT COUNT(*) FROM events").fetchone()[0], count)
                self.assertEqual(c.ledger.store.db.execute(
                    "SELECT COUNT(*) FROM virtual_sessions").fetchone()[0],
                    session_count)
            finally:
                c.close(False)


    def test_virtual_append_retry_after_round_reset_and_reopen(self):
        """An old request ID must not create a new-round virtual addition."""
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder) / "synthetic-idempotency"
            c = Controller(root)
            try:
                request = "fixed-synthetic-virtual-retry-001"
                first = c.append_virtual("12.34", request_id=request)
                self.assertEqual(Decimal(first["virtual"]["target"]), Decimal("12.34"))
                c.record("B", "1.00")
                c.record("P", "1.00")  # B=P, next virtual round is new
                before = c.snapshot()
                self.assertEqual(Decimal(before["virtual"]["target"]), Decimal("0"))
                db = c.ledger.store.db
                entry_count = db.execute(
                    "SELECT COUNT(*) FROM virtual_entries").fetchone()[0]
                session_count = db.execute(
                    "SELECT COUNT(*) FROM virtual_sessions").fetchone()[0]
                retry = c.append_virtual("12.34", request_id=request)
                self.assertEqual(retry["funds"], before["funds"])
                self.assertEqual(retry["state"], before["state"])
                self.assertEqual(Decimal(retry["virtual"]["target"]), Decimal("0"))
                self.assertEqual(db.execute(
                    "SELECT COUNT(*) FROM virtual_entries").fetchone()[0],
                    entry_count)
                self.assertEqual(db.execute(
                    "SELECT COUNT(*) FROM virtual_sessions").fetchone()[0],
                    session_count)
                with self.assertRaises(ValueError):
                    c.append_virtual("12.35", request_id=request)
                self.assertEqual(db.execute(
                    "SELECT COUNT(*) FROM virtual_entries").fetchone()[0],
                    entry_count)
                c.close(False)
                c = Controller(root)
                reopened = c.append_virtual("12.34", request_id=request)
                self.assertEqual(reopened["funds"], before["funds"])
                self.assertEqual(Decimal(reopened["virtual"]["target"]), Decimal("0"))
                self.assertEqual(c.ledger.store.db.execute(
                    "SELECT COUNT(*) FROM virtual_entries").fetchone()[0], 1)
            finally:
                c.close(False)


    def test_virtual_append_rejects_blank_or_falsey_explicit_retry_ids(self):
        """An invalid caller-supplied retry ID must not become a fresh UUID."""
        with tempfile.TemporaryDirectory() as folder:
            c = Controller(Path(folder) / "synthetic-invalid-virtual-id")
            try:
                before = c.snapshot()
                db = c.ledger.store.db
                entries = db.execute(
                    "SELECT COUNT(*) FROM virtual_entries").fetchone()[0]
                sessions = db.execute(
                    "SELECT COUNT(*) FROM virtual_sessions").fetchone()[0]
                for invalid in ("", "   ", 0, False, [], {}):
                    with self.subTest(request_id=repr(invalid)):
                        with self.assertRaises(ValueError):
                            c.append_virtual("12.34", request_id=invalid)
                        after = c.snapshot()
                        self.assertEqual(after["state"], before["state"])
                        self.assertEqual(after["funds"], before["funds"])
                        self.assertEqual(after["virtual"]["target"],
                                         before["virtual"]["target"])
                        self.assertEqual(db.execute(
                            "SELECT COUNT(*) FROM virtual_entries"
                        ).fetchone()[0], entries)
                        self.assertEqual(db.execute(
                            "SELECT COUNT(*) FROM virtual_sessions"
                        ).fetchone()[0], sessions)
                # Omitting the ID remains a valid new request.
                accepted = c.append_virtual("12.34")
                self.assertEqual(
                    Decimal(accepted["virtual"]["target"]), Decimal("12.34"))
                self.assertEqual(db.execute(
                    "SELECT COUNT(*) FROM virtual_entries"
                ).fetchone()[0], entries + 1)
            finally:
                c.close(False)


    def test_mixed_batch_boundary_history_edit_and_restore(self):
        """2500/2501 rollover, round changes, virtual remap and immutable source.

        The first 2499 synthetic events are inserted with the real engine;
        Controller records the boundary hands so automatic backup is exercised.
        Never reads a user database. This is not a Windows 10 certificate.
        """
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder) / "synthetic-boundary"
            c = Controller(root)
            try:
                c.append_virtual("10.00")
                workspace = c.workspace
            finally:
                c.close(False)
            source = workspace.active_path()
            db = sqlite3.connect(source)
            previous = zero()
            events = []
            try:
                for hand in range(1, 2500):
                    outcome = "B" if hand % 2 else "P"
                    payload = {"a": outcome, "b": 1, "c": 0,
                               "_rules": "20261020"}
                    state, valid = step(previous, payload, hand + 10, "2000")
                    self.assertTrue(valid)
                    state["_input_row"] = hand + 10
                    events.append((
                        hand, "synthetic-boundary-" + str(hand),
                        json.dumps(payload, ensure_ascii=False, sort_keys=True),
                        json.dumps(state, ensure_ascii=False, sort_keys=True),
                        hand, 1,
                    ))
                    previous = state
                with db:
                    db.executemany(
                        "INSERT INTO events(id,request_id,payload,state,global_count,valid)"
                        " VALUES(?,?,?,?,?,?)", events)
            finally:
                db.close()

            c = Controller(root)
            try:
                self.assertEqual(c.snapshot()["state"]["S"], 2499)
                c.record("P", "1.00")  # hand 2500: equal B/P, backup due
                self.assertEqual(c.snapshot()["backup"]["status"], "saved")
                c.record("B", "1.00")  # hand 2501: new batch, new round
                c.append_virtual("12.34")
                view = c.snapshot()
                self.assertEqual(view["state"]["S"], 2501)
                self.assertEqual(view["state"]["J"], 1251)
                self.assertEqual(view["state"]["K"], 1)
                self.assertEqual(Decimal(str(view["funds"])), Decimal("1938.45"))
                self.assertEqual(len(c.batch_rows(1)["rows"]), 2500)
                self.assertEqual(len(c.batch_rows(2)["rows"]), 1)
                self.assertEqual(c.self_check(True)["status"], "passed")
            finally:
                c.close(False)
            source_digest = file_sha256(source)

            # Editing hand 2500 from P to B removes a reset and changes
            # the later virtual entry's round ownership. Require confirmation.
            plan = prepare_edit(
                workspace, {2500: {"a": "B"}}, (),
                "isolated 2500/2501 mixed-boundary audit")
            self.assertEqual(plan["entries_preserved"], 2)
            self.assertTrue(plan["requires_confirmation"])
            self.assertEqual(file_sha256(source), source_digest)
            with self.assertRaises(ValueError):
                finish_edit(workspace, plan["ticket"])
            finish_edit(workspace, plan["ticket"], confirm_virtual=True)
            self.assertEqual(file_sha256(source), source_digest)

            c = Controller(root)
            try:
                after = c.snapshot()
                self.assertEqual(after["state"]["S"], 2501)
                self.assertEqual(after["state"]["J"], 1252)
                self.assertEqual(after["state"]["K"], 3)
                self.assertEqual(Decimal(str(after["funds"])), Decimal("1940.40"))
                self.assertEqual(c.self_check(True)["status"], "passed")
                self.assertEqual(verify_replay(c.ledger.path)["status"], "passed")
                self.assertEqual(c.ledger.store.db.execute(
                    "SELECT COUNT(*) FROM virtual_entries").fetchone()[0], 2)
                self.assertEqual(sum(
                    (Decimal(v) for (v,) in c.ledger.store.db.execute(
                        "SELECT amount FROM virtual_entries")), Decimal("0")),
                    Decimal("22.34"))
                archive = c.backup_now()
                self.assertEqual(archive["verification"]["status"], "passed")
            finally:
                c.close(False)
            destination = Path(folder) / "independent-restore" / "records.sqlite"
            restore(archive["path"], destination)
            self.assertEqual(check_database(destination, True)["status"], "passed")
            self.assertEqual(verify_replay(destination)["status"], "passed")
            self.assertEqual(file_sha256(source), source_digest)



if __name__ == "__main__":
    unittest.main()
