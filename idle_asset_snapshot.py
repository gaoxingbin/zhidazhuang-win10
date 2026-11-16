"""Display-only two-hour account asset snapshot. Never touches the betting ledger.

The snapshot lives beside (not inside) the real account database. Its one
retained amount is overwritten only after the current real account balance has
remained unchanged for at least two hours. Wall-clock timing survives restarts.
"""
from decimal import Decimal, InvalidOperation
from pathlib import Path
import json
import math
import os
import tempfile
import time

HOLD_SECONDS = 2 * 60 * 60
FILE_NAME = "idle_asset_snapshot.json"


def canonical_amount(value):
    """Compare numeric balances, not formatting such as 100 vs 100.00."""
    number = Decimal(str(value))
    if not number.is_finite():
        raise ValueError("Account balance must be finite")
    return format(number.normalize(), "f")


class IdleAssetSnapshot:
    def __init__(self, data_directory, clock=None):
        self.path = Path(data_directory) / FILE_NAME
        self.clock = clock if clock is not None else time.time
        self.current_balance = None
        self.unchanged_since = None
        self.snapshot_balance = None
        self.snapshot_at = None
        self.captured_current = False
        self.last_error = None
        self._load()

    def _load(self):
        try:
            with self.path.open("r", encoding="utf-8") as source:
                data = json.load(source)
            if data.get("schema") != 1:
                return
            self.current_balance = (canonical_amount(data["current_balance"])
                                    if data.get("current_balance") is not None else None)
            self.unchanged_since = (float(data["unchanged_since"])
                                    if data.get("unchanged_since") is not None else None)
            self.snapshot_balance = (canonical_amount(data["snapshot_balance"])
                                     if data.get("snapshot_balance") is not None else None)
            self.snapshot_at = (float(data["snapshot_at"])
                                if data.get("snapshot_at") is not None else None)
            self.captured_current = bool(data.get("captured_current", False))
            if self.unchanged_since is not None and not math.isfinite(self.unchanged_since):
                self.unchanged_since = None
            if self.snapshot_at is not None and not math.isfinite(self.snapshot_at):
                self.snapshot_at = None
        except (OSError, ValueError, TypeError, KeyError, InvalidOperation):
            # Never let a missing/invalid optional display file block a wager.
            self.current_balance = None
            self.unchanged_since = None
            self.snapshot_balance = None
            self.snapshot_at = None
            self.captured_current = False

    def _store(self):
        temp_path = None
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            descriptor, temp_path = tempfile.mkstemp(
                prefix=".idle_asset_", suffix=".tmp", dir=str(self.path.parent))
            payload = {
                "schema": 1,
                "current_balance": self.current_balance,
                "unchanged_since": self.unchanged_since,
                "snapshot_balance": self.snapshot_balance,
                "snapshot_at": self.snapshot_at,
                "captured_current": self.captured_current,
            }
            with os.fdopen(descriptor, "w", encoding="utf-8") as output:
                json.dump(payload, output, ensure_ascii=False, indent=2)
                output.flush()
                os.fsync(output.fileno())
            os.replace(temp_path, self.path)
            temp_path = None
            self.last_error = None
        except OSError as error:
            # Display-only storage failure must not alter/interrupt accounting.
            self.last_error = str(error)
        finally:
            if temp_path is not None:
                try:
                    os.unlink(temp_path)
                except OSError:
                    pass

    def observe(self, account_balance, now=None):
        """Observe the *real* current account funds, returning last copied sum.

        A new numeric balance resets the two-hour clock. Repeated renders and
        previews do not reset it. Captures happen only once for each unchanged
        stretch; newer captures replace (never append to) the saved display.
        """
        current = canonical_amount(account_balance)
        timestamp = float(self.clock() if now is None else now)
        if not math.isfinite(timestamp):
            raise ValueError("Clock must be finite")
        if current != self.current_balance:
            self.current_balance = current
            self.unchanged_since = timestamp
            self.captured_current = False
            self._store()
        elif self.unchanged_since is None or timestamp < self.unchanged_since:
            # A backwards OS clock adjustment must not capture prematurely.
            self.unchanged_since = timestamp
            self.captured_current = False
            self._store()
        elif not self.captured_current and timestamp - self.unchanged_since >= HOLD_SECONDS:
            self.snapshot_balance = current
            self.snapshot_at = timestamp
            self.captured_current = True
            self._store()
        if self.last_error:
            # Retry an earlier optional-file write failure on the next poll.
            self._store()
        return self.snapshot_balance
