"""Standalone local journal for manually recorded rebate withdrawals."""
from contextlib import closing, contextmanager
from datetime import datetime
from pathlib import Path
import re
import sqlite3


class RebateLog:
    def __init__(self, root):
        self.path = Path(root) / "rebate-withdrawals.sqlite3"

    @contextmanager
    def connection(self):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS withdrawals (
                    id INTEGER PRIMARY KEY,
                    cents INTEGER NOT NULL CHECK (cents > 0),
                    recorded TEXT NOT NULL
                )
            """)
            yield db

    @staticmethod
    def cents(value):
        match = re.fullmatch(r"([0-9]{1,12})(?:\.([0-9]{1,2}))?", value.strip())
        if match is None:
            raise ValueError("请输入有效的正数金额，最多两位小数。")
        dollars, fraction = match.groups()
        cents = int(dollars) * 100 + int((fraction or "").ljust(2, "0"))
        if cents == 0:
            raise ValueError("金额必须大于零。")
        return cents

    def add(self, value):
        cents = self.cents(value)
        with self.connection() as db:
            db.execute(
                "INSERT INTO withdrawals (cents, recorded) VALUES (?, ?)",
                (cents, datetime.now().isoformat(sep=" ", timespec="seconds")),
            )

    def update(self, record_id, value):
        with self.connection() as db:
            result = db.execute("UPDATE withdrawals SET cents=? WHERE id=?", (self.cents(value), record_id))
            if result.rowcount != 1:
                raise ValueError("这笔记录已不存在。")

    def delete(self, record_id):
        with self.connection() as db:
            result = db.execute("DELETE FROM withdrawals WHERE id=?", (record_id,))
            if result.rowcount != 1:
                raise ValueError("这笔记录已不存在。")

    def rows(self):
        with self.connection() as db:
            return db.execute("SELECT id, cents, recorded FROM withdrawals ORDER BY id DESC").fetchall()

    def total(self):
        with self.connection() as db:
            return sum(cents for (cents,) in db.execute("SELECT cents FROM withdrawals"))
