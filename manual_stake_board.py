"""Standalone manual bet notes for the Baccarat chart (display-only).

This module does not import, observe, or update the betting/accounting engine.
The four text fields are written ONLY to a separate JSON note file.
"""
import json
from pathlib import Path
import tkinter as tk
from tkinter import ttk

RED = "#c92336"
BLUE = "#1558bb"
FIELDS = ("banker_plan", "banker_current", "player_plan", "player_current")
FILENAME = "stock_kline_manual_stakes_107.json"


def load_notes(path):
    """Return only user-entered strings; handle missing/corrupt files safely."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            data = {}
    except (OSError, ValueError, TypeError):
        data = {}
    return {key: data.get(key, "") if isinstance(data.get(key, ""), str) else ""
            for key in FIELDS}


def save_notes(path, values):
    """Atomically persist independent UI notes, never any bankroll data."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {key: str(values.get(key, "")) for key in FIELDS}
    scratch = path.with_name(path.name + ".tmp")
    scratch.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    scratch.replace(path)


class ManualStakeBoard(ttk.Frame):
    """A centered, responsive, entirely manual note board above the chart."""

    def __init__(self, parent, workspace_root):
        super().__init__(parent)
        self.notes_path = Path(workspace_root) / FILENAME
        self.values = {k: tk.StringVar(self, value=v)
                       for k, v in load_notes(self.notes_path).items()}
        self._save_after = None
        self._stacked = None

        # The outer frame fills the chart width; only its INNER row is centered.
        # Never attach this widget to the K-line canvas, so it cannot obscure it.
        self.content = ttk.Frame(self)
        self.content.pack(anchor="center", padx=4, pady=(3, 5))
        self.banker_group = self._group("庄", "banker", RED)
        self.player_group = self._group("闲", "player", BLUE)
        self.banker_group.grid(row=0, column=0, padx=8, pady=2)
        self.player_group.grid(row=0, column=1, padx=8, pady=2)
        self.bind("<Configure>", self._on_resize)
        for var in self.values.values():
            var.trace_add("write", self._changed)

    def _group(self, title, side, color):
        section = ttk.Frame(self.content)
        font = ("Microsoft YaHei", 11, "bold")
        ttk.Label(section, text=title, foreground=color,
                  font=("Microsoft YaHei", 12, "bold")).pack(side="left", padx=(0, 6))
        ttk.Label(section, text="计划", font=font).pack(side="left", padx=(0, 3))
        tk.Entry(section, textvariable=self.values[side + "_plan"],
                 width=16, justify="center", font=font, fg=color,
                 bg="white", insertbackground=color, relief="solid",
                 borderwidth=1).pack(side="left", padx=(0, 8), ipady=3)
        ttk.Label(section, text="本注", font=font).pack(side="left", padx=(0, 3))
        tk.Entry(section, textvariable=self.values[side + "_current"],
                 width=9, justify="center", font=font, fg=color,
                 bg="white", insertbackground=color, relief="solid",
                 borderwidth=1).pack(side="left", padx=(0, 4), ipady=3)
        ttk.Button(section, text="清除", width=4,
                   command=lambda s=side: self.clear_current(s)).pack(side="left")
        return section

    def _on_resize(self, event):
        # Center the combined row for large chart panes, or center two rows
        # for narrow panes. In neither state are entries placed on the canvas.
        stacked = event.width < 870
        if self._stacked == stacked:
            return
        self._stacked = stacked
        self.player_group.grid_configure(row=1 if stacked else 0,
                                         column=0 if stacked else 1)

    def clear_current(self, side):
        """Clear ONLY this side's current-bet note, not its plan or the other side."""
        if side not in ("banker", "player"):
            raise ValueError("Unknown manual note side")
        self.values[side + "_current"].set("")
        self.save_now()

    def _changed(self, *_args):
        if self._save_after is not None:
            self.after_cancel(self._save_after)
        self._save_after = self.after(300, self.save_now)

    def save_now(self):
        if self._save_after is not None:
            self.after_cancel(self._save_after)
            self._save_after = None
        try:
            save_notes(self.notes_path, {key: var.get()
                                         for key, var in self.values.items()})
            return True
        except OSError:
            return False
